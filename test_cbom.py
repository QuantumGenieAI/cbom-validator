import json
import unittest
from pathlib import Path
from cbom import validate


class Validation(unittest.TestCase):
    def setUp(self):
        self.doc = json.loads(Path(__file__).with_name("examples").joinpath("algorithm.json").read_text())

    def test_versions(self):
        for version in ("1.6", "1.7"):
            self.doc["specVersion"] = version
            self.assertEqual(validate(json.dumps(self.doc)), [])

    def test_schema(self):
        self.doc["version"] = -1
        self.assertIn("validation", validate(json.dumps(self.doc))[0])

    def test_duplicate(self):
        self.doc["components"].append(dict(self.doc["components"][0], name="Other"))
        self.assertIn("duplicates", validate(json.dumps(self.doc))[0])

    def test_nested(self):
        self.doc["components"] = [{"name":"App","type":"application","components":self.doc["components"]}]
        self.assertEqual(validate(json.dumps(self.doc)), [])

    def test_missing_evidence(self):
        del self.doc["components"][0]["cryptoProperties"]
        self.assertTrue(validate(json.dumps(self.doc)))
        self.doc["components"] = []
        self.assertTrue(validate(json.dumps(self.doc)))

    def test_bad_input(self):
        for text in ("{", "null", '{"a":1,"a":2}', '{"specVersion":"1.5"}', "NaN"):
            self.assertTrue(validate(text))
