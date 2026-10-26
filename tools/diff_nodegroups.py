"""Diff the A3D node group names of two .blend files (run inside Blender).

  blender --factory-startup -b --python tools/diff_nodegroups.py -- NEW.blend [OLD.blend] [--prefix A3D]

OLD defaults to NEW's Blender backup (NEW.blend1). Exits 1 if the lists differ.
"""
import argparse
import sys

from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_config import CONFIG

import bpy


def node_group_names(path, prefix):
    with bpy.data.libraries.load(path) as (data_from, _):
        return sorted(n for n in data_from.node_groups if n.startswith(prefix))


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser(prog="diff_nodegroups")
    parser.add_argument("new_path", nargs="?", help="current .blend (direct-script compatibility)")
    parser.add_argument("old_path", nargs="?", help="previous .blend")
    parser.add_argument("--new", help="the current .blend")
    parser.add_argument("--old", help="the previous .blend (default: NEW.blend1)")
    parser.add_argument("--prefix", default=CONFIG.data["pack"]["prefix"], help="node group name prefix (default: A3D)")
    args = parser.parse_args(argv)
    args.new = args.new or args.new_path
    if not args.new:
        parser.error("provide --new")
    old_path = args.old or args.old_path or args.new + "1"
    for path in (args.new, old_path):
        if not Path(path).is_file():
            parser.error(f"Blend file not found: {path}")

    old = node_group_names(old_path, args.prefix)
    new = node_group_names(args.new, args.prefix)
    old_set, new_set = set(old), set(new)
    added, removed = sorted(new_set - old_set), sorted(old_set - new_set)

    print(f"Old: {old_path} ({len(old)} groups)")
    print(f"New: {args.new} ({len(new)} groups)")
    for title, names in (("Added", added), ("Removed", removed)):
        print(f"\n{title} ({len(names)}):")
        for name in names:
            print(f"  {name}")
        if not names:
            print("  (none)")
    print(f"\n{len(old_set & new_set)} unchanged")
    return 1 if added or removed else 0


if __name__ == "__main__":
    sys.exit(main())
