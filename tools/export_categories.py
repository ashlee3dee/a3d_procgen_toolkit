"""Export each node group's asset catalog from the open blend file.

Legacy standalone catalog JSON export (the site now uses the reference headings):
    blender -b A3D.blend --python tools/export_categories.py [-- out.json]

Writes tools/site/categories.json (or out.json), which build_site.py uses to group
and sort the site by the blend file's asset catalogs. The blend file is only read,
never saved.
"""
import json
import re
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_config import CONFIG

OUT = CONFIG.path("site_template") / "categories.json"
if "--" in sys.argv and sys.argv[sys.argv.index("--") + 1:]:
    OUT = Path(sys.argv[sys.argv.index("--") + 1])
CATALOG_FILE = "blender_assets.cats.txt"
NO_CATALOG = "00000000-0000-0000-0000-000000000000"
_LINE = re.compile(r"^([0-9a-fA-F-]{36}):([^:]*):(.*)$")


def find_catalog_file(blend_path):
    """Blender looks for the catalog file next to the blend, then in each parent folder."""
    for folder in (blend_path.parent, *blend_path.parent.parents):
        candidate = folder / CATALOG_FILE
        if candidate.is_file():
            return candidate
    return None


def read_catalogs(path):
    """{catalog uuid: 'Parent/Child'} from blender_assets.cats.txt."""
    catalogs = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if m := _LINE.match(line.strip()):
            catalogs[m.group(1).lower()] = m.group(2).strip("/")
    return catalogs


def main():
    if not bpy.data.filepath:
        sys.exit("error: open a saved .blend file (blender -b file.blend --python ...)")
    cats_file = CONFIG.path("catalogs")
    if not cats_file.is_file():
        cats_file = find_catalog_file(Path(bpy.data.filepath).resolve())
    if cats_file is None:
        sys.exit(f"error: no {CATALOG_FILE} found next to or above {bpy.data.filepath}")
    catalogs = read_catalogs(cats_file)

    nodes, missing = {}, []
    for group in bpy.data.node_groups:
        if group.asset_data is None:        # not marked as an asset
            continue
        catalog_id = str(group.asset_data.catalog_id).lower()
        path = "" if catalog_id == NO_CATALOG else catalogs.get(catalog_id)
        if path is None:
            missing.append(group.name)
            path = ""
        nodes[group.name] = path

    OUT.write_text(
        json.dumps({"nodes": dict(sorted(nodes.items(), key=lambda kv: kv[0].casefold()))}, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Wrote {OUT} ({len(nodes)} node groups, catalogs from {cats_file})")
    for name in missing:
        print(f"warning: {name!r} uses a catalog id that is not in {cats_file.name}", file=sys.stderr)


main()
