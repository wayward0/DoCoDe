"""Dry-run scripts/gpu_smoke_test.py with a fake backend that answers perfectly.

The real script needs a GPU. This keeps everything around the model call
(prompting, two-stage L3, scoring, reporting) from breaking unnoticed.
"""

import json
import unittest

from docode.pddl import parse_domain, parse_problem
from docode.serialize import body_text, header_text, problem_text

from .helpers import DOMAINS, run_gpu_script

ROOT = DOMAINS.parent.parent


class FakeBackend:
    """Returns the gold answer in the fixed layout; honours the L3 stage split."""

    load_seconds = 0.0
    never_close_objects = False

    def __init__(self, model_path, **_):
        spec = json.loads((ROOT / "data/smoke/blocksworld_tasks.json").read_text())
        self.domain = parse_domain((DOMAINS / "blocksworld/domain.pddl").read_text())
        self.golds = {task["description"]: parse_problem(task["gold"]) for task in spec["tasks"]}

    def chat_prompt(self, messages):
        return "\n".join(message["content"] for message in messages)

    def generate(self, prompts, grammars, max_tokens=1024):
        from docode.backends.vllm_backend import Generation
        replies = []
        for prompt, grammar in zip(prompts, grammars):
            gold = next(g for description, g in self.golds.items() if description in prompt)
            root = (grammar or "").splitlines()[0] if grammar else ""
            if grammar is None or " goal " in root and root.startswith('root ::= "(define'):
                text = problem_text(gold, self.domain)
            elif root.startswith('root ::= "(define'):
                text = header_text(gold, self.domain, aligned=root.endswith('"(:init"'))
                if self.never_close_objects:
                    text = text[:text.index(")", text.index("(:objects"))] + " x" * 50
            else:
                text = body_text(gold, aligned=root.startswith("root ::= facts"))
            replies.append(Generation(text, len(text) // 4, "stop"))
        return replies, 0.5


def run_script(backend_class):
    return run_gpu_script("gpu_smoke_test.py", backend_class)


class SmokeScriptTests(unittest.TestCase):
    def test_perfect_answers_score_perfectly_at_every_level(self):
        code, output = run_script(FakeBackend)
        self.assertEqual(code, 0)
        summary = output[output.index("SUMMARY"):]
        for level in ("L0", "L1", "L2", "L3 ", "L3-naive-split"):
            line = next(l for l in summary.splitlines() if l.startswith(level))
            self.assertIn("conform 4/4", line)
            self.assertIn("exact 4/4", line)
        self.assertIn("in-grammar 4/4", summary)
        self.assertNotIn("FAILED", summary)

    def test_a_header_that_never_closes_fails_that_level_only(self):
        class Rambling(FakeBackend):
            never_close_objects = True

        code, output = run_script(Rambling)
        self.assertEqual(code, 0)
        summary = output[output.index("SUMMARY"):]
        self.assertNotIn("FAILED", summary)
        l2 = next(l for l in summary.splitlines() if l.startswith("L2"))
        l3 = next(l for l in summary.splitlines() if l.startswith("L3 "))
        self.assertIn("exact 4/4", l2)
        self.assertIn("exact 0/4", l3)
        self.assertIn("in-grammar 0/4", l3)

if __name__ == "__main__":
    unittest.main()
