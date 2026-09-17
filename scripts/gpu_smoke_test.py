"""GPU smoke test: one small model, a few BlocksWorld tasks, every constraint level.

    .venv/bin/python scripts/gpu_smoke_test.py --model models/Qwen2.5-1.5B-Instruct

It answers three questions before any real experiment is built on top:
  1. Does vLLM run on this GPU at all, and how fast?
  2. Does the grammar engine accept the GBNF that DoCoDe exports? ("in-grammar"
     re-checks every constrained output with DoCoDe's own recogniser: if the
     engine and the recogniser disagree, the export format needs fixing.)
  3. Does the two-stage L3 protocol (header -> read objects -> body) work, and
     does it matter where stage 1 stops? ("L3-naive-split" ends the first grammar
     right at the closing parenthesis of (:objects, which invites the model to
     keep listing objects; see docode/grammar/problem_grammar.py.)

Paste the whole output back when something fails; every level runs in its own
try/except so that one failure does not hide the others.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.compare import same_problem  # noqa: E402
from docode.conformance import check_problem_text  # noqa: E402
from docode.extract import extract_pddl  # noqa: E402
from docode.grammar import (  # noqa: E402
    body_grammar, domain_problem_grammar, generic_problem_grammar, header_grammar, objects_from_header,
)
from docode.pddl import parse_domain, parse_problem  # noqa: E402
from docode.prompt import build_messages  # noqa: E402


def report_environment() -> None:
    print("=" * 78)
    import shutil
    from importlib import metadata

    print("python", sys.version.split()[0])
    for package in ("torch", "vllm", "xgrammar", "llguidance", "flashinfer-python", "triton", "transformers"):
        try:
            print(package, metadata.version(package))
        except metadata.PackageNotFoundError:
            print(package, "not installed")
    # Triton compiles a small C stub at run time; without a C compiler vLLM cannot start.
    print("C compiler:", shutil.which("gcc") or shutil.which("cc") or shutil.which("clang") or "NONE FOUND",
          "| nvcc:", shutil.which("nvcc") or "none")
    try:
        import torch
        print("cuda build", torch.version.cuda, "| available", torch.cuda.is_available())
        if torch.cuda.is_available():
            print("gpu", torch.cuda.get_device_name(0), "| capability", torch.cuda.get_device_capability(0))
    except Exception as error:  # noqa: BLE001
        print("torch cuda query failed:", repr(error)[:200])
    print("=" * 78, flush=True)


def evaluate(domain, reply: str, gold) -> dict:
    pddl = extract_pddl(reply)
    if pddl is None:
        return {"conforms": False, "exact": False, "issues": ["no '(define' in the reply"]}
    issues = check_problem_text(domain, pddl)
    exact = False
    if not any(issue.kind.value in ("syntax", "unsupported_construct") for issue in issues):
        exact = same_problem(parse_problem(pddl), gold)
    return {"conforms": not issues, "exact": exact,
            "issues": [f"{issue.kind.value}: {issue.message}" for issue in issues]}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--model", default="models/Qwen2.5-1.5B-Instruct")
    parser.add_argument("--max-tokens", type=int, default=512)
    parser.add_argument("--gpu-memory-utilization", type=float, default=0.5)
    parser.add_argument("--enforce-eager", action="store_true",
                        help="skip torch.compile and CUDA graphs (use when run-time compilation fails)")
    args = parser.parse_args()

    report_environment()

    spec = json.loads((ROOT / "data/smoke/blocksworld_tasks.json").read_text())
    folder = ROOT / "data/domains" / spec["domain"]
    domain_text = (folder / "domain.pddl").read_text()
    domain = parse_domain(domain_text)
    example = parse_problem((folder / spec["example"]["problem_file"]).read_text())
    tasks = spec["tasks"]
    golds = [parse_problem(task["gold"]) for task in tasks]

    from docode.backends.vllm_backend import VllmBackend
    backend = VllmBackend(args.model, gpu_memory_utilization=args.gpu_memory_utilization,
                          enforce_eager=args.enforce_eager)
    print(f"\nmodel loaded in {backend.load_seconds:.1f}s: {args.model}", flush=True)

    prompts = [backend.chat_prompt(build_messages(domain_text, domain, spec["example"]["description"],
                                                  example, task["description"])) for task in tasks]
    n = len(tasks)

    def single_stage(grammar):
        text = None if grammar is None else grammar.to_gbnf()
        generations, seconds = backend.generate(prompts, [text] * n, args.max_tokens)
        replies = [g.text for g in generations]
        in_grammar = None if grammar is None else [grammar.accepts(reply) for reply in replies]
        return replies, in_grammar, sum(g.tokens for g in generations), seconds

    def two_stage(aligned):
        head = header_grammar(domain, aligned=aligned)
        headers, seconds = backend.generate(prompts, [head.to_gbnf()] * n, args.max_tokens)
        grammars = []
        for header in headers:
            try:
                grammars.append(body_grammar(domain, objects_from_header(header.text), aligned=aligned))
            except ValueError:  # the header ran into max_tokens without closing (:objects
                grammars.append(None)
        todo = [i for i, grammar in enumerate(grammars) if grammar is not None]
        bodies = {}
        if todo:
            generations, seconds_2 = backend.generate(
                [prompts[i] + headers[i].text for i in todo], [grammars[i].to_gbnf() for i in todo],
                args.max_tokens)
            bodies = dict(zip(todo, generations))
            seconds += seconds_2
        replies = [headers[i].text + (bodies[i].text if i in bodies else "") for i in range(n)]
        in_grammar = [i in bodies and head.accepts(headers[i].text) and grammars[i].accepts(bodies[i].text)
                      for i in range(n)]
        tokens = sum(g.tokens for g in headers) + sum(g.tokens for g in bodies.values())
        return replies, in_grammar, tokens, seconds

    levels = {
        "L0": lambda: single_stage(None),
        "L1": lambda: single_stage(generic_problem_grammar()),
        "L2": lambda: single_stage(domain_problem_grammar(domain)),
        "L3": lambda: two_stage(aligned=True),
        "L3-naive-split": lambda: two_stage(aligned=False),
    }

    results, rows = {}, []
    for level, run in levels.items():
        try:
            replies, in_grammar, tokens, seconds = run()
        except Exception:  # noqa: BLE001 - we want to see every failure
            print(f"\n!!! {level} failed:\n{traceback.format_exc()[-1500:]}", flush=True)
            rows.append(f"{level:<15} FAILED (see traceback above)")
            continue

        scores = [evaluate(domain, reply, gold) for reply, gold in zip(replies, golds)]
        results[level] = [{"task": t["id"], "reply": r, **s} for t, r, s in zip(tasks, replies, scores)]
        grammar_column = "-" if in_grammar is None else f"{sum(in_grammar)}/{n}"
        rows.append(f"{level:<15} conform {sum(s['conforms'] for s in scores)}/{n}   "
                    f"exact {sum(s['exact'] for s in scores)}/{n}   in-grammar {grammar_column:<4} "
                    f"{tokens:>5} tok  {tokens / seconds:>7.0f} tok/s")

        print(f"\n----- {level}: reply to task '{tasks[0]['id']}' -----\n{replies[0]}")
        for task, reply, score, ok in zip(tasks, replies, scores, in_grammar or [True] * n):
            if score["issues"] or not ok or not score["exact"]:
                print(f"\n  [{level}] {task['id']}: exact={score['exact']} in-grammar={ok} issues={score['issues']}")
                if task is not tasks[0]:
                    print("  reply: " + reply[:400].replace("\n", "\n         "))
        sys.stdout.flush()

    print("\n" + "=" * 78)
    print(f"SUMMARY  model={Path(args.model).name}  tasks={n}  (tok/s on {n} short prompts: a lower bound)")
    print("\n".join(rows))
    print("=" * 78)

    out = ROOT / "experiments/runs" / f"smoke-{time.strftime('%Y%m%d-%H%M%S')}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"model": args.model, "results": results}, indent=2, ensure_ascii=False))
    print(f"full replies saved to {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
