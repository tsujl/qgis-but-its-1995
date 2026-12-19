"""The distributable must be a complete QGIS plugin, not a source-code ZIP."""
import configparser
from pathlib import Path
import re
import sys
import tempfile
import unittest
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from build_plugin import build


class PackageTests(unittest.TestCase):
    def test_installable_complete_reproducible_archive(self):
        with tempfile.TemporaryDirectory() as directory:
            first = build(Path(directory) / "first.zip")
            second = build(Path(directory) / "second.zip")
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with zipfile.ZipFile(first) as archive:
                self.assertIsNone(archive.testzip())
                names = archive.namelist()
                self.assertTrue(all(n.startswith("qgis_but_its_1995/") for n in names))
                self.assertTrue(all("__pycache__" not in n for n in names))
                self.assertNotIn("qgis_but_its_1995/assets/icons/dash.svg", names)
                self.assertTrue(all(Path(n).suffix in (".py", ".txt", ".qss", ".svg")
                                    or Path(n).name in ("LICENSE", "COPYING") for n in names))
                for required in ("__init__.py", "plugin.py", "theme.py", "metadata.txt", "LICENSE", "COPYING", "assets/classic.qss"):
                    self.assertIn("qgis_but_its_1995/" + required, names)
                metadata = configparser.ConfigParser()
                metadata.read_string(archive.read("qgis_but_its_1995/metadata.txt").decode())
                self.assertEqual(metadata["general"]["name"], "QGIS but it’s 1995")
                qss = archive.read("qgis_but_its_1995/assets/classic.qss").decode()
                for asset in re.findall(r'@ASSETS@/([^"\)]+)', qss):
                    self.assertIn("qgis_but_its_1995/assets/" + asset, names)


if __name__ == "__main__":
    unittest.main()
