"""docode/postprocess.py: what can be mended without the model, and what cannot."""

import unittest

from docode.pddl import parse_domain, parse_problem
from docode.postprocess import postprocess
from .helpers import DOMAINS

FLOOR = parse_domain("""(define (domain floor-tile) (:requirements :typing) (:types robot tile color - object)
 (:predicates (robot-at ?r - robot ?x - tile) (up ?x - tile ?y - tile) (down ?x - tile ?y - tile)
  (painted ?x - tile ?c - color) (clear ?x - tile)))""")
TEXT = ("(define (problem p) (:domain floor-tile) (:objects t1 t2 - tile c - color)"
        " (:init (above t1 t2) (claer t1)) (:goal (and (painted t1 c))))")


class PostprocessTests(unittest.TestCase):
    def atoms(self, step, text=TEXT):
        return parse_problem(postprocess(text, FLOOR, step)).init

    def test_missing_parentheses_are_closed_and_nothing_else_changes(self):
        self.assertEqual(postprocess(TEXT[:-1], FLOOR, "PPp"), TEXT)
        self.assertEqual(postprocess("Sure! " + TEXT, FLOOR, "PPp"), TEXT)

    def test_a_misspelled_predicate_is_mended_but_a_synonym_is_guessed(self):
        init = self.atoms("PPn")
        self.assertEqual(init[1], ("clear", "t1"))
        # spelling says nothing about meaning: only predicates over two tiles qualify,
        # and "down" shares a letter with "above" where "up" shares none
        self.assertEqual(init[0], ("down", "t1", "t2"))

    def test_the_alias_table_knows_the_synonym(self):
        self.assertEqual(self.atoms("PPa")[0], ("up", "t1", "t2"))

    def test_a_conforming_or_unreadable_answer_is_left_alone(self):
        good = (DOMAINS / "blocksworld/domain.pddl").read_text()
        domain = parse_domain(good)
        text = "(define (problem p)\n (:domain blocksworld) (:objects a) (:init (clear a)) (:goal (holding a)))"
        self.assertEqual(postprocess(text, domain, "PPa"), text)
        self.assertEqual(postprocess("no idea", domain, "PPa"), "no idea")


if __name__ == "__main__":
    unittest.main()
