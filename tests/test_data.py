import json
import shutil
import tempfile
import unittest
from pathlib import Path

from docode.data import all_tasks, garbled, load_subset, run_suffix, subset_path


class SubsetTests(unittest.TestCase):
    def setUp(self):
        self.data = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.data)
        for name, ids in (("subset.jsonl", (1, 2)), ("subset-floor-tile.jsonl", (7,))):
            (self.data / name).write_text("".join(json.dumps({"id": i, "domain": name}) + "\n" for i in ids))

    def test_names(self):
        self.assertEqual(subset_path(None, self.data).name, "subset.jsonl")
        self.assertEqual(subset_path("floor-tile", self.data).name, "subset-floor-tile.jsonl")
        self.assertEqual((run_suffix(None), run_suffix("floor-tile")), ("", "-floor-tile"))

    def test_scoring_finds_a_task_in_any_subset(self):
        self.assertEqual(sorted(all_tasks(self.data)), [1, 2, 7])
        self.assertEqual([t["id"] for t in load_subset("floor-tile", self.data)], [7])


class GarbledTests(unittest.TestCase):
    def test_the_robot_name_where_the_tile_should_be(self):
        self.assertTrue(garbled({"natural_language": "The robot robot2 has color color2.\nThe robot is at tile robot2."}))
        self.assertFalse(garbled({"natural_language": "The first robot is at the top-left corner."}))
        self.assertFalse(garbled({"natural_language": "The robot is at tile tile3."}))
