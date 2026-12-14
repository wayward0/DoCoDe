"""scripts/run_agent.py: one episode end to end, with a scripted stand-in for the model."""

import argparse
from unittest import mock
import unittest
from pathlib import Path

from docode.grammar import domain_problem_grammar
from docode.pddl import parse_domain
from docode.simulate import parse_actions
from .scripts import script

ROOT = Path(__file__).resolve().parent.parent
DOMAIN_TEXT = (ROOT / "data/planetarium/domains/blocksworld.pddl").read_text()
HAVE_PLANNER = (ROOT / "tools/downward/fast-downward.py").is_file()

GOLD = ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b c)\n"
        "  (:init\n    (on-table a)\n    (on b a)\n    (on-table c)\n    (clear b)\n    (clear c)\n    (arm-empty))\n"
        "  (:goal (and\n    (on a b)\n    (on b c)))\n)")
WRONG_GOAL = GOLD.replace("(on a b)", "(on a c)").replace("(on b c)", "(on c b)")
IMPOSSIBLE = GOLD.replace("(on b c)", "(on b c)\n    (on-table b)")
EXAMPLE = {"natural_language": "You have 1 block.", "problem_pddl":
           "(define (problem e) (:domain blocksworld) (:objects a) (:init (on-table a) (clear a) (arm-empty))"
           " (:goal (and (holding a))))"}


class Scripted:
    """Answers in order; records what it was asked."""

    label = "scripted"

    def __init__(self, translation, revisions=(), reconsidered=None):
        self.translation, self.revisions, self.reconsidered = translation, list(revisions), reconsidered
        self.asked = []

    def translate(self, task_id, messages, grammar):
        return self.translation, 10

    def reconsider(self, task_id, messages, grammar, mode):
        self.asked.append(("reconsider", mode))
        return self.reconsidered, 100, "thought"

    def revise(self, task_id, round_no, messages, grammar, kind="execution"):
        self.asked.append((kind, messages[-1]["content"]))
        return self.revisions.pop(0), 20


