"""How many wrong answers can a verifier see without the gold answer? (CPU)

    .venv-eval/bin/python scripts/verify_run.py experiments/runs/Qwen3.8-27B-FP8-k4-gw [more runs ...]

Run after scripts/evaluate_run.py (it reads results.json). For every readable
output, two checks that an agent could run at run time (docode.verify):
invariants (is the described world possible?), solvability (does a plan
exist?) and, where the task description is in a template docode.verify reads
(floor-tile), consistency with what the description states outright. The interesting group is the wrong answers that already conform to the
domain: the ones no grammar and no conformance checker can see.

A verifier is only useful if it is quiet on right answers, so the report shows
how often it flags those too. Writes verify.json and verify.md next to the run.
"""

from __future__ import annotations

import argparse
import json
import signal
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.data import all_tasks  # noqa: E402
from docode.extract import extract_pddl  # noqa: E402
from docode.pddl import parse_problem  # noqa: E402
from docode.verify import description_mismatches, invariant_violations, solvable  # noqa: E402


class _Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise _Timeout


def check(domain: str, domain_text: str, text: str, description: str = "", seconds: int = 30) -> dict:
    pddl = extract_pddl(text)
    problem = parse_problem(pddl)
    violations = invariant_violations(domain, problem)
    mismatches = description_mismatches(domain, problem, description) if description else []
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(seconds)
    try:
        ok, why = solvable(domain, domain_text, pddl)
    except _Timeout:
        ok, why = None, "timed out"
    except Exception as error:  # noqa: BLE001 - a crash in the planner side is "no opinion"
        ok, why = None, f"{type(error).__name__}: {error}"[:200]
    finally:
        signal.alarm(0)
    return {"violations": violations, "mismatches": mismatches, "solvable": ok, "why": why}


def pct(n: int, d: int) -> str:
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "-"


def report(run: Path, domain_texts: dict) -> str:
    records = [json.loads(line) for line in (run / "generations.jsonl").open()]
    rows = json.loads((run / "results.json").read_text())
    if len(records) != len(rows):
        raise SystemExit(f"{run.name}: results.json is stale; run evaluate_run.py first")
    tasks = all_tasks()
    checked = []
    for record, row in zip(records, rows):
        if not row["parse"]:
            continue
        result = check(row["domain"], domain_texts[row["domain"]], record["text"],
                       tasks[row["task_id"]]["natural_language"])
        checked.append({**{k: row[k] for k in ("level", "task_id", "domain", "equiv", "conform")}, **result})

    lines = [f"## {run.name}", "",
             "| level | right answers flagged (false alarms) | wrong & conforming | caught: invariants | "
             "caught: unsolvable | caught: either | caught: description | caught: any | wrong & not conforming |",
             "|---|---|---|---|---|---|---|---|---|"]
    levels = list(dict.fromkeys(c["level"] for c in checked))
    for level in levels:
        group = [c for c in checked if c["level"] == level]
        right = [c for c in group if c["equiv"]]
        silent = [c for c in group if not c["equiv"] and c["conform"]]
        loud = [c for c in group if not c["equiv"] and not c["conform"]]
        state = lambda c: bool(c["violations"]) or c["solvable"] is False
        flagged = lambda c: state(c) or bool(c["mismatches"])
        lines.append(
            f"| {level} | {pct(sum(flagged(c) for c in right), len(right))} | {len(silent)} | "
            f"{pct(sum(bool(c['violations']) for c in silent), len(silent))} | "
            f"{pct(sum(c['solvable'] is False for c in silent), len(silent))} | "
            f"{pct(sum(state(c) for c in silent), len(silent))} | "
            f"{pct(sum(bool(c['mismatches']) for c in silent), len(silent))} | "
            f"{pct(sum(flagged(c) for c in silent), len(silent))} | {len(loud)} |")
    unknown = sum(c["solvable"] is None for c in checked)
    if unknown:
        lines += ["", f"Solvability undecided for {unknown} outputs (counted as not caught)."]
    examples = [c for c in checked if not c["equiv"] and c["conform"] and c["violations"]][:4]
    if examples:
        lines += ["", "What the invariants saw in wrong, conforming answers:", ""]
        lines += [f"- task {c['task_id']} ({c['domain']}, {c['level']}): {c['violations'][0]}" for c in examples]
    examples = [c for c in checked if not c["equiv"] and c["conform"] and c["mismatches"]][:4]
    if examples:
        lines += ["", "What the description check saw in wrong, conforming answers:", ""]
        lines += [f"- task {c['task_id']} ({c['domain']}, {c['level']}): {c['mismatches'][0]}" for c in examples]
    (run / "verify.json").write_text(json.dumps(checked, indent=1, ensure_ascii=False))
    text = "\n".join(lines) + "\n"
    (run / "verify.md").write_text(text)
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", nargs="+", type=Path)
    args = parser.parse_args()
    domain_texts = {path.stem: path.read_text() for path in (ROOT / "data/planetarium/domains").glob("*.pddl")}
    for run in args.runs:
        print(report(run if run.is_absolute() else ROOT / run, domain_texts))
    return 0


if __name__ == "__main__":
    sys.exit(main())
