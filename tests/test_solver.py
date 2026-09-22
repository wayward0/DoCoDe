import os
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path
from unittest import mock

from docode import solver


class SolverTests(unittest.TestCase):
    """docode.solver against a stand-in for Fast Downward's driver."""

    def driver(self, body: str) -> None:
        folder = tempfile.mkdtemp()
        path = Path(folder) / "fake-downward.py"
        path.write_text(textwrap.dedent(body))
        patch = mock.patch.dict(os.environ, {"DOWNWARD": str(path)})
        patch.start()
        self.addCleanup(patch.stop)

    def test_exit_codes(self):
        for code, expected in [(0, True), (2, True), (10, False), (11, False), (12, None), (23, None), (35, None)]:
            with self.subTest(code=code):
                self.driver(f"import sys; sys.exit({code})")
                self.assertIs(solver.solvable("(define)", "(define)"), expected)

    def test_the_files_reach_the_driver(self):
        self.driver("""
            import sys
            args = sys.argv[1:]
            domain, problem = args[args.index("--plan-file") + 2:args.index("--search")]
            ok = open(domain).read() == "D" and open(problem).read() == "P" and args[-1] == "eager_greedy([ff()])"
            sys.exit(0 if ok else 11)
        """)
        self.assertIs(solver.solvable("D", "P"), True)

    def test_a_timeout_kills_the_children_too(self):
        marker = Path(tempfile.mkdtemp()) / "child.pid"
        self.driver(f"""
            import subprocess, sys, time
            child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
            open({str(marker)!r}, "w").write(str(child.pid))
            time.sleep(60)
        """)
        started = time.time()
        self.assertIsNone(solver.solvable("D", "P", seconds=2))
        self.assertLess(time.time() - started, 20)
        pid = int(marker.read_text())
        time.sleep(0.5)
        with self.assertRaises(ProcessLookupError):
            os.kill(pid, 0)

    def test_without_a_planner_there_is_no_opinion(self):
        with mock.patch.dict(os.environ, {"DOWNWARD": "/nonexistent"}), \
                mock.patch.object(solver, "ROOT", Path("/nonexistent")), \
                mock.patch.object(solver.shutil, "which", lambda name: None):
            self.assertIsNone(solver.find_planner())
            self.assertIsNone(solver.solvable("D", "P"))
