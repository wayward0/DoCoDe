import unittest

from docode.choice_point import mask_report
from docode.grammar import header_grammar
from docode.serialize import header_text

from .helpers import load, run_gpu_script

# What finding A predicts a small model's distribution looks like after "(:objects a b".
FUSED_CLOSE = [(")\n", 0.90), (" c", 0.06), (")", 0.03), ("", 0.01)]


class MaskReportTests(unittest.TestCase):
    def setUp(self):
        self.domain, problem = load("blocksworld")
        self.prefix = header_text(problem, self.domain, aligned=False)[:-1]  # "... (:objects a b c"

    def test_prefix_validity_is_the_masking_rule(self):
        naive = header_grammar(self.domain, aligned=False)
        self.assertTrue(naive.is_valid_prefix(self.prefix))
        self.assertTrue(naive.is_valid_prefix(self.prefix + ")"))
        self.assertTrue(naive.is_valid_prefix(self.prefix + " d"))
        self.assertFalse(naive.is_valid_prefix(self.prefix + ")\n"))
        self.assertTrue(header_grammar(self.domain, aligned=True).is_valid_prefix(self.prefix + ")\n"))

    def test_naive_split_masks_the_preferred_token_and_falls_through_to_another_object(self):
        report = mask_report(header_grammar(self.domain, aligned=False), self.prefix, FUSED_CLOSE)
        self.assertTrue(report.preferred_token_is_masked)
        self.assertAlmostEqual(report.masked_mass, 0.91)
        self.assertEqual(report.choice[0], " c")
        self.assertAlmostEqual(report.choice[1], 0.06 / 0.09)

    def test_aligned_split_leaves_the_preferred_token_legal(self):
        report = mask_report(header_grammar(self.domain, aligned=True), self.prefix, FUSED_CLOSE)
        self.assertFalse(report.preferred_token_is_masked)
        self.assertEqual(report.choice[0], ")\n")
        self.assertAlmostEqual(report.masked_mass, 0.01)  # only the empty token


class ProbeScriptTests(unittest.TestCase):
    def test_dry_run(self):
        class Fake:
            def __init__(self, model_path, **_):
                pass

            def chat_prompt(self, messages):
                return "PROMPT "

            def next_token_distribution(self, prompts, top=20):
                return [FUSED_CLOSE for _ in prompts]

        code, output = run_gpu_script("probe_choice_point.py", Fake)
        self.assertEqual(code, 0)
        summary = output[output.index("SUMMARY"):]
        self.assertIn("naive    mean masked probability 0.910   preferred token masked 4/4   "
                      "greedy adds an object 4/4", summary)
        self.assertIn("aligned  mean masked probability 0.010   preferred token masked 0/4   "
                      "greedy adds an object 0/4", summary)


if __name__ == "__main__":
    unittest.main()
