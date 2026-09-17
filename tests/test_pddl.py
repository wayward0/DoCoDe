import unittest

from docode.pddl import UnsupportedPddl, iter_atoms, parse_problem
from docode.sexpr import PddlSyntaxError, parse

from .helpers import load


class SExprTests(unittest.TestCase):
    def test_nested_lists_comments_and_case(self):
        self.assertEqual(
            parse("(Define ; a comment (with parens)\n (ON a B))"),
            ["define", ["on", "a", "b"]],
        )

    def test_unbalanced_and_trailing_text_are_errors(self):
        for text in ["(a (b)", "(a))", "(a) b", "", "a"]:
            with self.subTest(text=text), self.assertRaises(PddlSyntaxError):
                parse(text)


class DomainTests(unittest.TestCase):
    def test_untyped_domain(self):
        domain, _ = load("blocksworld")
        self.assertEqual(domain.name, "blocksworld")
        self.assertFalse(domain.typed)
        self.assertEqual({p.name: p.arity for p in domain.predicates.values()},
                         {"on": 2, "ontable": 1, "clear": 1, "handempty": 0, "holding": 1})
        self.assertEqual(domain.actions, ("pick-up", "put-down", "stack", "unstack"))

    def test_type_hierarchy(self):
        domain, _ = load("logistics-lite")
        self.assertTrue(domain.typed)
        self.assertTrue(domain.is_subtype("truck", "vehicle"))
        self.assertTrue(domain.is_subtype("truck", "physobj"))
        self.assertTrue(domain.is_subtype("airport", "location"))
        self.assertTrue(domain.is_subtype("city", "object"))
        self.assertFalse(domain.is_subtype("vehicle", "truck"))
        self.assertFalse(domain.is_subtype("city", "location"))
        self.assertEqual(domain.all_types()[-1], "object")
        self.assertEqual(set(domain.all_types()),
                         {"truck", "airplane", "vehicle", "package", "physobj",
                          "airport", "location", "city", "object"})

    def test_predicate_parameter_types(self):
        domain, _ = load("logistics-lite")
        self.assertEqual(domain.predicates["at"].params,
                         (("?obj", ("physobj",)), ("?loc", ("location",))))


class ProblemTests(unittest.TestCase):
    def test_typed_problem(self):
        _, problem = load("logistics-lite")
        self.assertEqual(problem.domain_name, "logistics-lite")
        self.assertIn(("apt2", ("airport",)), problem.objects)
        self.assertIn(("at", "p1", "depot"), problem.init)
        self.assertEqual(list(iter_atoms(problem.goal)), [("at", "p1", "apt2")])

    def test_untyped_objects_default_to_object(self):
        _, problem = load("blocksworld")
        self.assertEqual(problem.objects, [("a", ("object",)), ("b", ("object",)), ("c", ("object",))])

    def test_missing_section_is_a_syntax_error(self):
        with self.assertRaises(PddlSyntaxError):
            parse_problem("(define (problem p) (:domain d) (:init))")

    def test_constructs_outside_the_fragment_are_flagged(self):
        for text in [
            "(define (problem p) (:domain d) (:init (= (cost) 0)) (:goal (and)))",
            "(define (problem p) (:domain d) (:init) (:goal (forall (?x) (clear ?x))))",
            "(define (problem p) (:domain d) (:init) (:goal (and)) (:metric minimize (cost)))",
        ]:
            with self.subTest(text=text), self.assertRaises(UnsupportedPddl):
                parse_problem(text)


if __name__ == "__main__":
    unittest.main()
