"""
Export every A3D_ node group in the open .blend to nodegroups/<module>.py (nodebpy).

One module per group, defining one Custom*Group class; groups used by other groups
are imported from their own module instead of being redefined. Asset metadata
(catalog, description, tags, author) goes to nodegroups/assets.json. Node positions
are not kept unless --keep-positions is given, which restores each node's location
(and disables auto-layout) when the group is rebuilt; add --keep-reroutes to also
preserve reroute nodes. Existing generated files are overwritten, but only after
every group has been generated successfully, so a failed run leaves nodegroups/ intact.

Before generating anything, every group node inside every exported group is checked:
a node with no node_tree, a linked (library) node_tree, or a node_tree outside the
exported set (e.g. missing the prefix) is reported and the run aborts.

  blender -b file.blend --python tools/export_nodegroups.py -- [--prefix A3D_]
                                                            [--keep-positions] [--keep-reroutes]
"""
import argparse
import json
import re
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_config import CONFIG
ROOT = CONFIG.root
sys.path.insert(0, str(CONFIG.path("libraries")))
from nodebpy.export import codegen, to_python  # noqa: E402

OUT = CONFIG.path("exports")


def _force_reroute_sockets():
    # A reroute passed bare into a typed input can't be best-matched at build time
    # (its output type is unresolved until linked), so always reference `.o.output`.
    original = codegen._output_expr

    def output_expr(val, from_node, from_socket, **kwargs):
        if from_node.bl_idname == "NodeReroute":
            kwargs["force_socket"] = True
        return original(val, from_node, from_socket, **kwargs)

    codegen._output_expr = output_expr


def class_name(name):
    return "".join(w[:1].upper() + w[1:] for w in re.split(r"[^0-9A-Za-z]+", name) if w) or "Group"


def module_name(name):
    return re.sub(r"[^0-9a-z]+", "_", name.lower()).strip("_")


def direct_deps(group):
    return sorted({n.node_tree.name for n in group.nodes
                   if getattr(n, "node_tree", None) is not None and n.node_tree is not group})


def preflight(groups, names):
    """Return a list of human-readable problems with nested group nodes."""
    problems = []
    for g in groups:
        for n in g.nodes:
            if n.bl_idname != "GeometryNodeGroup":
                continue
            t = n.node_tree
            where = f"[{g.name}] node {n.name!r} (label {n.label!r})"
            if t is None:
                problems.append(f"{where}: node_tree is None (deleted/renamed group or broken link)")
            elif t.library is not None:
                problems.append(f"{where}: uses linked tree {t.name!r} from {t.library.filepath!r}; "
                                f"make it local")
            elif t.name not in names:
                problems.append(f"{where}: uses tree {t.name!r}, which is not an exported group "
                                f"(prefix mismatch?)")
    return problems


def main():
    global OUT
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--prefix", default=CONFIG.data["pack"]["prefix"])
    ap.add_argument("--output", default=str(OUT), help="new empty directory; source is protected")
    ap.add_argument("--keep-positions", action="store_true",
                    help="restore node locations on rebuild (no auto-layout)")
    ap.add_argument("--keep-reroutes", action="store_true",
                    help="keep reroute nodes (implies disabling auto-layout)")
    opts = ap.parse_args(argv)
    OUT = Path(opts.output).resolve()
    source = CONFIG.path("source")
    if OUT == source or OUT in source.parents or source in OUT.parents:
        raise ValueError("Export destination must be separate from source")
    if OUT.exists() and any(OUT.iterdir()):
        raise ValueError(f"Export destination must be empty: {OUT}")
    prefix = opts.prefix
    if opts.keep_reroutes:
        _force_reroute_sockets()

    groups = sorted((g for g in bpy.data.node_groups
                     if g.bl_idname == "GeometryNodeTree" and g.name.startswith(prefix)),
                    key=lambda g: g.name)
    names = {g.name for g in groups}
    if not names:
        raise ValueError("No matching groups; refusing an empty export")
    classes = {n: class_name(n) for n in names}
    modules = {n: module_name(n) for n in names}
    assert len(set(modules.values())) == len(modules), "module name collision"

    problems = preflight(groups, names)
    if problems:
        print("\nExport aborted: problems with nested group nodes:", file=sys.stderr)
        for p in problems:
            print("  - " + p, file=sys.stderr)
        sys.exit(1)

    # Generate everything in memory first so a failure doesn't wipe nodegroups/.
    files = {}
    assets = {}
    for g in groups:
        deps = [d for d in direct_deps(g) if d in names]
        try:
            code = to_python(g, top_level="class", group_class_names=classes,
                             external_groups=deps,
                             snapshot_positions=opts.keep_positions,
                             keep_reroutes=opts.keep_reroutes)
        except codegen.CodegenError as e:
            print(f"\nCodegen failed for group {g.name!r}", file=sys.stderr)
            print(f"  deps passed: {deps}", file=sys.stderr)
            print(f"  error: {e}", file=sys.stderr)
            sys.exit(1)
        imports = "".join(f"from .{modules[d]} import {classes[d]}\n" for d in deps)
        header, _, rest = code.partition("\n\n\n")
        if not rest:  # no preamble separation; fall back to prepending
            header, rest = "", code
        files[modules[g.name]] = (f"{header}\n{imports}\n\n{rest}" if header
                                  else f"{imports}\n\n{rest}")
        a = g.asset_data
        if a:
            assets[g.name] = {"catalog_id": a.catalog_id, "description": a.description,
                              "tags": [t.name for t in a.tags], "author": a.author,
                              "class": classes[g.name], "module": modules[g.name]}
        else:
            assets[g.name] = {"class": classes[g.name], "module": modules[g.name]}

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "__init__.py").write_text('"""Node groups as nodebpy source; see tools/build_nodegroups.py."""\n')
    for mod, text in files.items():
        (OUT / f"{mod}.py").write_text(text, encoding="utf-8")
    (OUT / "assets.json").write_text(json.dumps(assets, indent=2, ensure_ascii=False) + "\n",
                                     encoding="utf-8")
    print(f"exported {len(groups)} node groups to {OUT}")


main()
