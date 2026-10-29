"""
Build the node groups in nodegroups/ into a .blend (the .blend is a build product).

Builds synchronized source classes without modifying the manifest. Use --sync
to reconcile metadata separately, preserving existing metadata by group name.

  blender --factory-startup -b --python tools/build_nodegroups.py -- [--output X.blend]
"""
import argparse
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parent.parent if "__file__" in globals() else Path.cwd()
sys.path.insert(0, str(ROOT / "tools"))
from project_config import CONFIG
sys.path.insert(0, str(CONFIG.path("libraries")))
sys.path.insert(0, str(CONFIG.path("source").parent))

from nodebpy.builder import CustomGeometryGroup
from nodegroup_assets import discover_groups, read_assets, reconcile_assets, validate_assets, write_assets
from node_reference import read_catalogs
from nodegroup_previews import assign_icon_preview, read_icon_previews


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--output", default=str(CONFIG.path("output")))
    ap.add_argument("--sync", action="store_true", help="update the manifest without building")
    opts = ap.parse_args(argv)
    out = Path(opts.output).resolve()
    if out.suffix.lower() != ".blend":
        raise ValueError("Build output must have a .blend extension")
    if bpy.app.version < tuple(CONFIG.data["runtime"]["minimum_blender"]):
        raise ValueError("Blender is older than runtime.minimum_blender")

    manifest_path = CONFIG.path("manifest")
    existing = read_assets(manifest_path)
    groups = discover_groups(CONFIG.package, CustomGeometryGroup)
    if not groups:
        raise ValueError("No source groups found; refusing an empty build/sync")
    assets = reconcile_assets(groups, existing, CONFIG.package,
                             author=CONFIG.data["pack"]["author"], tags=CONFIG.data["pack"]["tags"])
    added = sorted(assets.keys() - existing.keys(), key=str.casefold)
    removed = sorted(existing.keys() - assets.keys(), key=str.casefold)
    if opts.sync:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        write_assets(manifest_path, assets)
        print(f"Manifest synchronized: {len(added)} added, {len(removed)} removed")
        return
    if existing != assets:
        raise ValueError("Manifest differs from source discovery. Run sync and review assets.json first.")
    catalogs = CONFIG.path("catalogs")
    if not catalogs.is_file():
        raise ValueError(f"Catalog file missing: {catalogs}")
    validate_assets(assets, read_catalogs(catalogs))
    previews = (read_icon_previews(CONFIG.path("icon_manifest"), assets)
                if "icon_manifest" in CONFIG.data["paths"] else {})
    if previews:
        print(f"Validated {len(previews)} asset icons", flush=True)
    for name, meta in assets.items():
        group = groups[name].create_group()
        if group.name != name:
            raise ValueError(f"{name!r} built an unexpected group: {group.name!r}")
        group.use_fake_user = True
        if "catalog_id" in meta:
            group.asset_mark()
            data = group.asset_data
            data.catalog_id = meta["catalog_id"]
            data.description = meta["description"]
            data.author = meta["author"]
            for tag in meta["tags"]:
                data.tags.new(tag, skip_if_exists=True)
            if name in previews:
                assign_icon_preview(group, previews[name])

    missing = [n for n in assets if n not in bpy.data.node_groups]
    if missing:
        raise SystemExit(f"groups not built: {missing}")
    out.parent.mkdir(parents=True, exist_ok=True)
    if catalogs.is_file() and catalogs != out.parent / "blender_assets.cats.txt":
        import shutil
        shutil.copy2(catalogs, out.parent / "blender_assets.cats.txt")
    bpy.ops.wm.save_as_mainfile(filepath=str(out), compress=CONFIG.data["build"]["compress"])
    if previews:
        print(f"embedded {len(previews)} custom asset previews")
    print(f"built {len(assets)} node groups -> {out}")


if __name__ == "__main__":
    main()
