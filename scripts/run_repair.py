"""Feedback repair: the control that constrained decoding has to be compared against.

    python3 scripts/run_repair.py --from experiments/runs/Qwen3.8-27B-FP8-k4-gw \
        --base-url-var IAH_BASE_URL --key-var IAH_API_KEY

Constrained decoding prevents a mistake before it is written. The obvious
alternative is to let the model write whatever it likes and then tell it what
is wrong: the checker's complaints, and - when Fast Downward is installed -
that no plan exists. Same model, same prompt, same starting answers (they are
read from an existing run, so nothing changes but the repair), so the two
strategies can be put side by side on cost as well as accuracy.

The loop never sees the gold answer. That is the whole point: a repair loop
that peeked would measure nothing an agent could do at run time.

Writes experiments/runs/<source>-repair/, holding the original answers under
level "L0" and the repaired ones under "repair", so scripts/evaluate_run.py
scores both and prints how many tasks the repair fixed and how many it broke.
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

from docode.conformance import check_problem_text  # noqa: E402
from docode.extract import extract_pddl  # noqa: E402
from docode.gateway import GatewayError, complete, credentials, pick_model  # noqa: E402
from docode.grammar import domain_problem_grammar  # noqa: E402
from docode.pddl import parse_domain, parse_problem  # noqa: E402
from docode.prompt import build_messages  # noqa: E402
from docode.solver import solvable  # noqa: E402

FIXABLE = ("The problem file you wrote has these problems:\n\n{complaints}\n\n"
           "Write the corrected problem file only, in the same layout.")
CRITIQUE = ("Read the task description again and check your problem file against it: every fact "
            "the description states must appear, and nothing may appear that it does not state. "
            "If the file is already right, write it again unchanged. Write the problem file only.")

_print_lock = threading.Lock()


def complaints(domain, domain_text: str, text: str, use_planner: bool) -> tuple[list[str], str]:
    """What a verifier with no access to the gold answer can say; plus the kind of check that spoke."""
    pddl = extract_pddl(text)
    if pddl is None:
        return ["the reply does not contain a problem file"], "no_pddl"
    issues = check_problem_text(domain, pddl)
    if issues:
        return [f"in {issue.where}: {issue.message}" for issue in issues[:12]], "checker"
    if use_planner and solvable(domain_text, pddl) is False:
        return ["no plan exists: from the initial state the goal cannot be reached"], "planner"
    return [], "clean"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--from", dest="source", required=True, type=Path,
                        help="a run directory whose answers are the starting point")
    parser.add_argument("--level", default="L0", help="which level of that run to repair")
    parser.add_argument("--base-url-var", default="OPENAI_BASE_URL")
    parser.add_argument("--key-var", default="OPENAI_API_KEY")
    parser.add_argument("--model", help="default: whatever the source run used")
    parser.add_argument("--rounds", type=int, default=2, help="at most this many repair calls per task")
    parser.add_argument("--shots", type=int, help="default: whatever the source run used")
    parser.add_argument("--max-tokens", type=int, default=1024)
    parser.add_argument("--concurrency", type=int, default=8)
    parser.add_argument("--constrained", action="store_true",
                        help="write the repaired answer under the L2 grammar (constraints and "
                             "repair together, rather than as alternatives)")
    parser.add_argument("--critique", action="store_true",
                        help="when no checker or planner complaint is left, spend one round asking "
                             "the model to re-read the description. This is the only feedback that "
                             "can reach a semantic mistake without the gold answer.")
    parser.add_argument("--no-planner", action="store_true", help="skip the solvability check")
    args = parser.parse_args()

    source = args.source if args.source.is_absolute() else ROOT / args.source
    source_meta = json.loads((source / "meta.json").read_text())
    shots = args.shots if args.shots is not None else source_meta.get("shots", 4)

    try:
        base_url, key = credentials(args.base_url_var, args.key_var)
        model = args.model or source_meta.get("model") or pick_model(base_url, key)
    except GatewayError as error:
        print(error)
        return 2

    data = ROOT / "data/planetarium"
    tasks = {t["id"]: t for t in map(json.loads, (data / "subset.jsonl").open())}
    examples = json.loads((data / "examples.json").read_text())
    domain_texts = {path.stem: path.read_text() for path in (data / "domains").glob("*.pddl")}
    domains = {name: parse_domain(text) for name, text in domain_texts.items()}
    grammars = {name: domain_problem_grammar(domain).to_gbnf(comments=False)
                for name, domain in domains.items()} if args.constrained else {}

    records = [json.loads(line) for line in (source / "generations.jsonl").open()
               if json.loads(line)["level"] == args.level]
    if not records:
        print(f"{source.name} has no level {args.level}")
        return 1
    use_planner = not args.no_planner
    from docode.solver import find_planner
    if use_planner and find_planner() is None:
        print("Fast Downward not found: repairing on the checker's complaints only "
              "(see scripts/setup_planner.sh)")
        use_planner = False
    print(f"model: {model}   source: {source.name}/{args.level}   {len(records)} tasks   "
          f"rounds: {args.rounds}   planner: {'yes' if use_planner else 'no'}   "
          f"critique: {'yes' if args.critique else 'no'}")

    def repair(record: dict) -> dict:
        task = tasks[record["task_id"]]
        name = task["domain"]
        domain, domain_text = domains[name], domain_texts[name]
        shot_pairs = [(e["natural_language"], parse_problem(e["problem_pddl"]))
                      for e in examples[name][:shots]]
        messages = build_messages(domain_text, domain, None, None, task["natural_language"], shot_pairs)

        text, spent, reason = record["text"], record["tokens"], record["finish_reason"]
        trace, critiqued = [], False
        for _ in range(args.rounds):
            said, kind = complaints(domain, domain_text, text, use_planner)
            if not said:
                if not (args.critique and not critiqued):
                    break
                critiqued, kind, feedback = True, "critique", CRITIQUE
            else:
                feedback = FIXABLE.format(complaints="\n".join(f"- {line}" for line in said))
            trace.append({"kind": kind, "said": said})
            turn = messages + [{"role": "assistant", "content": text},
                               {"role": "user", "content": feedback}]
            body = {"model": model, "messages": turn, "temperature": 0,
                    "max_tokens": args.max_tokens, "chat_template_kwargs": {"enable_thinking": False}}
            if args.constrained:
                body["structured_outputs"] = {"grammar": grammars[name]}
            new_text, count, reason, _ = complete(base_url, key, body)
            spent += count
            if not new_text.strip():  # nothing came back; keep what we had
                trace[-1]["empty_reply"] = True
                break
            text = new_text
        final, _ = complaints(domain, domain_text, text, use_planner)
        return {"level": "repair", "task_id": record["task_id"], "text": text, "tokens": spent,
                "finish_reason": reason, "interventions": [], "rounds": len(trace),
                "trace": trace, "still_complains": final}

    done = [0]

    def run(record):
        result = repair(record)
        with _print_lock:
            done[0] += 1
            if done[0] % 20 == 0 or done[0] == len(records):
                print(f"      {done[0]}/{len(records)}", flush=True)
        return result

    started = time.time()
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        repaired = list(pool.map(run, records))
    seconds = time.time() - started

    tag = "-repair" + ("-constrained" if args.constrained else "") + ("-critique" if args.critique else "")
    out = ROOT / "experiments/runs" / (source.name + tag)
    out.mkdir(parents=True, exist_ok=True)
    with (out / "generations.jsonl").open("w") as handle:
        for record in records:  # the untouched starting point, so the report has a baseline
            handle.write(json.dumps({**record, "level": "L0"}, ensure_ascii=False) + "\n")
        for record in repaired:
            handle.write(json.dumps({k: v for k, v in record.items() if k not in ("trace", "still_complains")},
                                    ensure_ascii=False) + "\n")
    (out / "repair.json").write_text(json.dumps(
        [{"task_id": r["task_id"], "rounds": r["rounds"], "trace": r["trace"],
          "still_complains": r["still_complains"]} for r in repaired], indent=1, ensure_ascii=False))

    asked = sum(r["rounds"] for r in repaired)
    extra = sum(r["tokens"] for r in repaired) - sum(r["tokens"] for r in records)
    unresolved = sum(1 for r in repaired if r["still_complains"])
    kinds = {}
    for record in repaired:
        for step in record["trace"]:
            kinds[step["kind"]] = kinds.get(step["kind"], 0) + 1
    (out / "meta.json").write_text(json.dumps(
        {"model": model, "gateway": True, "shots": shots, "repair_of": f"{source.name}/{args.level}",
         "rounds": args.rounds, "constrained": args.constrained, "critique": args.critique,
         "planner": use_planner, "tasks": len(records), "repair_calls": asked,
         "extra_tokens": extra, "seconds": round(seconds, 1)}, indent=2))

    print(f"\n{asked} repair calls over {len(records)} tasks ({asked / len(records):.2f} per task), "
          f"{extra} extra tokens ({extra / len(records):.0f} per task), {seconds:.0f}s")
    print("what the verifier complained about: "
          + (", ".join(f"{kind} {count}" for kind, count in sorted(kinds.items())) or "nothing"))
    print(f"still complaining after repair: {unresolved}/{len(records)}")
    print(f"\nwritten to {out.relative_to(ROOT)}/ ; next: "
          f".venv-eval/bin/python scripts/evaluate_run.py {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
