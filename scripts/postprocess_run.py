"""Apply post-processing to a stored run's unconstrained outputs (no model, no GPU).

    .venv-eval/bin/python scripts/postprocess_run.py experiments/runs/Qwen3-4B-k4-floor-tile-gw

Writes a new run directory ``<run>-postprocessed`` holding the run's own levels plus PPp, PPn
and PPa (docode.postprocess), and GP+PPp if the run has level GP, so scripts/evaluate_run.py scores them side by side. The
original directory is only read.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from docode.data import all_tasks  # noqa: E402
from docode.pddl import parse_domain  # noqa: E402
from docode.postprocess import STEPS, postprocess  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("runs", nargs="+", type=Path)
    args = parser.parse_args()
    data = ROOT / "data/planetarium"
    tasks = all_tasks(data)
    domains = {path.stem: parse_domain(path.read_text()) for path in (data / "domains").glob("*.pddl")}
    for run in args.runs:
        run = run if run.is_absolute() else ROOT / run
        records = [json.loads(line) for line in (run / "generations.jsonl").read_text().splitlines() if line.strip()]
        plain = [r for r in records if r["level"] == "L0"]
        for step in STEPS:
            for r in plain:
                text = postprocess(r["text"], domains[tasks[r["task_id"]]["domain"]], step)
                records.append({**r, "level": step, "text": text, "interventions": []})
        # grammar prompting is as free to drop a parenthesis as L0, so it gets the same repair
        for r in [r for r in records if r["level"] == "GP"]:
            text = postprocess(r["text"], domains[tasks[r["task_id"]]["domain"]], "PPp")
            records.append({**r, "level": "GP+PPp", "text": text, "interventions": []})
        out = run.with_name(run.name + "-postprocessed")
        out.mkdir(exist_ok=True)
        (out / "generations.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in records))
        meta = json.loads((run / "meta.json").read_text()) | {"postprocessed_from": run.name}
        (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2))
        print(f"{out.relative_to(ROOT)}: {len(plain)} L0 outputs x {len(STEPS)} steps")
    return 0


if __name__ == "__main__":
    sys.exit(main())
