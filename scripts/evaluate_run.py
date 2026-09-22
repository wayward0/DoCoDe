"""Score generations against the Planetarium gold answers (CPU, no GPU needed).

    .venv-eval/bin/python scripts/evaluate_run.py experiments/runs/Qwen2.5-1.5B-Instruct [more runs ...]

Per output:
  parse   DoCoDe can read it                       (no syntax / unsupported construct)
  conform it breaks no rule of the domain           (docode.conformance)
  equiv   Planetarium judges it equivalent to gold  (graph isomorphism; the main metric)
Solvability is not checked here (it needs Fast Downward and VAL).

Writes results.json and results.md next to the generations.
"""

from __future__ import annotations

import argparse
import json
import signal
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.conformance import ELIMINATED_AT_LEVEL, IssueKind, check_problem_text  # noqa: E402
from docode.extract import extract_pddl  # noqa: E402
from docode.pddl import parse_domain  # noqa: E402

HEAVY = 0.5  # an intervention that removed at least this much probability mass
TRUNCATED = "truncated"
# Kinds that are not IssueKinds, with the lowest level that rules them out.
# Running out of tokens is prevented by no grammar: constrained levels are cut
# off at least as often as L0.
EXTRA_KINDS = {"no_pddl": 1, TRUNCATED: None}
UNREADABLE = {"no_pddl", TRUNCATED, IssueKind.SYNTAX.value, IssueKind.UNSUPPORTED.value}


def addressable(row: dict) -> bool:
    """Does this output contain a mistake that some constraint level rules out?"""
    return bool(row["kinds"]) and TRUNCATED not in row["kinds"]


def lowest_level(kind: str) -> int | None:
    return EXTRA_KINDS[kind] if kind in EXTRA_KINDS else ELIMINATED_AT_LEVEL.get(IssueKind(kind))


def _is_format_break(wanted: str | None) -> bool:
    """Was the model about to leave the answer format (end the turn, start a new one)?"""
    text = (wanted or "").strip()
    return not text or text.startswith("<|") or text in ("Human", "Assistant", "User", "```")


