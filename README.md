# Node pack development toolkit

Author Geometry Nodes in Python, build a Blender asset library, and generate a
searchable reference site. Pack settings live in **toolkit.json**. Source groups
and their metadata are versioned; Blender files are build products.

## Install and build

Install Python 3.10+ and Blender matching `runtime.minimum_blender` (currently
5.3+). Clone the repository, open a terminal in its directory, then run:

```sh
python tools/run.py setup --blender /path/to/blender
python tools/run.py doctor --blender /path/to/blender
python tools/run.py build --blender /path/to/blender
```

On Windows use a quoted path to `blender.exe`. If Blender is on PATH, omit
`--blender`. Alternatively set the `BLENDER` environment variable. Setup installs
the pinned nodebpy dependency with Blender's bundled Python into `.blender_libs`;
it does not install `bpy` into your host Python. Setup requires network access.
Setup also generates missing bundled asset icons from the tracked icon designs
and fonts. Existing icons are validated without being overwritten.
`doctor` imports the source groups and checks the runtime, manifest, and catalog.

Build writes the configured `.blend` plus `blender_assets.cats.txt` into `build/`.
Add that output folder as an Asset Library in Blender Preferences. Build never
rewrites the source manifest. If it reports a mismatch, run `sync`, inspect the
manifest changes, then build again.

## Develop your own pack

Edit `toolkit.json`: pack name, prefix, author, tags, catalog parent, paths,
Blender requirement, nodebpy pin, compression, documentation exclusions, and GIF
defaults. `python tools/run.py config` displays the resolved configuration file
and the path root. All configured relative paths belong to the config directory.
Use `--config other/toolkit.json` or `NODEPACK_CONFIG` for another pack.
Command-line file paths are relative to the invoking terminal directory.
Executable precedence is `--blender`, `BLENDER`, config, then PATH lookup.
`GIFSICLE` overrides the configured GIF executable.

The source directory must be a Python package (include `__init__.py`), with a
valid Python identifier as its directory name. Put one `CustomGeometryGroup`
class in each module; imports between groups should be relative. Supply `_name`,
`_tree_properties['description']`, socket descriptions, frames, and labels.
Existing groups keep their names and metadata when you change the config;
config defaults apply to newly discovered groups. Renaming the pack does not
automatically rename Python classes, nodes, or existing catalog paths.

```sh
python tools/run.py sync --blender /path/to/blender
python tools/run.py build --blender /path/to/blender --output build/test.blend
python tools/run.py test
```

`sync` discovers classes, preserves metadata by group name (or module/class for
renames), adds new groups, and removes absent groups from `assets.json`. Review
the diff before committing. A module import error aborts synchronization.
Groups without a `catalog_id` stay non-assets. Edit asset metadata in the
manifest and maintain category UUIDs in the configured catalogs file.

## Workflow and commands

```text
toolkit.json + source classes + assets.json + catalogs
    -> build -> .blend asset library + catalogs
    -> sync  -> reviewed assets.json changes
.blend -> export -> separate Python package for review/migration
.blend -> pull -> Markdown reference -> site -> static HTML
Markdown reference -> push -> .blend descriptions (explicit --save)
```

| Command | Purpose |
| --- | --- |
| `config` | Validate and show pack configuration |
| `setup` | Install the configured nodebpy version |
| `doctor` | Check Blender, dependency imports, source discovery, catalogs |
| `sync` | Explicitly reconcile asset metadata with source classes |
| `build` | Build all discovered, synchronized classes into a `.blend` |
| `export --blend FILE --output DIR` | Export to a new/empty directory; source is protected |
| `diff --new FILE --old FILE` | Compare group names; exits 1 for differences |
| `pull --blend FILE` | Generate the Markdown reference from Blender |
| `push --blend FILE --dry-run` | Preview reference changes; use `--save` to persist |
| `site` | Generate the configured static site |
| `gifs` | Compress GIFs using gifsicle, retaining originals |
| `test` | Run standard-library workflow tests |

Blender commands always start with factory settings and propagate Python errors
as failing process exit codes. Input blend selection is `--blend`,
`NODEPACK_BLEND`, legacy `A3D_BLEND`, then config. Diff defaults old to new + `1`.
Export accepts `--keep-positions` and `--keep-reroutes` for migrations, but source
groups in this repository use automatic layout. Export never replaces source;
inspect its output before manually adopting any generated modules.

Node documentation belongs in the node groups. Pull and site generation are
explicit author actions, never part of build. The site template, CSS, JS, and
palette remain editable assets in `tools/site/`; config selects that directory.

## Sharing and verification

Commit the config, `tools/`, `tests/`, source package, manifest, and catalogs.
Do not commit `.blender_libs`, virtual environments, local Blender files,
generated exports, or build products. A fresh clone should pass `test`, `setup`,
`doctor`, and `build`. Unit CI checks the portable tools on Windows and Linux;
full node evaluation requires Blender and is verified separately. Tests do not
prove geometric correctness of individual algorithms.

Before publishing, choose a license for your own code and pack assets and review
dependency licensing. This repository does not assign a new license on your
behalf. The installed nodebpy package declares GPL-3.0-or-later.
