"""Think only when the verifier objects: L0 first, L4 for the tasks it flags (CPU, offline).

    .venv-eval/bin/python scripts/gated_reasoning.py
    .venv-eval/bin/python scripts/gated_reasoning.py LEVEL RUN [RUN ...]   # print only, e.g. L4p for repeats

For each model: answer every task directly (L0); check each answer with the
checker and the gold-free verifiers of docode.verify; only where one of them
objects, use the answer written after reasoning instead. The verifier never
flags a right answer (verify_run.py shows 0 false alarms), so gating can only
replace answers that were already wrong.

Computed from runs that already exist - the L0 and reasoning outputs of each
model - rather than by running the policy live. Decoding is greedy, so a live
run would write the same answers, up to the run-to-run noise of a batched server.
Cost counts L0's tokens for every task plus the reasoning run's tokens for the
flagged ones; the verifier itself costs milliseconds of CPU.

Needs evaluate_run.py and verify_run.py to have been run on each run directory.

floor-tile is gated twice: by the state checks alone (invariants, solvability),
and with the description check added (docode.verify.description_mismatches),
which reads the task's input but never its answer.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from evaluate_run import mcnemar  # noqa: E402

sys.path.insert(0, str(ROOT))
from docode.data import garbled, load_subset  # noqa: E402


def intact_floor_tile() -> set[int]:
    """floor-tile tasks whose description states where the robots are (docode.data.garbled)."""
    return {t["id"] for t in load_subset("floor-tile") if not garbled(t)}


# label, run directory, [(name, level)] - prompted analysis exists for every model,
# native thinking only for the Qwen3 ones. floor-tile is scored on its intact tasks.
MODELS = [
    ("Qwen2.5-3B", "Qwen2.5-3B-Instruct-k4", [("prompted", "L4")]),
    ("Qwen2.5-7B", "Qwen2.5-7B-Instruct-k4", [("prompted", "L4")]),
    ("Qwen3-4B", "Qwen3-4B-k4-gw", [("prompted", "L4p"), ("native", "L4")]),
    ("Qwen3.8-27B", "Qwen3.8-27B-FP8-k4-gw", [("prompted", "L4p"), ("native", "L4")]),
    ("Qwen2.5-3B floor-tile", "Qwen2.5-3B-Instruct-k4-floor-tile", [("prompted", "L4")]),
    ("Qwen2.5-7B floor-tile", "Qwen2.5-7B-Instruct-k4-floor-tile", [("prompted", "L4")]),
    ("Qwen3-4B floor-tile", "Qwen3-4B-k4-floor-tile-gw", [("prompted", "L4p"), ("native", "L4")]),
    ("Qwen3.8-27B floor-tile", "Qwen3.8-27B-FP8-k4-floor-tile-gw", [("prompted", "L4p"), ("native", "L4")]),
]


def gate(run: Path, level: str, keep: set[int] | None = None, description: bool = False) -> dict:
    rows = [r for r in json.loads((run / "results.json").read_text()) if keep is None or r["task_id"] in keep]
    checked = {(v["level"], v["task_id"]): v for v in json.loads((run / "verify.json").read_text())}
    base = {r["task_id"]: r for r in rows if r["level"] == "L0"}
    think = {r["task_id"]: r for r in rows if r["level"] == level}

    def objects(task_id: int) -> bool:
        row = base[task_id]
        if not row["parse"] or not row["conform"]:
            return True  # the checker already speaks
        found = checked[("L0", task_id)]
        return bool(found["violations"]) or found["solvable"] is False \
            or (description and bool(found.get("mismatches")))

    flagged = {t for t in base if objects(t)}
    chosen = {t: think[t] if t in flagged else base[t] for t in base}
    n = len(base)
    fixed = sum(chosen[t]["equiv"] and not base[t]["equiv"] for t in base)
    broken = sum(base[t]["equiv"] and not chosen[t]["equiv"] for t in base)
    return {
        "tasks": n, "flagged": len(flagged),
        "equiv": {"L0": 100 * sum(r["equiv"] for r in base.values()) / n,
                  "always": 100 * sum(r["equiv"] for r in think.values()) / n,
                  "gated": 100 * sum(r["equiv"] for r in chosen.values()) / n},
        "tokens": {"L0": sum(r["tokens"] for r in base.values()) / n,
                   "always": sum(r["tokens"] for r in think.values()) / n,
                   "gated": sum(base[t]["tokens"] + (think[t]["tokens"] if t in flagged else 0) for t in base) / n},
        "fixed": fixed, "broken": broken, "p": mcnemar(fixed, broken),
        "flagged_right": sum(base[t]["equiv"] for t in flagged),
    }


def show_runs(level: str, names: list[str]) -> int:
    for name in names:
        floor_tile = "floor-tile" in name
        r = gate(ROOT / "experiments/runs" / name, level, intact_floor_tile() if floor_tile else None,
                 description=floor_tile)
        print(f"{name}: flagged {r['flagged']} (right {r['flagged_right']}), L0 / always / gated "
              + " / ".join(f"{r['equiv'][k]:.0f}%" for k in ("L0", "always", "gated"))
              + f", +{r['fixed']}/-{r['broken']}, p={r['p']:.2g}")
    return 0


def main() -> int:
    if len(sys.argv) > 2:
        return show_runs(sys.argv[1], sys.argv[2:])
    results, lines = [], ["| model | reasoning | verifier | flagged | L0 | always reason | **gated** "
                          "| tokens/task L0 / always / gated | gated vs L0 |", "|---|---|---|---|---|---|---|---|---|"]
    for label, run_name, variants in MODELS:
        run = ROOT / "experiments/runs" / run_name
        if not (run / "verify.json").exists():
            print(f"{label}: no verify.json yet (run verify_run.py), left out")
            continue
        keep = intact_floor_tile() if "floor-tile" in run_name else None
        verifiers = ["state", "state+description"] if "floor-tile" in run_name else ["state"]
        for (kind, level), verifier in ((v, w) for v in variants for w in verifiers):
            r = gate(run, level, keep, description=verifier != "state")
            results.append({"model": label, "reasoning": kind, "level": level, "verifier": verifier, **r})
            e, t = r["equiv"], r["tokens"]
            lines.append(f"| {label} | {kind} ({level}) | {verifier} | {r['flagged']} | {e['L0']:.0f} | {e['always']:.0f} | "
                         f"**{e['gated']:.0f}** | {t['L0']:.0f} / {t['always']:.0f} / {t['gated']:.0f} | "
                         f"+{r['fixed']}/-{r['broken']}, p={r['p']:.2g} |")
    out = ROOT / "experiments/gated_reasoning.json"
    out.write_text(json.dumps(results, indent=1))
    print("\n".join(lines))
    print(f"\nflagged right answers (should be 0): {sum(r['flagged_right'] for r in results)}")
    print(f"written to {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