def mcnemar(fixed: int, broken: int) -> float:
    """Exact two-sided McNemar p-value from the discordant pairs.

    Both levels answer the same tasks, so only the tasks where they disagree carry
    information; under "no difference" each such task is a fair coin.
    """
    from math import comb

    n = fixed + broken
    if n == 0:
        return 1.0
    tail = sum(comb(n, k) for k in range(min(fixed, broken) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


class _Timeout(Exception):
    pass


def _alarm(signum, frame):
    raise _Timeout


def equivalent(gold: str, predicted: str, is_placeholder: bool, seconds: int = 30) -> bool:
    import planetarium

    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(seconds)
    try:
        return bool(planetarium.evaluate(gold, predicted, is_placeholder=is_placeholder,
                                         check_solveable=False)[2])
    except Exception:  # noqa: BLE001 - _Timeout, or a parser crash inside Planetarium
        return False
    finally:
        signal.alarm(0)


def classify(text: str, finish_reason: str | None, domain) -> tuple[str | None, list[str]]:
    """The extracted problem file, and what is wrong with it.

    An output cut off by the length limit before its file closed reads as a
    syntax error, but a grammar would not have saved it, so it is filed as
    "truncated" instead. An output that finished its file and then rambled on
    to the limit is judged on the file like any other.
    """
    pddl = extract_pddl(text)
    if pddl is None:
        kinds = ["no_pddl"]
    else:
        kinds = sorted({issue.kind.value for issue in check_problem_text(domain, pddl)})
    if finish_reason in ("length", "header_failed") and set(kinds) & UNREADABLE:
        kinds = [TRUNCATED]
    return pddl, kinds


def score(record: dict, task: dict, domain) -> dict:
    pddl, kinds = classify(record["text"], record["finish_reason"], domain)
    parse = not UNREADABLE & set(kinds)
    heavy = [step for step in record.get("interventions", []) if step["mass_above"] >= HEAVY]
    # A grammar that merely keeps the model inside the format is doing its job; what
    # matters is a grammar that rewrites content the model was committed to.
    derail = [step for step in heavy if not _is_format_break(step["preferred"])]
    return {
        "level": record["level"], "task_id": record["task_id"], "domain": task["domain"],
        "abstract": bool(task["init_is_abstract"] or task["goal_is_abstract"]),
        "parse": parse, "conform": not kinds, "kinds": kinds,
        "equiv": parse and equivalent(task["problem_pddl"], pddl, bool(task["is_placeholder"])),
        "tokens": record["tokens"], "truncated": record["finish_reason"] in ("length", "header_failed"),
        "error": record["finish_reason"] == "error",
        "interventions": len(record.get("interventions", [])), "heavy": len(heavy), "derail": len(derail),
        "heavy_examples": [(s["preferred"], s["token"], round(s["mass_above"], 3)) for s in derail[:3]],
    }


def pct(rows: list[dict], key: str) -> str:
    return f"{100 * sum(bool(r[key]) for r in rows) / len(rows):5.1f}" if rows else "    -"


def report(run: Path, tasks: dict, domains: dict) -> str:
    records = [json.loads(line) for line in (run / "generations.jsonl").open()]
    rows = [score(record, tasks[record["task_id"]], domains[tasks[record["task_id"]]["domain"]])
            for record in records]
    levels = list(dict.fromkeys(row["level"] for row in rows))
    by_level = {level: [r for r in rows if r["level"] == level] for level in levels}

    failed = Counter(r["level"] for r in rows if r["error"])
    warning = ([f"**WARNING: failed requests, not model answers, are scored as wrong here: "
                f"{', '.join(f'{level} {n}' for level, n in failed.items())}. Re-run those levels.**", ""]
               if failed else [])
    lines = [f"## {run.name}  ({len(by_level[levels[0]])} tasks)", "", *warning,
             "| level | parse % | conform % | **equiv %** | equiv explicit | equiv abstract | "
             "mean tokens | truncated | outputs the grammar kept in format | outputs the grammar "
             "steered mid-answer | equiv with / without steering |",
             "|---|---|---|---|---|---|---|---|---|---|---|"]
    for level, group in by_level.items():
        steered = [r for r in group if r["derail"]]
        untouched = [r for r in group if not r["derail"]]
        kept = [r for r in group if r["heavy"] and not r["derail"]]
        lines.append(
            f"| {level} | {pct(group, 'parse')} | {pct(group, 'conform')} | **{pct(group, 'equiv')}** | "
            f"{pct([r for r in group if not r['abstract']], 'equiv')} | "
            f"{pct([r for r in group if r['abstract']], 'equiv')} | "
            f"{sum(r['tokens'] for r in group) / len(group):.0f} | {sum(r['truncated'] for r in group)} | "
            f"{len(kept)} | {len(steered)} | {pct(steered, 'equiv')} / {pct(untouched, 'equiv')} |")

    lines += ["", "Equivalence by domain:", "", "| level | " + " | ".join(sorted(domains)) + " |",
              "|---|" + "---|" * len(domains)]
    for level, group in by_level.items():
        lines.append(f"| {level} | " + " | ".join(
            pct([r for r in group if r["domain"] == name], "equiv") for name in sorted(domains)) + " |")

    base = by_level.get("L0", [])
    if base:
        failures = [r for r in base if not r["equiv"]]
        kinds = Counter(kind for r in failures for kind in r["kinds"])
        semantic = sum(1 for r in failures if not r["kinds"])
        lines += ["", f"What is wrong with the {len(failures)} non-equivalent L0 outputs "
                      "(an output can have several kinds):", "",
                  "| kind | outputs | lowest level that prevents it |", "|---|---|---|",
                  f"| semantic only (reads fine, conforms, wrong meaning) | {semantic} | none |"]
        for kind, count in kinds.most_common():
            level = lowest_level(kind)
            lines.append(f"| {kind} | {count} | {'L' + str(level) if level else 'none'} |")
        if failures:
            fixable = sum(1 for r in failures if addressable(r))
            lines += ["", f"Addressable share: {fixable}/{len(failures)} = "
                          f"{100 * fixable / len(failures):.0f}% of L0 failures contain an error that some "
                          "constraint level rules out (truncated outputs excluded: no level prevents them)."]

    moves = Counter((ex[0], ex[1]) for r in rows if r["level"] != "L0" for ex in r["heavy_examples"])
    if moves:
        lines += ["", "Most frequent mid-answer steers (model wanted -> grammar forced):", ""]
        lines += [f"- {wanted!r} -> {forced!r}: {count}" for (wanted, forced), count in moves.most_common(8)]

    fixed = defaultdict(int)
    l0 = {r["task_id"]: r["equiv"] for r in base}
    for level, group in by_level.items():
        if level != "L0" and l0:
            fixed[level] = (sum(r["equiv"] and not l0[r["task_id"]] for r in group),
                            sum(not r["equiv"] and l0[r["task_id"]] for r in group))
    if fixed:
        lines += ["", "Relative to L0 (tasks fixed / tasks broken, exact McNemar p): " +
                  ", ".join(f"{level} +{f}/-{b} (p={mcnemar(f, b):.2g})" for level, (f, b) in fixed.items())]

    (run / "results.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False))
    text = "\n".join(lines) + "\n"
    (run / "results.md").write_text(text)
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", nargs="+", type=Path)
    args = parser.parse_args()

    data = ROOT / "data/planetarium"
    tasks = {task["id"]: task for task in map(json.loads, (data / "subset.jsonl").open())}
    domains = {path.stem: parse_domain(path.read_text()) for path in (data / "domains").glob("*.pddl")}
    for run in args.runs:
        print(report(run if run.is_absolute() else ROOT / run, tasks, domains))
    return 0


if __name__ == "__main__":
    sys.exit(main())
