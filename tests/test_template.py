"""Check the standalone macro template and its treatment in releases."""

import runpy
import shutil
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock
from unittest.mock import patch
from zipfile import ZipFile

from scripts import convert_files

TEMPLATE = Path(convert_files.MACROS_DIR) / "template.py"


class TemplateTests(unittest.TestCase):
    """Exercise the template without requiring FreeCAD or Poetry."""

    def test_example_with_and_without_a_document(self):
        """Warn on an empty session and summarize an open document."""
        freecad = Mock(ActiveDocument=None)
        with patch.dict("sys.modules", FreeCAD=freecad):
            runpy.run_path(str(TEMPLATE), run_name="__main__")
            freecad.Console.PrintWarning.assert_called_once()
            freecad.Console.PrintMessage.assert_not_called()

            freecad.ActiveDocument = Mock(Label="Bracket", Objects=[1, 2])
            runpy.run_path(str(TEMPLATE), run_name="__main__")
            freecad.Console.PrintMessage.assert_called_once_with(
                "Bracket - Objects: 2\n"
            )

    def test_release_includes_renamed_copy_but_not_template(self):
        """Package a contributor's copy unchanged as a standalone macro."""
        with TemporaryDirectory() as tmp:
            macros = Path(tmp) / "macros"
            macros.mkdir()
            shutil.copy(TEMPLATE, macros)
            shutil.copy(TEMPLATE, macros / "document_summary.py")
            (macros / "__init__.py").touch()
            (macros / "__pycache__").mkdir()

            with (
                patch.object(convert_files, "MACROS_DIR", macros),
                patch.object(convert_files, "RELEASE_DIR", tmp),
                patch("scripts.convert_files.subprocess.run") as poetry,
            ):
                poetry.return_value.stdout = "0.1.0\n"
                convert_files.main()

            with ZipFile(Path(tmp) / "FreeCADMacros_v0.1.0.zip") as archive:
                self.assertEqual(archive.namelist(), ["document_summary.FCMacro"])
                self.assertEqual(
                    archive.read("document_summary.FCMacro"), TEMPLATE.read_bytes()
                )
