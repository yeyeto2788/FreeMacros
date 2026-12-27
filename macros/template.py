#! /usr/bin/env python3
# -*- coding: utf-8 -*-
"""Show a summary of the active FreeCAD document."""

__Name__ = "Document summary"
__Comment__ = "Show the active document's label and object count in the report view"
__Author__ = "Your name"
__Version__ = "0.1.0"
__Date__ = "2026-12-27"
__License__ = "LGPL-2.1"
__Web__ = "https://github.com/yeyeto2788/FreeMacros"
__Wiki__ = "https://github.com/yeyeto2788/FreeMacros#create-a-macro"
__Help__ = "Open a document and run the macro to see its summary in the report view"
__Status__ = "Alpha"
__Requires__ = "FreeCAD >= 0.19"
__Communication__ = "https://github.com/yeyeto2788/FreeMacros/issues"

import FreeCAD

DEBUG = False


def console_message(msg):
    """Print a message in the report view."""
    FreeCAD.Console.PrintMessage(f"{msg}\n")


def console_warning(msg):
    """Print a warning in the report view."""
    FreeCAD.Console.PrintWarning(f"{msg}\n")


def console_error(msg):
    """Print an error in the report view."""
    FreeCAD.Console.PrintError(f"{msg}\n")


def console_debug(msg):
    """Print a message only when debugging is enabled."""
    if DEBUG:
        console_message(f"Debug : {msg}")


def main():
    """Report the active document's label and object count."""
    document = FreeCAD.ActiveDocument
    if document is None:
        console_warning("Open a document before running this macro.")
        return

    # Replace this example with your macro's logic.
    console_debug(f"Active document: {document.Name}")
    console_message(f"{document.Label} - Objects: {len(document.Objects)}")


if __name__ == "__main__":
    main()