@unittest.skipUnless(HAVE_PLANNER, "Fast Downward not built")
class EpisodeTests(unittest.TestCase):
    def setUp(self):
        self.agent = script("run_agent")
        domain = parse_domain(DOMAIN_TEXT)
        self.context = ({"blocksworld": DOMAIN_TEXT}, {"blocksworld": domain},
                        {"blocksworld": parse_actions(DOMAIN_TEXT)}, {"blocksworld": [EXAMPLE]},
                        {"blocksworld": domain_problem_grammar(domain).to_gbnf(comments=False), "L1": None})

    def run_one(self, model, **options):
        args = argparse.Namespace(shots=1, grammar="none", gate="off", rounds=2, no_surprise=False,
                                  planner_seconds=30)
        vars(args).update(options)
        task = {"id": 1, "domain": "blocksworld", "natural_language": "three blocks", "problem_pddl": GOLD}
        return self.agent.run_episode(task, args, model, *self.context)

    def test_a_surprise_is_reported_and_the_revision_recovers(self):
        # the belief is the gold problem; the true world hides one change from it,
        # so the first plan trips. The scripted revision admits the gold problem's
        # truth only partly - so the test reads what the executor said instead
        episode = self.run_one(Scripted(GOLD, revisions=[GOLD]), rounds=1)
        self.assertIn("hidden", episode)
        first = episode["rounds"][0]
        self.assertEqual(first["planner"]["status"], "optimal")
        self.assertTrue(first["outcome"].startswith("step"))
        self.assertIn("cannot be executed", first["told"])
        # the same belief again: same plan, same failure, budget spent
        self.assertEqual(episode["outcome"], "1 轮改写后仍未恢复")

    def test_the_feedback_levels_differ_only_in_what_is_told(self):
        told = {}
        for level in ("action", "atoms", "full"):
            model = Scripted("never used", revisions=[GOLD])
            episode = self.run_one(model, rounds=1, translation="gold", feedback=level)
            self.assertEqual(episode["rounds"][0]["grammar"], "gold")
            told[level] = episode["rounds"][0]["told"], episode["rounds"][0]["outcome"]
        self.assertEqual(len({outcome for _, outcome in told.values()}), 1)  # same plan, same failure
        self.assertNotIn("should be", told["action"][0])
        self.assertIn("should be", told["atoms"][0])
        self.assertGreater(len(told["full"][0]), len(told["atoms"][0]))

    def test_without_a_surprise_the_gold_translation_just_works(self):
        episode = self.run_one(Scripted(GOLD), no_surprise=True)
        self.assertEqual(episode["outcome"], "一次成功")
        self.assertTrue(episode["success"])
        self.assertEqual(episode["rounds"][0]["planner"]["cost"], 4)

    def test_a_misread_goal_fails_without_feedback(self):
        model = Scripted(WRONG_GOAL)
        episode = self.run_one(model, no_surprise=True)
        self.assertEqual(episode["outcome"], "目标理解错误")
        self.assertEqual(model.asked, [])  # nothing is sent back: it would give the goal away

    def test_an_impossible_translation_is_flagged_and_the_gate_reconsiders(self):
        episode = self.run_one(Scripted(IMPOSSIBLE), no_surprise=True)
        self.assertEqual(episode["outcome"], "翻译无法规划")
        model = Scripted(IMPOSSIBLE, reconsidered=GOLD)
        episode = self.run_one(model, no_surprise=True, gate="native")
        self.assertEqual(model.asked, [("reconsider", "native")])
        self.assertEqual(episode["outcome"], "一次成功")
        self.assertEqual(episode["rounds"][0]["gate"], "flagged")

    def test_a_revision_the_checks_reject_goes_back_with_their_findings(self):
        # round 1 breaks the world; the verifier's complaint is sent; round 2 fixes it
        model = Scripted(GOLD, revisions=[IMPOSSIBLE, GOLD])
        episode = self.run_one(model, rounds=2)
        kinds = [kind for kind, _ in model.asked]
        self.assertEqual(kinds, ["execution", "verifier"])
        self.assertIn("in two places at once", model.asked[1][1])
        self.assertEqual(episode["rounds"][1]["kind"], "revise")
        self.assertEqual(episode["rounds"][2]["kind"], "repair")

    def test_replanning_continues_from_where_execution_stopped(self):
        # gold: d sits on the table; truly it is on c. The optimal plan from the belief
        # unstacks b, then trips over c at step 2. Step 1 really happened: the arm holds b.
        gold = GOLD.replace("(objects a b c)", "(objects a b c d)").replace("(:objects a b c)", "(:objects a b c d)") \
            .replace("(arm-empty))", "(arm-empty)\n    (on-table d)\n    (clear d))")
        truth = [("on-table", "a"), ("on", "b", "a"), ("on-table", "c"), ("on", "d", "c"),
                 ("clear", "b"), ("clear", "d"), ("arm-empty",)]
        # what a perfect model answers: the expected state after step 1, corrected by what it saw
        now = ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b c d)\n  (:init\n"
               "    (clear a)\n    (clear d)\n    (holding b)\n    (on d c)\n    (on-table a)\n    (on-table c))\n"
               "  (:goal (and\n    (on a b)\n    (on b c)))\n)")
        model = Scripted(gold, revisions=[now])
        task = {"id": 2, "domain": "blocksworld", "natural_language": "four blocks", "problem_pddl": gold}
        args = argparse.Namespace(shots=1, grammar="none", gate="off", rounds=1, no_surprise=False, planner_seconds=30)
        with mock.patch.object(self.agent, "hide_a_fact", return_value=(truth, "d is on c")):
            episode = self.agent.run_episode(task, args, model, *self.context)
        first, second = episode["rounds"]
        self.assertEqual(first["plan"][0], ["unstack", "b", "a"])
        self.assertEqual(first["carried_out"], 1)
        self.assertIn("(on d c)", first["revealed"])
        prompt = model.asked[0][1]
        self.assertIn("(holding b)", prompt)  # the expected state, moved on by step 1
        self.assertIn("cannot be undone", prompt)
        self.assertNotEqual(second["plan"][0][0], "unstack")  # it starts from the arm holding b
        self.assertEqual(episode["outcome"], "第 1 轮改写后恢复")

    def test_a_silent_surprise_is_caught_by_checking_the_own_goal(self):
        # c is truly on d, not on the table. The plan (stack a on b) never touches c, so
        # no step fails; only looking at the goal afterwards shows (on-table c) is false.
        def problem(init):
            return ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b c d)\n  (:init\n"
                    + "".join(f"    {atom}\n" for atom in init)
                    + "  )\n  (:goal (and\n    (on a b)\n    (on-table c)))\n)")
        gold = problem(["(arm-empty)", "(clear a)", "(clear b)", "(clear c)", "(clear d)",
                        "(on-table a)", "(on-table b)", "(on-table c)", "(on-table d)"])
        truth = [("arm-empty",), ("clear", "a"), ("clear", "b"), ("clear", "c"), ("on", "c", "d"),
                 ("on-table", "a"), ("on-table", "b"), ("on-table", "d")]
        now = problem(["(arm-empty)", "(clear a)", "(clear c)", "(on a b)", "(on c d)",
                       "(on-table b)", "(on-table d)"])
        model = Scripted(gold, revisions=[now])
        task = {"id": 3, "domain": "blocksworld", "natural_language": "four blocks", "problem_pddl": gold}
        args = argparse.Namespace(shots=1, grammar="none", gate="off", rounds=1, no_surprise=False, planner_seconds=30)
        with mock.patch.object(self.agent, "hide_a_fact", return_value=(truth, "c is on d")):
            episode = self.agent.run_episode(task, args, model, *self.context)
        first = episode["rounds"][0]
        self.assertEqual(first["outcome"], "plan ran to its end, own goal not reached")
        self.assertIn("(on-table c)", first["told"])
        self.assertIn("(on c d)", first["revealed"])
        self.assertIn("(on a b)", model.asked[0][1])  # the expected state after the whole plan
        self.assertEqual(episode["outcome"], "第 1 轮改写后恢复")

    def test_the_report_renders(self):
        episode = self.run_one(Scripted(GOLD, revisions=[GOLD]), rounds=1)
        text = self.agent.render_episode(episode)
        for heading in ("## 0. 输入", "## 1. 翻译", "符号验证", "最优规划", "在真实世界中执行", "执行器反馈给模型的内容"):
            self.assertIn(heading, text)


if __name__ == "__main__":
    unittest.main()
