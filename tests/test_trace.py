"""docode.trace (the step-by-step proof), docode.narrate, and the optimal planner."""

import os
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest import mock

from docode import solver
from docode.narrate import say_action, say_fact
from docode.pddl import parse_problem
from docode.simulate import parse_actions, run_plan
from docode.trace import INIT, render, to_json, trace_plan

ROOT = Path(__file__).resolve().parent.parent
DOMAIN_TEXT = (ROOT / "data/planetarium/domains/blocksworld.pddl").read_text()
PROBLEM = ("(define (problem p) (:domain blocksworld) (:objects a b c)"
           " (:init (on-table a) (on b a) (on-table c) (clear b) (clear c) (arm-empty))"
           " (:goal (and (on a b) (on b c))))")
PLAN = [("unstack", "b", "a"), ("stack", "b", "c"), ("pickup", "a"), ("stack", "a", "b")]


class TraceTests(unittest.TestCase):
    def setUp(self):
        self.actions = parse_actions(DOMAIN_TEXT)
        self.problem = parse_problem(PROBLEM)

    def test_every_precondition_is_traced_to_where_it_came_from(self):
        trace = trace_plan(self.actions, self.problem.init, self.problem.goal, PLAN)
        self.assertTrue(trace.ok)
        sources = {step.index: {lit.atom: lit.source for lit in step.preconditions} for step in trace.steps}
        self.assertEqual(sources[1][("on", "b", "a")], INIT)
        self.assertEqual(sources[2][("holding", "b")], 1)  # unstack b a made it true
        self.assertEqual(sources[3][("clear", "a")], 1)  # so did it for a
        self.assertEqual(sources[3][("arm-empty",)], 2)  # stack b c freed the arm
        goal = {lit.atom: lit.source for lit in trace.goal}
        self.assertEqual(goal, {("on", "a", "b"): 4, ("on", "b", "c"): 2})

    def test_effects_list_only_what_changed(self):
        trace = trace_plan(self.actions, self.problem.init, self.problem.goal, PLAN)
        first = trace.steps[0]
        self.assertIn(("holding", "b"), first.added)
        self.assertIn(("on", "b", "a"), first.deleted)
        self.assertNotIn(("clear", "c"), first.added + first.deleted)

    def test_agrees_with_run_plan(self):
        # the proof and the simulator must never disagree on whether a plan works
        for plan in (PLAN, PLAN[1:], PLAN[:2], PLAN[:1] + [("pickup", "b")], [("fly", "a")], [("pickup",)]):
            with self.subTest(plan=plan):
                ok, _ = run_plan(self.actions, self.problem, plan)
                self.assertEqual(trace_plan(self.actions, self.problem.init, self.problem.goal, plan).ok, ok)

    def test_a_failing_step_names_the_false_literal_and_stops(self):
        trace = trace_plan(self.actions, self.problem.init, self.problem.goal, PLAN[1:])
        self.assertEqual(trace.failed_at, 1)
        self.assertEqual(len(trace.steps), 1)
        false = [lit.atom for lit in trace.steps[0].preconditions if not lit.holds]
        self.assertEqual(false, [("holding", "b")])

    def test_a_plan_that_ends_short_of_the_goal(self):
        trace = trace_plan(self.actions, self.problem.init, self.problem.goal, PLAN[:2])
        self.assertIsNone(trace.failed_at)
        self.assertFalse(trace.reached_goal)
        self.assertEqual([lit.atom for lit in trace.goal if not lit.holds], [("on", "a", "b")])

    def test_render_and_json(self):
        trace = trace_plan(self.actions, self.problem.init, self.problem.goal, PLAN)
        text = "\n".join(render(trace, "blocksworld"))
        self.assertIn("第 1 步的效果", text)
        self.assertIn("把积木 b 从积木 a 上取下", text)
        self.assertIn("目标达成", text)
        self.assertEqual(to_json(trace)["steps"][3]["action"], ["stack", "a", "b"])


class NarrateTests(unittest.TestCase):
    def test_templates_and_fallbacks(self):
        self.assertEqual(say_action("blocksworld", ("stack", "a", "b")), "把手中的积木 a 叠到积木 b 上")
        self.assertEqual(say_action("gripper", ("pick", "ball1", "rooma", "left")), "在 rooma 用夹爪 left 抓起球 ball1")
        self.assertEqual(say_action("unknown-domain", ("go", "x")), "执行 (go x)")
        self.assertEqual(say_action("blocksworld", ("stack", "a")), "执行 (stack a)")  # too few arguments
        self.assertEqual(say_fact("floor-tile", ("up", "t1", "t2")), "t1 在 t2 正上方")
        self.assertEqual(say_fact("blocksworld", ("clear", "a"), False), "并非「a 上面是空的」")

    def test_every_planetarium_action_has_a_template(self):
        for name in ("blocksworld", "gripper", "floor-tile"):
            text = (ROOT / f"data/planetarium/domains/{name}.pddl").read_text()
            for action, schema in parse_actions(text).items():
                with self.subTest(domain=name, action=action):
                    sentence = say_action(name, (action, *[f"o{i}" for i in range(len(schema.params))]))
                    self.assertFalse(sentence.startswith("执行 ("))


class OptimalPlanTests(unittest.TestCase):
    def driver(self, body: str) -> None:
        path = Path(tempfile.mkdtemp()) / "fake-downward.py"
        path.write_text(textwrap.dedent(body))
        patch = mock.patch.dict(os.environ, {"DOWNWARD": str(path)})
        patch.start()
        self.addCleanup(patch.stop)

    def test_plan_file_is_read(self):
        self.driver("""
            import sys
            args = sys.argv[1:]
            assert args[-1] == "astar(lmcut())"
            open(args[args.index("--plan-file") + 1], "w").write("(pickup a)\\n(stack a b)\\n; cost = 2 (unit cost)\\n")
        """)
        result = solver.optimal_plan("D", "P")
        self.assertEqual((result.status, result.plan, result.cost), ("optimal", [("pickup", "a"), ("stack", "a", "b")], 2))

    def test_unsolvable_and_unknown(self):
        self.driver("import sys; sys.exit(11)")
        self.assertEqual(solver.optimal_plan("D", "P").status, "unsolvable")
        self.driver("import sys; sys.exit(0)")  # claims success but writes no plan
        self.assertEqual(solver.optimal_plan("D", "P").status, "unknown")
        self.driver("import sys; sys.exit(2)")  # found something, then ran out of memory
        self.assertEqual(solver.optimal_plan("D", "P").status, "unknown")

    @unittest.skipUnless((ROOT / "tools/downward/fast-downward.py").is_file(), "Fast Downward not built")
    def test_real_planner_finds_the_shortest_plan(self):
        with mock.patch.dict(os.environ, {"DOWNWARD": ""}):
            result = solver.optimal_plan(DOMAIN_TEXT, PROBLEM)
        self.assertEqual(result.status, "optimal")
        self.assertEqual(result.cost, 4)
        ok, _ = run_plan(parse_actions(DOMAIN_TEXT), parse_problem(PROBLEM), result.plan)
        self.assertTrue(ok)


if __name__ == "__main__":
    unittest.main()
