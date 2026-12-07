import copy
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from runtime.singlestak import compile_intent, validate_plan, validate_genome, graph_order, pack, ROOT

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.intent = json.loads((ROOT / "examples/intent.json").read_text())
        self.plan = compile_intent(self.intent)
        self.genome = json.loads((ROOT / "genome/example.json").read_text())

    def test_compile(self):
        self.assertEqual([], validate_plan(self.plan))
        self.assertEqual(self.plan, compile_intent(self.intent))

    def test_unavailable_capability(self):
        self.intent["requirements"][0]["capabilities"] = ["unknown"]
        with self.assertRaises(ValueError):
            compile_intent(self.intent)

    def test_authority(self):
        self.plan["engines"][0]["authority_ref"] = "expanded"
        self.assertTrue(validate_plan(self.plan))

    def test_cycle(self):
        self.plan["engines"][0]["dependencies"] = [self.plan["engines"][0]["id"]]
        self.assertTrue(validate_plan(self.plan))

    def test_missing_reference(self):
        self.plan["engines"][0]["dependencies"] = ["absent"]
        self.assertTrue(validate_plan(self.plan))

    def test_unsafe_path(self):
        self.plan["engines"][0]["outputs"] = ["../escape"]
        self.assertTrue(validate_plan(self.plan))

    def test_duplicate_requirement(self):
        self.intent["requirements"].append(copy.deepcopy(self.intent["requirements"][0]))
        with self.assertRaises(ValueError):
            compile_intent(self.intent)

    def test_genome(self):
        self.assertEqual([], validate_genome(self.genome))
        self.assertTrue(validate_genome(self.genome, release=True))

    def test_false_pass(self):
        self.genome["tests"][0]["status"] = "passed"
        self.assertTrue(validate_genome(self.genome, release=True))

    def test_missing_genome_reference(self):
        self.genome["requirements"][0]["tests"] = ["missing"]
        self.assertTrue(validate_genome(self.genome))

    def test_pack(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "stak.zip"
            pack(self.intent, p)
            with ZipFile(p) as z:
                manifest = json.loads(z.read("MANIFEST.json"))["sha256"]
                self.assertEqual(set(z.namelist()), set(manifest) | {"MANIFEST.json"})
                for n, h in manifest.items():
                    self.assertEqual(h, hashlib.sha256(z.read(n)).hexdigest())
            with self.assertRaises(FileExistsError):
                pack(self.intent, p)

if __name__ == "__main__":
    unittest.main()
