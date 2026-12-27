# FreeMacros

FreeCAD Macros in order to automate some manual processes.

- [FreeMacros](#freemacros)
  - [Available macros](#available-macros)
    - [Create technical drawing](#create-technical-drawing)
    - [Export files](#export-files)
    - [Take pictures](#take-pictures)
  - [Take pictures on `.jpg` and `.png` file format from different cameras perspectives. The images are saved on a `Images` folder within the same directory as the document the pictures are taken from.](#take-pictures-on-jpg-and-png-file-format-from-different-cameras-perspectives-the-images-are-saved-on-a-images-folder-within-the-same-directory-as-the-document-the-pictures-are-taken-from)
  - [Install dependencies for development](#install-dependencies-for-development)
  - [Create a macro](#create-a-macro)
  - [Generate Macros](#generate-macros)
  - [Automatic deployment](#automatic-deployment)
## Available macros

### Create technical drawing
Create basic technical design page per object on the document with all possible views (without measurements).

### Export files
Export all objects on documents into `.stl` and `.step` file format. Each file format will be saved into a folder named as the file formats (`STEP`, `STL`) with each object in each folder.

### Take pictures

Take pictures on `.jpg` and `.png` file format from different cameras perspectives. The images are saved on a `Images` folder within the same directory as the document the pictures are taken from.
---

## Install dependencies for development

This step is not mandatory as we'll be heavily using docker for development and for executing the code on this repository.

- Clone this repository
  - `git clone https://github.com/yeyeto2788/FreeMacros.git`
- Create the virtual environment and activate it
  - `poetry shell`
- Install dependencies
  - `poetry install`
- Instantiate the pre-commit plugin
  - `poetry run pre-commit install`

## Create a macro

Copy [`macros/template.py`](macros/template.py) to a new file in `macros/`:

```sh
cp macros/template.py macros/document_summary.py
```

Update the metadata at the top (including the name, author, date and help text)
and replace the example in `main()`. Set `DEBUG = True` for extra messages.
Keep the file self-contained: each macro runs on its own in FreeCAD.

To try the example, save a copy as `document_summary.FCMacro` in your FreeCAD
macro directory. In FreeCAD, choose **Macro → Macros**, select the file and
click **Execute**. The report view shows the active document's label and object
count, or a warning if no document is open.

## Generate Macros

With Poetry on your PATH, run the following from the repository root. The script
uses `poetry version -s` for the archive name and packages each `.py` file in
`macros/` as a `.FCMacro`, except `__init__.py` and `template.py`.

```console
$ python scripts/convert_files.py
Release zip file './release/FreeCADMacros_v0.1.0.zip' created.
```

## Automatic deployment

Still WIP but I'm planning to get the zip release file and place it onto the FreeCAD macro folder.
## License

The macros are licensed under the [LGPL-2.1](LICENSE), the same license as FreeCAD.
