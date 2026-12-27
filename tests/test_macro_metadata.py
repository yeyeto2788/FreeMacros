"""Offline checks for FreeCAD macro metadata and its icon assets."""

import ast
import shutil
import unittest
import xml.etree.ElementTree as ElementTree
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from scripts import convert_files

MACROS_DIR = Path(convert_files.MACROS_DIR)
MACRO_FILES = sorted(path for path in MACROS_DIR.glob("*.py") if path.name != "__init__.py")
REQUIRED_METADATA = (
    "__Name__",
    "__Comment__",
    "__Author__",
    "__Version__",
    "__Date__",
    "__License__",
    "__Web__",
    "__Wiki__",
    "__Icon__",
    "__Help__",
    "__Status__",
    "__Requires__",
    "__Communication__",
)
SVG_NAMESPACE = "{http://www.w3.org/2000/svg}"


def _metadata(path):
    """Return top-level string metadata assigned in a macro file."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    values = {}
    for node in tree.body:
        if not isinstance(node, ast.Assign) or len(node.targets) != 1:
            continue
        target = node.targets[0]
        if isinstance(target, ast.Name) and target.id in REQUIRED_METADATA:
            try:
                values[target.id] = ast.literal_eval(node.value)
            except (ValueError, SyntaxError):
                values[target.id] = None
    return values


class MacroMetadataTests(unittest.TestCase):
    """Every shipped macro exposes the FreeCAD header metadata, including an icon."""

    def test_macros_are_discovered(self):
        """The repository still contains the three released macro files."""
        self.assertEqual(
            [path.name for path in MACRO_FILES],
            ["create_technical_drawing.py", "export_files.py", "take_pictures.py"],
        )

    def test_every_macro_defines_all_standard_metadata(self):
        """Metadata variables match the FreeCAD macro header example."""
        for path in MACRO_FILES:
            metadata = _metadata(path)
            with self.subTest(macro=path.name):
                for key in REQUIRED_METADATA:
                    self.assertIn(key, metadata)
                    self.assertIsInstance(metadata[key], str)
                    self.assertTrue(metadata[key].strip(), f"{key} must not be empty")

    def test_every_macro_points_to_an_existing_svg_icon(self):
        """__Icon__ names a local, parseable SVG file next to the macro."""
        for path in MACRO_FILES:
            metadata = _metadata(path)
            icon_name = metadata.get("__Icon__")
            with self.subTest(macro=path.name):
                self.assertIsInstance(icon_name, str)
                self.assertTrue(icon_name.endswith(".svg"))
                self.assertEqual(Path(icon_name).name, icon_name)
                icon_path = path.parent / icon_name
                self.assertTrue(icon_path.is_file(), f"missing icon {icon_path}")
                root = ElementTree.parse(icon_path).getroot()
                self.assertEqual(root.tag, f"{SVG_NAMESPACE}svg")
                self.assertEqual(root.attrib.get("viewBox"), "0 0 64 64")


class ReleasePackagingTests(unittest.TestCase):
    """The release archive keeps macro icons alongside the converted macros."""

    def test_release_archive_contains_macros_and_their_icons(self):
        """Icons referenced by __Icon__ are packaged unchanged."""
        with TemporaryDirectory() as tmp:
            staged_macros = Path(tmp) / "macros"
            staged_macros.mkdir()
            for path in MACRO_FILES:
                shutil.copy2(path, staged_macros / path.name)
                icon_name = _metadata(path)["__Icon__"]
                shutil.copy2(path.parent / icon_name, staged_macros / icon_name)
            release_dir = Path(tmp) / "release"
            with (
                patch.object(convert_files, "MACROS_DIR", str(staged_macros)),
                patch.object(convert_files, "RELEASE_DIR", str(release_dir)),
                patch("scripts.convert_files.subprocess.run") as poetry,
            ):
                poetry.return_value.stdout = "0.1.0\n"
                convert_files.main()

            archive_path = release_dir / "FreeCADMacros_v0.1.0.zip"
            self.assertTrue(archive_path.is_file())
            with ZipFile(archive_path) as archive:
                names = archive.namelist()
                expected_macros = [path.stem + ".FCMacro" for path in MACRO_FILES]
                expected_icons = [_metadata(path)["__Icon__"] for path in MACRO_FILES]
                for name in expected_macros + expected_icons:
                    self.assertIn(name, names)
                for path in MACRO_FILES:
                    macro_name = path.stem + ".FCMacro"
                    self.assertEqual(archive.read(macro_name), path.read_bytes())
                    icon_name = _metadata(path)["__Icon__"]
                    self.assertEqual(
                        archive.read(icon_name),
                        (path.parent / icon_name).read_bytes(),
                    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
