import re
import unittest

from docode.conformance import check_problem, lowest_sufficient_level
from docode.grammar import (
    body_grammar,
    domain_problem_grammar,
    generic_problem_grammar,
    header_grammar,
    objects_from_header,
)
from docode.grammar.cfg import Chars, Grammar, Ref, alt, opt, seq, star
from docode.serialize import body_text, header_text, problem_text

from .helpers import l3_accepts, load, mutated


def lowest_rejecting_level(domain, problem):
    """0 if every level accepts the problem, else the first level that rejects it."""
    text = problem_text(problem, domain)
    if not generic_problem_grammar().accepts(text):
        return 1
    if not domain_problem_grammar(domain).accepts(text):
        return 2
    if not l3_accepts(domain, problem):
        return 3
    return 0


class CfgTests(unittest.TestCase):
    def small(self):
        g = Grammar()
        g.add("root", seq("(", Ref("item"), star(seq(" ", Ref("item"))), opt("!"), ")"))
        g.add("item", alt("a", seq("b", Chars("0-9"))))
        return g

    def test_gbnf_output(self):
        self.assertEqual(
            self.small().to_gbnf(),
            'root ::= "(" item (" " item)* "!"? ")"\n'
            'item ::= "a" | "b" [0-9]\n',
        )

    def test_gbnf_escapes_newlines_and_quotes(self):
        g = Grammar()
        g.add("root", seq('say "hi"', "\n  "))
        self.assertEqual(g.to_gbnf(), 'root ::= "say \\"hi\\"" "\\n  "\n')

    def test_recogniser(self):
        g = self.small()
        for text in ["(a)", "(a b7 a)", "(b0!)"]:
            self.assertTrue(g.accepts(text), text)
        for text in ["", "()", "(a", "(a  a)", "(b)", "(a)!", "(c)"]:
            self.assertFalse(g.accepts(text), text)

    def test_longest_valid_prefix_points_at_the_first_forbidden_character(self):
        self.assertEqual(self.small().longest_valid_prefix("(a bx)"), 4)

    def test_undefined_rule_and_bad_rule_name(self):
        g = Grammar()
        g.add("root", Ref("missing"))
        with self.assertRaises(ValueError):
            g.to_gbnf()
        with self.assertRaises(ValueError):
            Grammar().add("has_underscore", "x")


class CoverageTests(unittest.TestCase):
    """The grammars must never forbid a correct answer."""

    def test_every_level_accepts_the_gold_problems(self):
        for name in ("blocksworld", "logistics-lite"):
            with self.subTest(domain=name):
                self.assertEqual(lowest_rejecting_level(*load(name)), 0)

    def test_canonical_text_round_trips(self):
        from docode.pddl import parse_problem
        for name in ("blocksworld", "logistics-lite"):
            domain, problem = load(name)
            again = parse_problem(problem_text(problem, domain))
            self.assertEqual((again.objects, again.init, again.goal),
                             (problem.objects, problem.init, problem.goal))

    def test_inline_and_one_per_line_layouts_are_both_accepted(self):
        domain, _ = load("blocksworld")
        text = ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b)\n"
                "  (:init (ontable a) (ontable b)\n    (clear a) (clear b) (handempty))\n"
                "  (:goal (and (on a b)))\n)")
        self.assertTrue(domain_problem_grammar(domain).accepts(text))

    def test_nested_goals_and_negation(self):
        domain, problem = load("blocksworld")
        goal = ("and", ("or", ("atom", ("on", "a", "b")), ("atom", ("on", "b", "a"))),
                ("not", ("atom", ("holding", "c"))))
        self.assertEqual(lowest_rejecting_level(domain, mutated(problem, goal=goal)), 0)

    def test_object_names_that_are_prefixes_of_each_other(self):
        domain, problem = load("blocksworld")
        objects = [("b1", ("object",)), ("b10", ("object",))]
        tricky = mutated(problem, objects=objects, init=[("clear", "b10"), ("on", "b10", "b1")],
                         goal=("atom", ("on", "b1", "b10")))
        self.assertEqual(lowest_rejecting_level(domain, tricky), 0)


