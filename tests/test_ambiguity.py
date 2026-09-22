"""Every grammar must read an answer in exactly one way.

The recogniser behind Grammar.accepts merges readings, so it cannot see this.
A decoding engine may track every reading at once: the old L1 object list read
k objects in 2^(k-1) ways, and Qwen2.5-1.5B, which likes to list objects at
length, stalled on it.
"""

import unittest

from docode.grammar import (body_grammar, domain_problem_grammar, generic_problem_grammar,
                            header_grammar, objects_from_header)
from docode.pddl import Problem
from docode.serialize import body_text, header_text, problem_text

from .helpers import load, mutated
from .parse_count import parse_count


class AmbiguityTests(unittest.TestCase):
    def assertOneReading(self, grammar, text):
        self.assertEqual(parse_count(grammar, text), 1, text)

    def test_every_level_reads_the_gold_problems_one_way(self):
        for name in ("blocksworld", "logistics-lite"):
            with self.subTest(domain=name):
                domain, problem = load(name)
                text = problem_text(problem, domain)
                self.assertOneReading(generic_problem_grammar(), text)
                self.assertOneReading(domain_problem_grammar(domain), text)
                header = header_text(problem, domain)
                self.assertOneReading(header_grammar(domain), header)
                self.assertOneReading(body_grammar(domain, objects_from_header(header)), body_text(problem))

    def test_long_object_lists_stay_unambiguous(self):
        domain, problem = load("blocksworld")
        many: Problem = mutated(problem, objects=[(f"b{i}", ("object",)) for i in range(1, 16)])
        text = problem_text(many, domain)
        self.assertOneReading(generic_problem_grammar(), text)
        self.assertOneReading(domain_problem_grammar(domain), text)
