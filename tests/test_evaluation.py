import unittest

from .helpers import load
from .scripts import script

evaluate = script("evaluate_run")
COMPLETE = ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b)\n  (:init\n    (clear a))\n"
            "  (:goal (and\n    (on a b)))\n)")


class ClassifyTests(unittest.TestCase):
    """What is wrong with an output, and could a constraint level have prevented it?"""

    def setUp(self):
        self.domain, _ = load("blocksworld")

    def kinds(self, text, finish_reason="stop"):
        return evaluate.classify(text, finish_reason, self.domain)[1]

    def test_a_cut_off_file_is_truncated_not_a_syntax_error(self):
        self.assertEqual(self.kinds(COMPLETE[:60], "length"), [evaluate.TRUNCATED])
        self.assertEqual(self.kinds(COMPLETE[:60], "header_failed"), [evaluate.TRUNCATED])
        self.assertEqual(self.kinds("I will now think about", "length"), [evaluate.TRUNCATED])

    def test_the_same_text_without_running_out_is_a_syntax_error(self):
        self.assertEqual(self.kinds(COMPLETE[:60]), ["syntax"])
        self.assertEqual(self.kinds("no problem file here"), ["no_pddl"])

    def test_a_finished_file_followed_by_rambling_is_judged_on_the_file(self):
        self.assertEqual(self.kinds(COMPLETE + "\n\nNow another example:\n(define (prob", "length"), [])
        broken = COMPLETE.replace("(clear a)", "(clear a b)")
        self.assertEqual(self.kinds(broken + "\n(define", "length"), ["arity_mismatch"])

    def test_truncation_is_not_addressable(self):
        self.assertFalse(evaluate.addressable({"kinds": [evaluate.TRUNCATED]}))
        self.assertFalse(evaluate.addressable({"kinds": []}))
        self.assertTrue(evaluate.addressable({"kinds": ["arity_mismatch"]}))
        self.assertTrue(evaluate.addressable({"kinds": ["no_pddl"]}))
        self.assertIsNone(evaluate.lowest_level(evaluate.TRUNCATED))
        self.assertEqual(evaluate.lowest_level("no_pddl"), 1)
        self.assertEqual(evaluate.lowest_level("arity_mismatch"), 2)
        self.assertEqual(evaluate.lowest_level("undeclared_object"), 3)


class McNemarTests(unittest.TestCase):
    def test_exact_values(self):
        self.assertEqual(evaluate.mcnemar(0, 0), 1.0)
        self.assertEqual(evaluate.mcnemar(2, 0), 0.5)
        self.assertEqual(evaluate.mcnemar(1, 1), 1.0)
        self.assertAlmostEqual(evaluate.mcnemar(1, 27), 2 * 29 / 2 ** 28)
        self.assertAlmostEqual(evaluate.mcnemar(9, 0), 2 / 2 ** 9)

    def test_symmetric(self):
        self.assertEqual(evaluate.mcnemar(25, 1), evaluate.mcnemar(1, 25))
