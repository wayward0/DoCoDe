"""Ask a classical planner whether a problem file has a plan at all.

Solvability is the weakest useful check that no grammar can make: a problem
can be perfectly well-typed, conform to every rule of the domain, and still
describe a world the planner cannot get out of. It is also the check the
"verifiable LLM agent" literature leans on, which is why it is worth showing
on our own data how far it falls short of correctness - a problem can be
solvable and still mean something entirely different from what was asked.

Fast Downward is found on PATH or under tools/downward/. When it is not
installed every call returns None, and callers treat that as "no opinion"
rather than as a failure, so the rest of the pipeline runs without it.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEARCH = "astar(lmcut())"


def find_planner() -> list[str] | None:
    """The command that runs Fast Downward, or None if it is not installed."""
    override = os.environ.get("DOWNWARD")
    candidates = ([Path(override)] if override else []) + [
        ROOT / "tools/downward/fast-downward.py", ROOT / "tools/downward/build/bin/downward",
    ]
    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return [str(path)]
        if path.is_file():  # a .py without the executable bit
            return ["python3", str(path)]
    found = shutil.which("fast-downward.py") or shutil.which("fast-downward")
    return [found] if found else None


def solvable(domain_pddl: str, problem_pddl: str, seconds: int = 30) -> bool | None:
    """True if a plan exists, False if the planner proved none does, None if unsure.

    None covers both "Fast Downward is not installed" and "it ran out of time or
    could not read the file", because neither is evidence about the problem.
    """
    command = find_planner()
    if command is None:
        return None
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory)
        (work / "domain.pddl").write_text(domain_pddl)
        (work / "problem.pddl").write_text(problem_pddl)
        try:
            result = subprocess.run(
                command + ["--plan-file", str(work / "plan"), str(work / "domain.pddl"),
                           str(work / "problem.pddl"), "--search", SEARCH],
                cwd=work, capture_output=True, text=True, timeout=seconds,
            )
        except (subprocess.TimeoutExpired, OSError):
            return None
        # Fast Downward's documented exit codes: 0 plan found, 11/12 proved unsolvable.
        if result.returncode == 0:
            return True
        if result.returncode in (11, 12):
            return False
        output = result.stdout
        if "Solution found" in output:
            return True
        if "Completely explored state space" in output or "unsolvable" in output.lower():
            return False
        return None
