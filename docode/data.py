"""Where the Planetarium subsets live, and how a run is named after one.

The original subset (blocksworld + gripper) is ``subset.jsonl``. A domain
added later gets a file of its own, ``subset-<name>.jsonl``, rather than being
drawn into the first one: the draw is seeded per cell in sorted order, so
adding a domain to the same draw would change which gripper tasks are picked.
Task ids are Planetarium's own and unique across files, so scoring can look a
task up in every subset at once.
"""

from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data/planetarium"


def subset_path(name: str | None = None, data: Path = DATA) -> Path:
    return data / (f"subset-{name}.jsonl" if name else "subset.jsonl")


def run_suffix(name: str | None = None) -> str:
    """Appended to a run directory's name, so each subset's runs stay apart."""
    return f"-{name}" if name else ""


def load_subset(name: str | None = None, data: Path = DATA) -> list[dict]:
    return [json.loads(line) for line in subset_path(name, data).open()]


def all_tasks(data: Path = DATA) -> dict[int, dict]:
    """Every task of every subset, by id."""
    tasks: dict[int, dict] = {}
    for path in sorted(data.glob("subset*.jsonl")):
        for line in path.open():
            task = json.loads(line)
            tasks[task["id"]] = task
    return tasks
