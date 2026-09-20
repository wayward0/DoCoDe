"""Why are outputs not equivalent to gold? Fact-level diff for the explicit tasks (CPU).

    python3 scripts/inspect_run.py experiments/runs/Qwen2.5-3B-Instruct --level L0

Both kinds of description fix the object names ("You have 4 blocks, b1 through
b4"), so predicted and gold can be compared as plain sets of facts, no
isomorphism needed. --only explicit|abstract narrows it; abstract tasks are
where a strong model still fails. Standard library only.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.extract import extract_pddl  # noqa: E402
from docode.pddl import iter_atoms, parse_problem  # noqa: E402


def show(atoms) -> str:
    return " ".join("(" + " ".join(a) + ")" for a in sorted(atoms)) or "-"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run", type=Path)
    parser.add_argument("--level", default="L0")
    parser.add_argument("--examples", type=int, default=3)
    parser.add_argument("--only", choices=("explicit", "abstract"), help="restrict to one kind of task")
    args = parser.parse_args()

    run = args.run if args.run.is_absolute() else ROOT / args.run
    tasks = {t["id"]: t for t in map(json.loads, (ROOT / "data/planetarium/subset.jsonl").open())}
    records = [r for r in map(json.loads, (run / "generations.jsonl").open()) if r["level"] == args.level]

    outcome, patterns, shown = Counter(), Counter(), 0
    for record in records:
        task = tasks[record["task_id"]]
        abstract = bool(task["init_is_abstract"] or task["goal_is_abstract"])
        if args.only and abstract != (args.only == "abstract"):
            continue
        if record["finish_reason"] in ("length", "header_failed"):
            tail = record["text"][-300:]
            lines = [line.strip() for line in tail.splitlines() if line.strip()]
            looping = len(lines) >= 4 and len(set(lines)) <= len(lines) // 2
            outcome["truncated: repeating itself" if looping else "truncated: other"] += 1
            continue
        try:
            predicted = parse_problem(extract_pddl(record["text"]) or "")
        except Exception:  # noqa: BLE001
            outcome["unreadable"] += 1
            continue
        gold = parse_problem(task["problem_pddl"])
        diffs = {
            "init: facts missing": set(gold.init) - set(predicted.init),
            "init: facts invented": set(predicted.init) - set(gold.init),
            "goal: facts missing": set(iter_atoms(gold.goal)) - set(iter_atoms(predicted.goal)),
            "goal: facts invented": set(iter_atoms(predicted.goal)) - set(iter_atoms(gold.goal)),
        }
        if {n for n, _ in predicted.objects} != {n for n, _ in gold.objects}:
            patterns["objects differ from gold"] += 1
        wrong = [name for name, atoms in diffs.items() if atoms]
        if not wrong:
            outcome["same facts as gold"] += 1
            continue
        outcome[f"facts differ ({'abstract' if abstract else 'explicit'})"] += 1
        for name in wrong:
            patterns[name] += 1
        goal_in_init = diffs["init: facts invented"] & set(iter_atoms(gold.goal))
        if goal_in_init:
            patterns["  of which: goal facts written into init"] += 1
        for atoms in (diffs["init: facts missing"], diffs["goal: facts missing"]):
            for atom in atoms:
                patterns[f"  missing predicate: {atom[0]}"] += 1
        if shown < args.examples:
            shown += 1
            print(f"--- task {task['id']} ({task['domain']}, {task['num_objects']} objects, "
                  f"{'abstract' if abstract else 'explicit'})")
            print("    " + " / ".join(task["natural_language"].split("\n")[:3])[:200])
            for name, atoms in diffs.items():
                if atoms:
                    print(f"    {name:<22} {show(atoms)[:300]}")

    print(f"\n=== {run.name} / {args.level}: {len(records)} outputs")
    for name, count in outcome.most_common():
        print(f"{count:>4}  {name}")
    print("\namong the outputs whose facts differ (one output can show several):")
    for name, count in sorted(patterns.items(), key=lambda kv: (kv[0].startswith("  "), -kv[1])):
        print(f"{count:>4}  {name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
