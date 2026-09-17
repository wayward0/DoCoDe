import json
import unittest

from docode.compare import same_problem
from docode.conformance import check_problem
from docode.extract import extract_pddl
from docode.grammar import domain_problem_grammar
from docode.pddl import parse_problem
from docode.prompt import build_messages

from .helpers import DOMAINS, load, mutated

SMOKE = DOMAINS.parent / "smoke" / "blocksworld_tasks.json"


class ExtractTests(unittest.TestCase):
    def test_strips_fences_and_chatter(self):
        reply = "Sure! Here it is:\n```pddl\n(define (problem p) (:goal (on a b)))\n```\nHope this helps (really)."
        self.assertEqual(extract_pddl(reply), "(define (problem p) (:goal (on a b)))")

    def test_parenthesis_inside_a_comment_is_ignored(self):
        reply = "(define (problem p) ; a stray ) in a comment\n (:goal (on a b)))"
        self.assertEqual(extract_pddl(reply), reply)

    def test_unbalanced_reply_is_kept_for_the_checker(self):
        self.assertEqual(extract_pddl("x (define (problem p)"), "(define (problem p)")

    def test_no_pddl_at_all(self):
        self.assertIsNone(extract_pddl("I cannot help with that."))


class CompareTests(unittest.TestCase):
    def test_order_and_goal_nesting_do_not_matter(self):
        _, gold = load("blocksworld")
        shuffled = mutated(gold, objects=gold.objects[::-1], init=gold.init[::-1],
                           goal=("and", ("and", ("atom", ("on", "b", "c"))), ("atom", ("on", "a", "b"))))
        self.assertTrue(same_problem(shuffled, gold))

    def test_single_atom_goal_equals_one_element_conjunction(self):
        _, gold = load("blocksworld")
        one = mutated(gold, goal=("atom", ("on", "a", "b")))
        wrapped = mutated(gold, goal=("and", ("atom", ("on", "a", "b"))))
        self.assertTrue(same_problem(one, wrapped))

    def test_a_reversed_goal_or_a_missing_fact_is_a_mismatch(self):
        _, gold = load("blocksworld")
        reversed_goal = mutated(gold, goal=("and", ("atom", ("on", "b", "a")), ("atom", ("on", "b", "c"))))
        self.assertFalse(same_problem(reversed_goal, gold))
        self.assertFalse(same_problem(mutated(gold, init=gold.init[1:]), gold))


class PromptTests(unittest.TestCase):
    def test_example_answer_is_in_the_layout_the_grammar_accepts(self):
        domain, example = load("blocksworld")
        messages = build_messages("(define (domain blocksworld))", domain, "example task", example, "new task")
        self.assertEqual([m["role"] for m in messages], ["system", "user", "assistant", "user"])
        self.assertTrue(domain_problem_grammar(domain).accepts(messages[2]["content"]))
        self.assertEqual(messages[3]["content"], "new task")


class SmokeDataTests(unittest.TestCase):
    def test_gold_answers_conform_to_the_domain(self):
        domain, _ = load("blocksworld")
        tasks = json.loads(SMOKE.read_text())["tasks"]
        self.assertGreaterEqual(len(tasks), 3)
        for task in tasks:
            with self.subTest(task=task["id"]):
                gold = parse_problem(task["gold"])
                self.assertEqual(gold.name, task["id"])
                self.assertEqual(check_problem(domain, gold), [])


if __name__ == "__main__":
    unittest.main()
