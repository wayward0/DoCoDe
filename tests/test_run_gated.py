"""scripts/run_gated.py end to end, against a fake gateway and a one-task dataset."""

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

GOOD = ("(define (problem p)\n  (:domain blocksworld)\n  (:objects a b)\n"
        "  (:init\n    (on-table a) (on-table b) (clear a) (clear b) (arm-empty))\n"
        "  (:goal (and\n    (on a b)))\n)")


class RunGatedTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root)
        data = self.root / "data/planetarium"
        (data / "domains").mkdir(parents=True)
        shutil.copy(DOMAINS / "blocksworld/domain.pddl", data / "domains/blocksworld.pddl")
        example = {"natural_language": "Two blocks on the table.", "problem_pddl": GOOD}
        (data / "examples.json").write_text(json.dumps({"blocksworld": [example]}))
        with (data / "subset.jsonl").open("w") as handle:
            handle.write(json.dumps({"id": 1, "name": "t1", "domain": "blocksworld",
                                     "natural_language": "Two blocks a and b on the table; a on b at the end.",
                                     "problem_pddl": GOOD, "is_placeholder": False}) + "\n")

    def test_the_three_stages_run_and_the_levels_land_in_the_run_dir(self):
        module = script("run_gated")
        # the L0 answer leaves a nowhere / goal-unreachable state, so the verifiers
        # flag it and the reasoning stages fire: three replies in total
        fake = FakeGateway([reply(GOOD), reply("", reasoning="step by step: a onto b"),
                            reply(GOOD)])
        self.addCleanup(fake.close)
        argv = ["--base-url-var", "U", "--key-var", "K", "--model", "Qwen3.8-27B-FP8", "--reasoning", "native"]
        env = {**os.environ, "U": fake.url, "K": "key", "no_proxy": "*"}
        with mock.patch("sys.argv", ["run_gated.py", *argv]), \
                mock.patch.object(module, "ROOT", self.root), \
                mock.patch.dict("os.environ", env, clear=True), \
                mock.patch.object(module.time, "sleep", lambda s: None), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(module.main(), 0)
        run = self.root / "experiments/runs/Qwen3.8-27B-FP8-k4-gated-live"
        levels = [json.loads(line)["level"] for line in (run / "generations.jsonl").read_text().splitlines()]
        meta = json.loads((run / "meta.json").read_text())
        self.assertEqual(meta["flagged"], 1)
        self.assertEqual(levels, ["L0", "L4", "gated"])
        gated = json.loads((run / "generations.jsonl").read_text().splitlines()[-1])
        self.assertEqual(gated["from"], "L4")
        self.assertEqual(gated["text"].strip(), GOOD)


if __name__ == "__main__":
    unittest.main()
