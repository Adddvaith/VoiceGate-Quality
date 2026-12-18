import unittest, json
from pathlib import Path
from main import run


class Checks(unittest.TestCase):
    def setUp(self):
        self.data = json.loads(Path("sample.json").read_text(encoding="utf8"))

    def test_demo(self):
        result = run(self.data)
        self.assertTrue(result)
        json.dumps(result, allow_nan=False)

    def test_clipping(self):
        self.assertIn("clipping", run(self.data)["overloaded"]["flags"])

    def test_wide(self):
        self.assertFalse(run(self.data)["wide"]["flags"])
