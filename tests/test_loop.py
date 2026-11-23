"""The pieces of scripts/run_loop.py: fact hiding, and the loop against a fake gateway."""

import contextlib
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from docode.pddl import Problem, parse_problem
from docode.simulate import parse_actions, run_plan
from docode.verify import invariant_violations
from .scripts import script
from .test_gateway_client import FakeGateway, reply

# blocks, written the way Planetarium's descriptions state them
BELIEF = ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b c)\n"
          "  (:init\n    (on-table a) (on b a) (on-table c) (clear b) (clear c) (arm-empty))\n"
          "  (:goal (and\n    (on a b) (on b c)))\n)")
# a plan that assumes a is free on the table: pickup a will trip if a is secretly loaded
PLAN = [("unstack", "b", "a"), ("stack", "b", "c"), ("pickup", "a"), ("stack", "a", "b")]
ROOT = Path(__file__).resolve().parent.parent
DOMAIN_TEXT = (ROOT / "data/planetarium/domains/blocksworld.pddl").read_text()


class HideFactTests(unittest.TestCase):
    def setUp(self):
        self.problem = parse_problem(BELIEF)
        self.actions = parse_actions(DOMAIN_TEXT)

    def test_the_hidden_state_is_physical_differs_and_trips_the_plan(self):
        truth, note = script("run_loop").hide_a_fact(self.problem, self.actions, PLAN)
        true_problem = Problem(self.problem.name, self.problem.domain_name, self.problem.objects,
                               truth, self.problem.goal)
        self.assertEqual(invariant_violations("blocksworld", true_problem), [])
        self.assertNotEqual(set(truth), set(self.problem.init))
        ok, why = run_plan(self.actions, true_problem, PLAN)
        self.assertFalse(ok)
        self.assertIn("precondition", why)

    def test_a_held_block_is_never_relocated(self):
        held = parse_problem(BELIEF.replace("(arm-empty)", "(holding a) (arm-empty)"))
        module = script("run_loop")
        for candidate in range(6):
            result = module.hide_a_fact(held, self.actions, PLAN)
            if result is None:
                break
            self.assertNotIn("a is not", result[1], "the arm holds a; a must stay put")


class LoopTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        data = self.root / "data/planetarium"
        (data / "domains").mkdir(parents=True)
        # the Planetarium domain, not the classic one from helpers: the loop plans with Planetarium
        shutil.copy(Path(ROOT) / "data/planetarium/domains/blocksworld.pddl", data / "domains/blocksworld.pddl")
        example = {"natural_language": "Three blocks.", "problem_pddl": BELIEF}
        (data / "examples.json").write_text(json.dumps({"blocksworld": [example]}))
        with (data / "subset.jsonl").open("w") as handle:
            handle.write(json.dumps({"id": 7, "name": "t", "domain": "blocksworld",
                                     "natural_language": "a on b; b on c; c on table.",
                                     "problem_pddl": BELIEF, "is_placeholder": False}) + "\n")

    def test_failure_feedback_leads_to_a_revised_problem(self):
        module = script("run_loop")
        # the model writes the belief; the loop hides a fact, the plan trips, the model
        # revises - the fake gateway hands back the same file, whose plan the loop then
        # replans and executes; recovered or not, the audit must show the full round
        revised = ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b c)\n"
                   "  (:init\n    (on-table a) (on-table b) (on-table c) "
                   "(clear a) (clear b) (clear c) (arm-empty))\n"
                   "  (:goal (and\n    (on a b) (on b c)))\n)")
        fake = FakeGateway([reply(BELIEF), reply(revised)])
        self.addCleanup(fake.close)
        argv = ["--base-url-var", "U", "--key-var", "K", "--model", "m", "--rounds", "1"]
        env = {**os.environ, "U": fake.url, "K": "key", "no_proxy": "*"}
        with mock.patch("sys.argv", ["run_loop.py", *argv]), \
                mock.patch.object(module, "ROOT", self.root), \
                mock.patch.dict("os.environ", env, clear=True), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(module.main(), 0)
        run = self.root / "experiments/runs/m-k4-loop"
        audits = [json.loads(line) for line in (run / "loop.jsonl").read_text().splitlines()]
        self.assertEqual(len(audits), 1)
        audit = audits[0]
        self.assertEqual(audit["task_id"], 7)
        self.assertTrue(audit.get("hidden"))
        outcomes = [r["outcome"] for r in audit["rounds"]]
        self.assertEqual(outcomes[0], "failed")
        self.assertTrue(any("told" in r for r in audit["rounds"]), "the model must be told what failed")
        self.assertTrue(audit["success"], "the revision names the truth, so the replanned plan must run")


if __name__ == "__main__":
    unittest.main()
