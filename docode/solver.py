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
import signal
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Only existence matters, not plan length: greedy search with duplicate detection is
# complete, and the FF heuristic prunes only states from which the goal is truly
# unreachable, so "exhausted" is a proof of unsolvability.
SEARCH = "eager_greedy([ff()])"
# Fast Downward's driver exit codes (driver/returncodes.py).
PLAN_FOUND = {0, 1, 2, 3}  # 1-3: found a plan, then ran out of memory and/or time
PROVED_UNSOLVABLE = {10, 11}  # 10 by the translator, 11 by the search
# 12 is an incomplete search giving up: no proof either way, like a timeout.


def find_planner() -> list[str] | None:
    """The command that runs Fast Downward's driver, or None if it is not installed."""
    override = os.environ.get("DOWNWARD")
    for path in ([Path(override)] if override else []) + [ROOT / "tools/downward/fast-downward.py"]:
        if path.is_file():
            return [sys.executable, str(path)]  # the driver is a Python script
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
            # Its own process group: the driver starts the translator and the search as
            # children, and killing only the driver on a timeout would orphan them.
            process = subprocess.Popen(
                command + ["--plan-file", str(work / "plan"), str(work / "domain.pddl"),
                           str(work / "problem.pddl"), "--search", SEARCH],
                cwd=work, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True,
            )
        except OSError:
            return None
        try:
            code = process.wait(timeout=seconds)
        except subprocess.TimeoutExpired:
            os.killpg(process.pid, signal.SIGKILL)
            process.wait()
            return None
        if code in PLAN_FOUND:
            return True
        if code in PROVED_UNSOLVABLE:
            return False
        return None