class LevelSeparationTests(unittest.TestCase):
    """Each level rejects exactly the mistakes it claims to rule out.

    The grammars and the conformance checker are independent implementations,
    so they are checked against each other.
    """

    def cases(self):
        blocks, bw = load("blocksworld")
        logistics, lg = load("logistics-lite")
        return {
            "unknown predicate": (blocks, mutated(bw, init=bw.init + [("on-top", "a", "b")]), 2),
            "arity": (blocks, mutated(bw, goal=("atom", ("on", "a"))), 2),
            "zero-arity predicate given an argument": (blocks, mutated(bw, init=[("handempty", "a")]), 2),
            "domain name": (blocks, mutated(bw, domain_name="blocks"), 2),
            "unknown type": (logistics, mutated(lg, objects=lg.objects + [("d1", ("drone",))]), 2),
            "undeclared object": (blocks, mutated(bw, goal=("atom", ("on", "a", "z"))), 3),
            "type mismatch": (logistics, mutated(lg, init=lg.init + [("at", "c1", "depot")]), 3),
            "supertype where a subtype is required": (
                logistics, mutated(lg, init=lg.init + [("in", "p1", "p1")]), 3),
        }

    def test_grammar_levels_match_the_checker(self):
        for label, (domain, problem, expected) in self.cases().items():
            with self.subTest(case=label):
                self.assertEqual(lowest_rejecting_level(domain, problem), expected)
                self.assertEqual(lowest_sufficient_level(check_problem(domain, problem)), expected)

    def test_broken_syntax_is_rejected_by_every_level(self):
        domain, problem = load("blocksworld")
        text = problem_text(problem, domain)
        for broken in (text[:-1], text + ")", text.replace("(:goal", "(:gaol")):
            with self.subTest(broken=broken[-20:]):
                self.assertFalse(generic_problem_grammar().accepts(broken))
                self.assertFalse(domain_problem_grammar(domain).accepts(broken))


class TwoStageTests(unittest.TestCase):
    def test_both_split_points_cover_the_same_text(self):
        for name in ("blocksworld", "logistics-lite"):
            domain, problem = load(name)
            whole = problem_text(problem, domain)
            for aligned in (True, False):
                with self.subTest(domain=name, aligned=aligned):
                    header = header_text(problem, domain, aligned=aligned)
                    body = body_text(problem, aligned=aligned)
                    self.assertEqual(header + body, whole)
                    self.assertEqual(header.endswith("(:init"), aligned)
                    self.assertTrue(header_grammar(domain, aligned=aligned).accepts(header))
                    self.assertEqual(objects_from_header(header), problem.objects)
                    self.assertTrue(body_grammar(domain, problem.objects, aligned=aligned).accepts(body))

    def test_a_body_does_not_fit_the_other_split(self):
        domain, problem = load("blocksworld")
        self.assertFalse(body_grammar(domain, problem.objects, aligned=True)
                         .accepts(body_text(problem, aligned=False)))

    def test_objects_are_read_back_from_the_header(self):
        domain, problem = load("logistics-lite")
        header = header_text(problem, domain)
        self.assertTrue(header_grammar(domain).accepts(header))
        self.assertEqual(objects_from_header(header), problem.objects)

    def test_body_grammar_lists_only_fitting_objects(self):
        domain, problem = load("logistics-lite")
        gbnf = body_grammar(domain, problem.objects).to_gbnf()
        vehicles = next(line for line in gbnf.splitlines()
                        if line.startswith("t") and '"t1"' in line and '"p1"' not in line)
        self.assertIn('"plane1"', vehicles)
        self.assertNotIn('"depot"', vehicles)

    def test_predicates_nobody_can_fill_are_dropped(self):
        domain, problem = load("logistics-lite")
        only_places = [(n, t) for n, t in problem.objects if t[0] in ("city", "location", "airport")]
        grammar = body_grammar(domain, only_places)
        self.assertTrue(grammar.accepts(body_text(mutated(
            problem, init=[("in-city", "depot", "c1")], goal=("atom", ("in-city", "apt1", "c1"))))))
        self.assertNotIn("(at", grammar.to_gbnf())

    def test_no_instantiable_predicate_is_an_error(self):
        domain, _ = load("logistics-lite")
        with self.assertRaises(ValueError):
            body_grammar(domain, [("c1", ("city",))])


class GbnfShapeTests(unittest.TestCase):
    def test_every_line_is_a_rule_or_a_comment(self):
        domain, problem = load("logistics-lite")
        grammars = [generic_problem_grammar(), domain_problem_grammar(domain),
                    header_grammar(domain), body_grammar(domain, problem.objects)]
        rule = re.compile(r"[a-z][a-z0-9-]* ::= \S.*\Z")
        for grammar in grammars:
            lines = grammar.to_gbnf().splitlines()
            self.assertTrue(lines[0].startswith("root ::= "))
            for line in lines:
                self.assertTrue(line.startswith("# ") or rule.match(line), line)


if __name__ == "__main__":
    unittest.main()
