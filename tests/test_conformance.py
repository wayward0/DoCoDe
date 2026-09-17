import unittest

from docode.conformance import IssueKind, check_problem, check_problem_text, lowest_sufficient_level

from .helpers import load, mutated


class ConformanceTests(unittest.TestCase):
    def kinds(self, domain, problem):
        return [issue.kind for issue in check_problem(domain, problem)]

    def test_gold_problems_conform(self):
        for name in ("blocksworld", "logistics-lite"):
            with self.subTest(domain=name):
                self.assertEqual(check_problem(*load(name)), [])

    def test_unknown_predicate(self):
        domain, problem = load("blocksworld")
        bad = mutated(problem, init=problem.init + [("on-top", "a", "b")])
        self.assertEqual(self.kinds(domain, bad), [IssueKind.UNKNOWN_PREDICATE])

    def test_arity(self):
        domain, problem = load("blocksworld")
        bad = mutated(problem, goal=("atom", ("on", "a")))
        self.assertEqual(self.kinds(domain, bad), [IssueKind.ARITY])

    def test_undeclared_object(self):
        domain, problem = load("blocksworld")
        bad = mutated(problem, goal=("and", ("atom", ("on", "a", "z"))))
        self.assertEqual(self.kinds(domain, bad), [IssueKind.UNDECLARED_OBJECT])

    def test_type_mismatch_respects_the_hierarchy(self):
        domain, problem = load("logistics-lite")
        fine = mutated(problem, init=problem.init + [("at", "plane1", "apt2")])  # airport is a location
        self.assertEqual(self.kinds(domain, fine), [])
        bad = mutated(problem, init=problem.init + [("at", "c1", "depot")])  # a city is not a physobj
        self.assertEqual(self.kinds(domain, bad), [IssueKind.TYPE_MISMATCH])

    def test_unknown_type_is_reported_once(self):
        domain, problem = load("logistics-lite")
        bad = mutated(problem, objects=problem.objects + [("d1", ("drone",))],
                      init=problem.init + [("at", "d1", "depot")])
        self.assertEqual(self.kinds(domain, bad), [IssueKind.UNKNOWN_TYPE])

    def test_domain_name_and_duplicate_object(self):
        domain, problem = load("blocksworld")
        bad = mutated(problem, domain_name="blocks", objects=problem.objects + [("a", ("object",))])
        self.assertEqual(self.kinds(domain, bad), [IssueKind.DOMAIN_NAME, IssueKind.DUPLICATE_OBJECT])

    def test_text_that_does_not_parse(self):
        domain, _ = load("blocksworld")
        issues = check_problem_text(domain, "(define (problem p) (:domain blocksworld)")
        self.assertEqual([issue.kind for issue in issues], [IssueKind.SYNTAX])

    def test_lowest_sufficient_level(self):
        domain, problem = load("blocksworld")
        self.assertEqual(lowest_sufficient_level([]), 0)
        both = mutated(problem, init=[("on-top", "a", "b"), ("on", "a", "z")])
        self.assertEqual(lowest_sufficient_level(check_problem(domain, both)), 3)
        duplicate = mutated(problem, objects=problem.objects + [("a", ("object",))])
        self.assertIsNone(lowest_sufficient_level(check_problem(domain, duplicate)))


if __name__ == "__main__":
    unittest.main()
