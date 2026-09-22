import contextlib
import io
import unittest

from .helpers import load
from .scripts import script

repair = script("run_repair")
GOOD = ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b)\n  (:init\n    (clear a))\n"
        "  (:goal (and\n    (on a b)))\n)")
BAD = GOOD.replace("(clear a)", "(clear a b)")  # arity mistake the checker reports


class RepairRoundTests(unittest.TestCase):
    def setUp(self):
        domain, _ = load("blocksworld")
        self.domains = {"blocksworld": domain}
        self.texts = {"blocksworld": ""}
        self.conversations = {1: [{"role": "user", "content": "task"}], 2: [{"role": "user", "content": "task"}]}

    def state(self):
        return [{"task_id": 1, "domain": "blocksworld", "text": BAD + "\n(on", "tokens": 100,
                 "finish_reason": "length", "trace": [], "critiqued": False},
                {"task_id": 2, "domain": "blocksworld", "text": GOOD, "tokens": 50,
                 "finish_reason": "stop", "trace": [], "critiqued": False}]

    def run_rounds(self, state, answers, **options):
        asked = []

        def ask(requests):
            asked.append(requests)
            return [answers(request) for request in requests]

        with contextlib.redirect_stdout(io.StringIO()):
            repair.repair_rounds(state, self.conversations, self.domains, self.texts, ask, 2, **options)
        return asked

    def test_only_complaints_are_repaired_and_the_finish_reason_follows_the_new_text(self):
        state = self.state()
        asked = self.run_rounds(state, lambda request: (GOOD, 30, "stop"))
        self.assertEqual([len(r) for r in asked], [1])  # one task in round 1, nothing left for round 2
        self.assertIn("'clear' takes 1 argument", asked[0][0][0][-1]["content"])
        self.assertEqual(asked[0][0][0][-2], {"role": "assistant", "content": BAD + "\n(on"})
        self.assertEqual((state[0]["text"], state[0]["finish_reason"], state[0]["tokens"]), (GOOD, "stop", 130))
        self.assertEqual(state[1]["trace"], [])

    def test_a_failed_request_keeps_the_old_answer(self):
        state = self.state()
        self.run_rounds(state, lambda request: ("", 0, "error"))
        self.assertEqual((state[0]["text"], state[0]["finish_reason"]), (BAD + "\n(on", "length"))
        self.assertTrue(state[0]["trace"][-1]["request_failed"])

    def test_critique_asks_each_clean_answer_once(self):
        state = self.state()
        asked = self.run_rounds(state, lambda request: (GOOD, 10, "stop"), critique=True)
        self.assertEqual([len(r) for r in asked], [2, 1])  # round 1: fix task 1, critique task 2
        self.assertEqual([step["kind"] for step in state[1]["trace"]], ["critique"])
        self.assertEqual([step["kind"] for step in state[0]["trace"]], ["checker", "critique"])

    def test_the_grammar_goes_with_the_request_when_constrained(self):
        state = self.state()
        asked = self.run_rounds(state, lambda request: (GOOD, 1, "stop"), grammars={"blocksworld": "G"})
        self.assertEqual(asked[0][0][1], "G")


class SemanticRepairTests(unittest.TestCase):
    """--verifier semantic: an impossible world is fed back; a possible one is left alone."""

    def test_an_impossible_world_is_fed_back_and_nothing_else_is(self):
        from docode.pddl import parse_domain
        from .test_verify import BLOCKS
        domain = parse_domain(BLOCKS)
        possible = ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b)\n  (:init\n    (on-table a)\n"
                    "    (on-table b)\n    (clear a)\n    (clear b)\n    (arm-empty))\n  (:goal (and\n    (on a b)))\n)")
        twice = possible.replace("(on-table a)", "(on-table a)\n    (on a b)")
        state = [{"task_id": 1, "domain": "blocksworld", "text": twice, "tokens": 0, "finish_reason": "stop",
                  "trace": [], "critiqued": False},
                 {"task_id": 2, "domain": "blocksworld", "text": possible, "tokens": 0, "finish_reason": "stop",
                  "trace": [], "critiqued": False}]
        asked = []

        def ask(requests):
            asked.extend(requests)
            return [(possible, 5, "stop") for _ in requests]

        with contextlib.redirect_stdout(io.StringIO()):
            repair.repair_rounds(state, {1: [], 2: []}, {"blocksworld": domain}, {"blocksworld": BLOCKS},
                                 ask, 2, semantic=True)
        self.assertEqual(len(asked), 1)
        self.assertIn("in :init: a is in two places at once", asked[0][0][-1]["content"])
        self.assertNotIn("[+]", asked[0][0][-1]["content"])
        self.assertEqual(state[0]["trace"][0]["kind"], "invariants")
        self.assertEqual(state[1]["trace"], [])
