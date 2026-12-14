"""scripts/run_gateway.py end to end, against a fake gateway and a two-task dataset."""

import contextlib
import io
import json
import os
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from .helpers import DOMAINS
from .scripts import script
from .test_gateway_client import FakeGateway, reply

GOOD = ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b)\n  (:init\n    (clear a))\n"
        "  (:goal (and\n    (on a b)))\n)")


class RunGatewayTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        data = self.root / "data/planetarium"
        (data / "domains").mkdir(parents=True)
        shutil.copy(DOMAINS / "blocksworld/domain.pddl", data / "domains/blocksworld.pddl")
        example = {"natural_language": "Two blocks.", "problem_pddl": GOOD}
        (data / "examples.json").write_text(json.dumps({"blocksworld": [example]}))
        with (data / "subset.jsonl").open("w") as handle:
            for task_id in (1, 2):
                handle.write(json.dumps({"id": task_id, "domain": "blocksworld",
                                         "natural_language": "Two blocks, a on b."}) + "\n")
        self.module = script("run_gateway")
        self.module.ROOT = self.root

    def run_levels(self, gateway_script, *levels, subset=None):
        fake = FakeGateway(gateway_script)
        self.addCleanup(fake.close)
        out = io.StringIO()
        argv = ["run_gateway.py", "--model", "fake", "--shots", "1", "--base-url-var", "FAKE_URL",
                "--key-var", "FAKE_KEY", "--levels", *levels, *(["--subset", subset] if subset else [])]
        with mock.patch.dict(os.environ, {"FAKE_URL": fake.url, "FAKE_KEY": "k", "no_proxy": "*"}), \
                mock.patch("sys.argv", argv), mock.patch("time.sleep", lambda s: None), \
                contextlib.redirect_stdout(out):
            self.module.main()
        run = "fake-k1" + (f"-{subset}" if subset else "") + "-gw"
        records = [json.loads(line) for line in
                   (self.root / "experiments/runs" / run / "generations.jsonl").read_text().splitlines()]
        return records, out.getvalue()

    def test_one_failed_request_is_recorded_not_fatal(self):
        records, printed = self.run_levels([(400, "no"), reply(GOOD)], "L0")
        self.assertEqual(sorted(r["finish_reason"] for r in records), ["error", "stop"])
        self.assertIn("1 request(s) failed", printed)

    def test_grammar_prompting_shows_the_grammar_and_does_not_enforce_it(self):
        fake_bodies = []
        original = self.module.complete
        self.module.complete = lambda url, key, body: fake_bodies.append(body) or original(url, key, body)
        records, _ = self.run_levels([reply(GOOD)] * 4, "L0", "GP")
        self.assertEqual({r["level"] for r in records}, {"L0", "GP"})
        self.assertFalse(any("structured_outputs" in body for body in fake_bodies))
        self.assertEqual(sorted("root ::=" in body["messages"][0]["content"] for body in fake_bodies),
                         [False, False, True, True])

    def test_a_level_the_gateway_refuses_outright_is_skipped(self):
        records, printed = self.run_levels([reply(GOOD), reply(GOOD), (400, "no")], "L0", "L2")
        self.assertEqual({r["level"] for r in records}, {"L0"})
        self.assertIn("L2 skipped", printed)

    def test_rerunning_one_level_keeps_the_others(self):
        self.run_levels([reply(GOOD)], "L0", "L2")
        records, _ = self.run_levels([reply(GOOD.replace("(clear a)", "(clear b)"))], "L2")
        self.assertEqual(sorted(r["level"] for r in records), ["L0", "L0", "L2", "L2"])
        self.assertTrue(all("(clear b)" in r["text"] for r in records if r["level"] == "L2"))
        self.assertTrue(all("(clear a)" in r["text"] for r in records if r["level"] == "L0"))

    def test_native_l4_never_takes_the_answer_for_the_analysis(self):
        # A server that does not think: the "thinking" call just answers.
        records, printed = self.run_levels([reply(GOOD)], "L4")
        self.assertIn("no reasoning came back", printed)
        self.assertEqual([r["finish_reason"] for r in records], ["no_analysis", "no_analysis"])
        self.assertEqual([r["analysis"] for r in records], ["", ""])

    def test_native_l4_hands_the_reasoning_back(self):
        # every thinking call goes out before any answering call
        records, printed = self.run_levels([reply("", reasoning="b sits on a")] * 2 + [reply(GOOD)], "L4")
        self.assertNotIn("no reasoning", printed)
        self.assertEqual([r["analysis"] for r in records], ["b sits on a"] * 2)

    def test_another_subset_runs_into_its_own_directory(self):
        data = self.root / "data/planetarium"
        (data / "subset-extra.jsonl").write_text(json.dumps(
            {"id": 9, "domain": "blocksworld", "natural_language": "Two blocks."}) + "\n")
        self.run_levels([reply(GOOD)], "L0")
        records, _ = self.run_levels([reply(GOOD)], "L0", subset="extra")
        self.assertEqual([r["task_id"] for r in records], [9])
        self.assertTrue((self.root / "experiments/runs/fake-k1-gw/generations.jsonl").exists())
