"""How large could the effect of each constraint level be? (CPU)

    python3 scripts/effect_sizes.py

"Not significant" only says a difference was not detected. To claim constraints
do not help, the claim has to be bounded: a 95% confidence interval for the
paired difference in accuracy (level minus L0), by Newcombe's method 10 (1998) -
Wilson intervals for each accuracy, combined with the correlation of the paired
outcomes, the correlation shrunk by a continuity correction. It stays sensible
when few or no tasks change, where the discordant pairs alone would give an
interval that is far too narrow.

Without the correction the interval covered the true difference only 93% of
the time in simulations shaped like our data (n = 100, high agreement, small
differences); with it, at least 95% everywhere - conservative when few tasks
change, which is the safe side for a claim of "at most this much".
tests/test_effect_sizes.py repeats that check.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.data import garbled, load_subset  # noqa: E402

Z = 1.959964


def wilson(k: int, n: int) -> tuple[float, float]:
    p, denominator = k / n, 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denominator
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denominator
    return max(0.0, centre - half), min(1.0, centre + half)


def paired_difference(both: int, only_new: int, only_old: int, neither: int) -> tuple[float, float, float]:
    """Accuracy of the new condition minus the old one, with a 95% interval (Newcombe method 10)."""
    n = both + only_new + only_old + neither
    new, old = (both + only_new) / n, (both + only_old) / n
    l1, u1 = wilson(both + only_new, n)
    l2, u2 = wilson(both + only_old, n)
    margins = (both + only_new) * (only_old + neither) * (both + only_old) * (only_new + neither)
    agreement = both * neither - only_new * only_old
    if agreement > n / 2:  # continuity correction of the correlation
        agreement -= n / 2
    elif agreement >= 0:
        agreement = 0
    phi = agreement / math.sqrt(margins) if margins else 0.0
    theta = new - old
    lower = theta - math.sqrt(max(0.0, (new - l1) ** 2 - 2 * phi * (new - l1) * (u2 - old) + (u2 - old) ** 2))
    upper = theta + math.sqrt(max(0.0, (u1 - new) ** 2 - 2 * phi * (u1 - new) * (old - l2) + (old - l2) ** 2))
    return theta, max(-1.0, lower), min(1.0, upper)


def cells(run: str, level: str, keep: set[int] | None) -> tuple[int, int, int, int] | None:
    rows = json.loads((ROOT / "experiments/runs" / run / "results.json").read_text())
    rows = [r for r in rows if keep is None or r["task_id"] in keep]
    old = {r["task_id"]: r["equiv"] for r in rows if r["level"] == "L0"}
    new = {r["task_id"]: r["equiv"] for r in rows if r["level"] == level}
    if not new:
        return None
    pairs = [(new[t], old[t]) for t in new]
    return (sum(a and b for a, b in pairs), sum(a and not b for a, b in pairs),
            sum(b and not a for a, b in pairs), sum(not a and not b for a, b in pairs))


def main() -> int:
    intact = {t["id"] for t in load_subset("floor-tile") if not garbled(t)}
    # Run directories are written out rather than pieced together: the GPU runner puts
    # the subset last (...-k4-floor-tile), the gateway runner before "-gw".
    settings = [("Qwen2.5-0.5B", "Qwen2.5-0.5B-Instruct-k4", None),
                ("Qwen2.5-1.5B", "Qwen2.5-1.5B-Instruct-k4", None),
                ("Qwen2.5-3B", "Qwen2.5-3B-Instruct-k4", None),
                ("Qwen2.5-7B", "Qwen2.5-7B-Instruct-k4", None),
                ("Qwen3-4B", "Qwen3-4B-k4-gw", None),
                ("Qwen3.8-27B", "Qwen3.8-27B-FP8-k4-gw", None),
                ("Qwen2.5-3B floor-tile (intact)", "Qwen2.5-3B-Instruct-k4-floor-tile", intact),
                ("Qwen2.5-7B floor-tile (intact)", "Qwen2.5-7B-Instruct-k4-floor-tile", intact),
                ("Qwen3-4B floor-tile (intact)", "Qwen3-4B-k4-floor-tile-gw", intact),
                ("Qwen3.8-27B floor-tile (intact)", "Qwen3.8-27B-FP8-k4-floor-tile-gw", intact)]
    missing = [run for _, run, _ in settings if not (ROOT / "experiments/runs" / run / "results.json").exists()]
    if missing:
        print("not scored yet, left out:", ", ".join(missing))
    levels = ("L1", "L2", "L3")
    lines = ["| setting | " + " | ".join(f"{l} − L0 [95% CI]" for l in levels) + " |",
             "|---|" + "---|" * len(levels)]
    pooled = {level: [0, 0, 0, 0] for level in levels}
    # A model that gets 0-1 of 100 tasks right cannot show a change either way; its pairs
    # only narrow the pooled interval. The second pooled row leaves such models out.
    floor = {"Qwen2.5-0.5B", "Qwen2.5-1.5B"}
    informative = {level: [0, 0, 0, 0] for level in levels}
    for label, run, keep in settings:
        if run in missing:
            continue
        row = []
        for level in levels:
            c = cells(run, level, keep)
            if c is None:
                row.append("-")
                continue
            pooled[level] = [a + b for a, b in zip(pooled[level], c)]
            if label not in floor:
                informative[level] = [a + b for a, b in zip(informative[level], c)]
            d, lo, hi = paired_difference(*c)
            row.append(f"{100 * d:+.0f} [{100 * lo:+.0f}, {100 * hi:+.0f}]")
        lines.append(f"| {label} | " + " | ".join(row) + " |")
    for title, cell in (("all settings pooled", pooled), ("pooled without 0.5B / 1.5B", informative)):
        lines.append(f"| **{title}** | " + " | ".join(
            "{:+.1f} [{:+.1f}, {:+.1f}] (n={})".format(*(100 * x for x in paired_difference(*cell[l])), sum(cell[l]))
            for l in levels) + " |")
    text = "\n".join(lines)
    (ROOT / "experiments/effect_sizes.md").write_text(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
