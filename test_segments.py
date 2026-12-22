import json
from pathlib import Path
import unittest

import segments as model


class TestAnalysis(unittest.TestCase):
    def setUp(self):
        self.sample = json.loads(Path(__file__).with_name('example.json').read_text(encoding="utf-8"))

    def test_every_customer_once(self):
        r=model.analyze(self.sample)
        members=[c for p in r["profiles"] for c in p["members"]]
        self.assertEqual(len(members),18)
        self.assertEqual(len(set(members)),18)

    def test_reject_duplicate(self):
        self.sample["sales"].append(self.sample["sales"][0])
        with self.assertRaises(ValueError):
            model.analyze(self.sample)

    def test_cutoff(self):
        self.sample["sales"].append(["extra","future","2030-01-01",10])
        self.assertNotIn("future",str(model.analyze(self.sample)))


if __name__ == "__main__":
    unittest.main()
