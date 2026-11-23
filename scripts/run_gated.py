"""Run verifier-gated reasoning live, instead of composing it offline.

    python3 scripts/run_gated.py --base-url-var IAH_BASE_URL --key-var IAH_API_KEY \
        --subset floor-tile --reasoning native [--reasoning prompted]

The policy, one task at a time:
  1. answer directly (L0);
  2. check the answer with the gold-free verifiers (docode.verify): state
     invariants, solvability and, for floor-tile, consistency with what the
     task description states;
  3. only where one of them objects, think first and answer under the domain
     grammar (L4 with native thinking, L4p with prompted analysis);
     unflagged tasks keep the L0 answer.

The offline composition in scripts/gated_reasoning.py predicted that a live
run reproduces it (greedy decoding), up to run-to-run noise. This script is
that prediction put to the test. Writes a run directory like the other
runners, with a "gated" level holding every task's final answer next to its
"L0" - so evaluate_run.py and verify_run.py score it unchanged, and
docode.compare (or reading results.json) gives gated vs L0 on the same tasks.

Floor-tile is scored on all 100 tasks; the intact-50 filter belongs to the
analysis (docode.data.garbled), not to the run.
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.gateway import GatewayError, complete, credentials, pick_model  # noqa: E402
from docode.data import all_tasks, load_subset, run_suffix  # noqa: E402
from docode.extract import extract_pddl  # noqa: E402
from docode.grammar import domain_problem_grammar  # noqa: E402
from docode.pddl import parse_domain, parse_problem  # noqa: E402
from docode.prompt import ANALYSE, RECALL, build_messages  # noqa: E402
from docode.verify import description_mismatches, invariant_violations, solvable  # noqa: E402

THINK_BUDGET = 8192  # same as run_gateway.py, so the reasoning stage matches the offline L4

_print_lock = threading.Lock()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url-var", default="OPENAI_BASE_URL")
    parser.add_argument("--key-var", default="OPENAI_API_KEY")
    parser.add_argument("--model", help="default: the first chat-looking model the gateway lists")
    parser.add_argument("--subset", help="data/planetarium/subset-<name>.jsonl (e.g. floor-tile)")
    parser.add_argument("--reasoning", choices=("native", "prompted"), default="native",
                        help="how the flagged tasks think: native = the model's thinking mode, "
                             "prompted = asked for a written analysis with thinking off")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--shots", type=int, default=4)
    parser.add_argument("--max-tokens", type=int, default=1024, help="budget of the answer stages")
    parser.add_argument("--concurrency", type=int, default=8)
    args = parser.parse_args()

    try:
        base_url, key = credentials(args.base_url_var, args.key_var)
        model = args.model or pick_model(base_url, key)
    except GatewayError as error:
        print(error)
        return 2
    print(f"model: {model}, reasoning: {args.reasoning}")

    data = ROOT / "data/planetarium"
    tasks = load_subset(args.subset, data)[:args.limit]
    catalog = all_tasks()  # descriptions of every subset, for the description check
    examples = json.loads((data / "examples.json").read_text())
    domain_texts = {path.stem: path.read_text() for path in (data / "domains").glob("*.pddl")}
    domains = {name: parse_domain(text) for name, text in domain_texts.items()}
    grammars = {name: domain_problem_grammar(domain).to_gbnf(comments=False)
                for name, domain in domains.items()}

    conversations = []
    for task in tasks:
        shots = [(e["natural_language"], parse_problem(e["problem_pddl"])) for e in examples[task["domain"]][:args.shots]]
        conversations.append(build_messages(domain_texts[task["domain"]], domains[task["domain"]], None, None,
                                            task["natural_language"], shots))

    def ask(messages, grammar: str | None = None, thinking: bool = False, max_tokens: int | None = None):
        # Thinking off by default, exactly as the offline runs were made (run_gateway.py
        # without --thinking): a live run must answer with the same L0 the composition used.
        body = {"model": model, "messages": messages, "temperature": 0, "max_tokens": max_tokens or args.max_tokens}
        if not thinking:
            body["chat_template_kwargs"] = {"enable_thinking": False}
        if grammar is not None:
            body["structured_outputs"] = {"grammar": grammar}
        return complete(base_url, key, body)

    def in_parallel(jobs):
        results = [None] * len(jobs)
        done = [0]

        def run(index_and_job):
            index, job = index_and_job
            try:
                results[index] = job()
            except GatewayError as error:
                results[index] = ("", 0, "error", "")
                with _print_lock:
                    print(f"      ! request failed: {error}", flush=True)
            with _print_lock:
                done[0] += 1
                if done[0] % 20 == 0 or done[0] == len(jobs):
                    print(f"      {done[0]}/{len(jobs)}", flush=True)

        with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
            list(pool.map(run, enumerate(jobs)))
        return results

    # Stage 1: L0 for every task.
    print(f"[{time.strftime('%H:%M:%S')}] L0: {len(tasks)} tasks ...", flush=True)
    direct = in_parallel([(lambda m=messages: ask(m)) for messages in conversations])

    # Stage 2: the verifiers, on CPU, between the two model calls.
    flagged, reasons = [], {}
    for index, task in enumerate(tasks):
        try:
            if direct[index][2] == "error" or not extract_pddl(direct[index][0]).strip():
                raise ValueError("no readable problem file")
            problem = parse_problem(extract_pddl(direct[index][0]))
            why = [f"init/goal: {m}" for m in invariant_violations(domains[task["domain"]], problem)]
            ok, note = solvable(task["domain"], domain_texts[task["domain"]], extract_pddl(direct[index][0]))
            if ok is False:
                why.append(f"solvability: {note}")
            why += [f"description: {m}" for m in
                    description_mismatches(domains[task["domain"]], problem, catalog[task["id"]]["natural_language"])]
        except Exception as error:  # noqa: BLE001 - an unreadable answer is the checker's business
            why = [f"unreadable: {type(error).__name__}"]
        if why:
            flagged.append(index)
            reasons[index] = why
    print(f"      flagged {len(flagged)}/{len(tasks)}: {', '.join(str(tasks[i]['id']) for i in flagged[:8])}"
          f"{' ...' if len(flagged) > 8 else ''}", flush=True)

    # Stage 3: think, only for the flagged ones, then answer under the domain grammar.
    def reconsider(index):
        messages = conversations[index]
        if args.reasoning == "prompted":
            thought = ask(messages + [{"role": "user", "content": ANALYSE}], thinking=False)
            analysis = thought[0].strip()
        else:
            thought = ask(messages, None, thinking=True, max_tokens=max(args.max_tokens, THINK_BUDGET))
            analysis = thought[3].strip()  # the reasoning, kept out of the visible reply
            messages = messages + ([{"role": "user", "content": RECALL.format(analysis=analysis)}] if analysis else [])
        text, count, reason, _ = ask(messages, grammars[tasks[index]["domain"]], thinking=False)
        # prompted analysis lives in the visible reply (thought[0]); native in the
        # hidden reasoning (thought[3]). Either way it belongs in the "reasoning" field.
        return (text, thought[1] + count, reason if analysis else "no_analysis",
                analysis if args.reasoning == "prompted" else thought[3])

    rethink = {}
    if flagged:
        print(f"[{time.strftime('%H:%M:%S')}] {args.reasoning} reasoning for {len(flagged)} flagged tasks ...", flush=True)
        for index, result in zip(flagged, in_parallel([(lambda i=i: reconsider(i)) for i in flagged])):
            rethink[index] = result

    # native and prompted must not share a directory: the prompted run of this pair
    # overwrote the native one before this suffix distinguished them
    suffix = "-gated-live-prompted" if args.reasoning == "prompted" else "-gated-live"
    out = ROOT / "experiments/runs" / f"{model.replace('/', '_')}-k{args.shots}{run_suffix(args.subset)}{suffix}"
    out.mkdir(parents=True, exist_ok=True)
    with (out / "generations.jsonl").open("w") as handle:
        for index, task in enumerate(tasks):
            row = {"level": "L0", "task_id": task["id"], **dict(zip(
                ("text", "tokens", "finish_reason", "reasoning"), direct[index])), "interventions": []}
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            if index in flagged:
                final = rethink.get(index, ("", 0, "error", ""))
                level = "L4p" if args.reasoning == "prompted" else "L4"
                row = {"level": level, "task_id": task["id"], "text": final[0], "tokens": final[1],
                       "finish_reason": final[2], "reasoning": final[3], "flagged_by": reasons[index],
                       "interventions": []}
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
                row = {"level": "gated", "task_id": task["id"], "text": final[0], "tokens": final[1],
                       "finish_reason": final[2], "from": level, "interventions": []}
            else:
                row = {"level": "gated", "task_id": task["id"], "text": direct[index][0],
                       "tokens": direct[index][1], "finish_reason": direct[index][2], "from": "L0",
                       "interventions": []}
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")

    spent = sum(row["tokens"] for row in
                (json.loads(line) for line in (out / "generations.jsonl").read_text().splitlines())
                if row["level"] == "gated")
    meta = {"model": model, "gateway": True, "shots": args.shots, "subset": args.subset or "",
            "gated": True, "reasoning": args.reasoning, "max_tokens": args.max_tokens,
            "tasks": len(tasks), "flagged": len(flagged), "tokens_gated_total": spent, "levels": {}}
    (out / "meta.json").write_text(json.dumps(meta, indent=1))
    print(f"wrote {out.relative_to(ROOT)} ({len(flagged)}/{len(tasks)} thought; {spent} tokens spent on final answers)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
