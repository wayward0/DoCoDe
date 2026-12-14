"""docode.align: renaming a gold problem to a translation's names, only up to isomorphism."""

import unittest

from docode.align import align, renamed
from docode.pddl import iter_atoms, parse_problem


def blocks(init: str, goal: str, objects: str = "b1 b2 b3"):
    return parse_problem(f"(define (problem p) (:domain blocksworld) (:objects {objects}) "
                         f"(:init {init}) (:goal (and {goal})))")


class AlignTests(unittest.TestCase):
    def test_same_world_other_names(self):
        gold = blocks("(on b1 b2) (on-table b2) (on-table b3) (clear b1) (clear b3) (arm-empty)", "(on b2 b1)")
        theirs = blocks("(on b3 b1) (on-table b1) (on-table b2) (clear b3) (clear b2) (arm-empty)", "(on b1 b3)")
        mapping = align(gold, theirs)
        self.assertEqual(mapping, {"b1": "b3", "b2": "b1", "b3": "b2"})
        self.assertEqual(set(renamed(gold, mapping).init), set(theirs.init))
        self.assertEqual(set(iter_atoms(renamed(gold, mapping).goal)), set(iter_atoms(theirs.goal)))

    def test_different_worlds_do_not_align(self):
        gold = blocks("(on b1 b2) (on-table b2) (on-table b3) (clear b1) (clear b3) (arm-empty)", "(on b2 b1)")
        flat = blocks("(on-table b1) (on-table b2) (on-table b3) (clear b1) (clear b2) (clear b3) (arm-empty)",
                      "(on b2 b1)")
        self.assertIsNone(align(gold, flat))
        self.assertIsNone(align(gold, blocks("(on-table b1)", "(on b2 b1)", "b1 b2")))  # object count

    def test_symmetry_is_broken_by_the_goal(self):
        # three blocks on the table: every permutation is an isomorphism of :init;
        # only the goal says which renaming the translation meant
        table = "(on-table b1) (on-table b2) (on-table b3) (clear b1) (clear b2) (clear b3) (arm-empty)"
        gold, theirs = blocks(table, "(on b1 b2) (on b2 b3)"), blocks(table, "(on b3 b1) (on b1 b2)")
        mapping = align(gold, theirs)
        self.assertEqual(set(iter_atoms(renamed(gold, mapping).goal)), set(iter_atoms(theirs.goal)))

    def test_a_tie_goes_to_the_first_mapping_whatever_the_hash_seed(self):
        table = "(on-table b1) (on-table b2) (on-table b3) (clear b1) (clear b2) (clear b3) (arm-empty)"
        gold = blocks(table, "(clear b1)")
        self.assertEqual(align(gold, blocks(table, "(clear b1)")), {"b1": "b1", "b2": "b2", "b3": "b3"})

    def test_undeclared_objects_do_not_crash(self):
        gold = blocks("(on-table b1) (clear b1) (arm-empty)", "(on-table b1)", "b1")
        theirs = blocks("(on-table x9) (clear x9) (arm-empty)", "(on-table x9)", "b1")
        self.assertIsNone(align(gold, theirs))


if __name__ == "__main__":
    unittest.main()
