"""Generate problem files for the Planetarium subset at every constraint level (GPU).

    .venv/bin/python scripts/run_experiment.py --model models/Qwen2.5-1.5B-Instruct

Reads data/planetarium/ (made by scripts/make_subset.py) and writes
experiments/runs/<model>/generations.jsonl, one line per (level, task).
Scoring is a separate CPU step: scripts/evaluate_run.py.

Levels: L0 none, L1 generic grammar, L2 domain grammar, L3 two-stage object
grammar (aligned split), L3n the same with the naive split, L4 work the task
out in words first and only then write the answer under the domain grammar.

These models have no thinking mode, so L4 asks for the analysis in a turn of
its own (docode.prompt.ANALYSE). That is the only difference from L4 on a
reasoning model, which produces the same analysis unprompted.

Re-running one level keeps the others: only the levels named are replaced.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.grammar import (  # noqa: E402
    body_grammar, domain_problem_grammar, generic_problem_grammar, header_grammar, objects_from_header,
)
from docode.pddl import parse_domain, parse_problem  # noqa: E402
from docode.data import load_subset, run_suffix  # noqa: E402
from docode.prompt import ANALYSE, RECALL, build_messages  # noqa: E402

LEVELS = ("L0", "L1", "L2", "L3", "L3n", "L4")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", required=True)
    parser.add_argument("--levels", nargs="+", default=list(LEVELS), choices=LEVELS)
    parser.add_argument("--subset", help="run on data/planetarium/subset-<name>.jsonl (e.g. floor-tile) "
                                         "instead of subset.jsonl; the run directory is named after it")
    parser.add_argument("--limit", type=int, help="only the first N tasks (for a quick check)")
    parser.add_argument("--shots", type=int, default=4, help="worked examples per prompt (from the pool)")
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--track", type=int, default=5, help="top-k used when re-scoring outputs for interventions (0 = off)")
    parser.add_argument("--gpu-memory-utilization", type=float, default=0.85)
    args = parser.parse_args()

    data = ROOT / "data/planetarium"
    tasks = load_subset(args.subset, data)[:args.limit]
    examples = json.loads((data / "examples.json").read_text())
    domain_texts = {path.stem: path.read_text() for path in (data / "domains").glob("*.pddl")}
    domains = {name: parse_domain(text) for name, text in domain_texts.items()}

    from docode.backends.vllm_backend import Generation, VllmBackend
    backend = VllmBackend(args.model, max_model_len=8192, gpu_memory_utilization=args.gpu_memory_utilization)

    print(f"[{time.strftime('%H:%M:%S')}] model loaded in {backend.load_seconds:.0f}s; "
          f"{len(tasks)} tasks, {args.shots} shots", flush=True)
    conversations = []
    for task in tasks:
        name = task["domain"]
        shots = [(e["natural_language"], parse_problem(e["problem_pddl"])) for e in examples[name][:args.shots]]
        conversations.append(build_messages(
            domain_texts[name], domains[name], None, None, task["natural_language"], shots))
    prompts = [backend.chat_prompt(messages) for messages in conversations]

    def single_stage(make_grammar):
        cache: dict[str, str | None] = {}
        grammars = []
        for task in tasks:
            if task["domain"] not in cache:
                grammar = make_grammar(domains[task["domain"]])
                cache[task["domain"]] = None if grammar is None else grammar.to_gbnf()
            grammars.append(cache[task["domain"]])
        return (*backend.generate(prompts, grammars, args.max_tokens), prompts)

    def two_stage(aligned: bool):
        heads = {name: header_grammar(domain, aligned=aligned).to_gbnf() for name, domain in domains.items()}
        headers, seconds = backend.generate(prompts, [heads[t["domain"]] for t in tasks], args.max_tokens)
        todo, grammars = [], []
        for i, (task, header) in enumerate(zip(tasks, headers)):
            try:
                grammar = body_grammar(domains[task["domain"]], objects_from_header(header.text), aligned=aligned)
            except ValueError:  # header never closed (:objects, or nothing can be instantiated
                continue
            todo.append(i)
            grammars.append(grammar.to_gbnf())
        bodies, seconds_2 = backend.generate([prompts[i] + headers[i].text for i in todo], grammars,
                                             args.max_tokens) if todo else ([], 0.0)
        merged = list(headers)
        for i, body in zip(todo, bodies):
            # Stage 1 ends with a forced EOS; keeping it would put a spurious
            # "intervention" at the seam when the merged output is re-scored.
            head_ids = backend.strip_trailing_special(headers[i].token_ids)
            merged[i] = Generation(headers[i].text + body.text, headers[i].tokens + body.tokens,
                                   body.finish_reason, head_ids + body.token_ids)
        for i in set(range(len(tasks))) - set(todo):
            merged[i].finish_reason = "header_failed"
        return merged, seconds + seconds_2, prompts

    kept_analyses: list[str] = []  # filled by L4: what each answer was written from

    def reason_then_constrain():
        """L4: one pass to work the task out, a second to write it under the domain grammar."""
        asked = [backend.chat_prompt(messages + [{"role": "user", "content": ANALYSE}])
                 for messages in conversations]
        analyses, first = backend.generate(asked, [None] * len(asked), args.max_tokens)
        answering = [backend.chat_prompt(messages + [{"role": "user", "content": RECALL.format(
            analysis=analysis.text.strip())}]) for messages, analysis in zip(conversations, analyses)]
        grammars = [domain_problem_grammar(domains[task["domain"]]).to_gbnf() for task in tasks]
        answers, second = backend.generate(answering, grammars, args.max_tokens)
        # The analysis is a cost, not an answer: its tokens are charged, its text is not scored.
        merged = [Generation(answer.text, analysis.tokens + answer.tokens,
                             answer.finish_reason, answer.token_ids)
                  for analysis, answer in zip(analyses, answers)]
        kept_analyses[:] = [analysis.text for analysis in analyses]
        return merged, first + second, answering

    runners = {
        "L0": lambda: single_stage(lambda domain: None),
        "L1": lambda: single_stage(lambda domain: generic_problem_grammar()),
        "L2": lambda: single_stage(domain_problem_grammar),
        "L3": lambda: two_stage(True),
        "L3n": lambda: two_stage(False),
        "L4": reason_then_constrain,
    }

    out = ROOT / "experiments/runs" / f"{Path(args.model).name}-k{args.shots}{run_suffix(args.subset)}"
    out.mkdir(parents=True, exist_ok=True)
    meta = {"model": args.model, "shots": args.shots, "subset": args.subset or "", "tasks": len(tasks), "started": time.strftime("%Y-%m-%d %H:%M:%S"), "levels": {}}
    # Re-running one level must not discard the others.
    kept, previous = [], out / "generations.jsonl"
    if previous.exists() and (out / "meta.json").exists():
        meta["levels"] = json.loads((out / "meta.json").read_text()).get("levels", {})
    if previous.exists():
        kept = [line for line in previous.read_text().splitlines()
                if line.strip() and json.loads(line)["level"] not in args.levels]
    with previous.open("w") as handle:
        for line in kept:
            handle.write(line + "\n")
        for level in args.levels:
            print(f"[{time.strftime('%H:%M:%S')}] {level}: generating ...", flush=True)
            generations, seconds, scored_against = runners[level]()
            print(f"[{time.strftime('%H:%M:%S')}] {level}: generated in {seconds:.0f}s", flush=True)
            if args.track and level != "L0":  # unconstrained greedy output has no interventions
                backend.annotate_interventions(scored_against, generations, args.track)
            tokens = sum(g.tokens for g in generations)
            meta["levels"][level] = {"seconds": round(seconds, 1), "tokens": tokens}
            for index, (task, generation) in enumerate(zip(tasks, generations)):
                record = asdict(generation)
                record.pop("token_ids")
                if level == "L4":
                    record["analysis"] = kept_analyses[index]
                handle.write(json.dumps({"level": level, "task_id": task["id"], **record},
                                        ensure_ascii=False) + "\n")
            handle.flush()
            print(f"{level:<4} {len(generations)} tasks  {tokens:>7} tok  {seconds:>6.1f}s  "
                  f"{tokens / max(seconds, 1e-9):>6.0f} tok/s  "
                  f"truncated {sum(g.finish_reason == 'length' for g in generations)}", flush=True)
    (out / "meta.json").write_text(json.dumps(meta, indent=2))
    print(f"\nwritten to {out.relative_to(ROOT)}/ ; next: .venv-eval/bin/python scripts/evaluate_run.py {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
