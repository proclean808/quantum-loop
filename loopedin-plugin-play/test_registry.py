import tempfile
import unittest
import zipfile
from pathlib import Path
from registry import validate

class RegistryTests(unittest.TestCase):
    def check_archive(self, entries, valid):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "plugin.zip"
            with zipfile.ZipFile(p, "w") as z:
                for name, content in entries.items():
                    z.writestr(name, content)
            if valid:
                result = validate(p)
                self.assertTrue(result["archive_validated"])
                self.assertFalse(result["public_listing_verified"])
            else:
                with self.assertRaises(ValueError):
                    validate(p)

    def test_valid(self):
        self.check_archive({".codex-plugin/plugin.json": '{"name":"test","version":"0.1.0"}'}, True)

    def test_traversal(self):
        self.check_archive({"../escape": "x"}, False)

    def test_missing(self):
        self.check_archive({"readme": "x"}, False)

if __name__ == "__main__":
    unittest.main()
