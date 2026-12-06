"""Validate icon coverage and embed paper-backed SVG asset previews in Blender."""

import json
import math
from pathlib import Path
import re
import tempfile
import xml.etree.ElementTree as ET


SVG = "http://www.w3.org/2000/svg"
PREVIEW_SIZE = 256
# Add breathing room around the original view box, without changing source SVGs.
PADDING_FRACTION = 0.125


def prepare_icon_previews(config, assets, *, generate_missing=False):
    """Generate missing bundled icons during setup, then validate coverage."""
    if "icon_manifest" not in config.data["paths"]:
        return {}
    manifest = config.path("icon_manifest")
    if not manifest.is_file():
        bundled_source = Path(__file__).resolve().parents[1] / "nodegroups"
        if (generate_missing and config.path("source") == bundled_source
                and manifest.name == "manifest.json"):
            from generate_node_icons import main
            main(output=manifest.parent)
        else:
            raise ValueError(
                f"Icon manifest missing: {manifest}. Run setup for the bundled pack; "
                "other packs must supply their configured icon manifest."
            )
    return read_icon_previews(manifest, assets)


def preview_svg(source, paper):
    """Wrap an SVG in an opaque paper tile using only the standard library."""
    root = ET.fromstring(source)
    if root.tag != f"{{{SVG}}}svg":
        raise ValueError("Icon must be an SVG document")
    try:
        x, y, width, height = map(float, root.attrib["viewBox"].replace(",", " ").split())
    except (KeyError, ValueError) as error:
        raise ValueError("Icon must have a four-number viewBox") from error
    if not all(math.isfinite(v) for v in (x, y, width, height)) or width <= 0 or height <= 0:
        raise ValueError("Icon viewBox must be finite with positive dimensions")
    padding = max(width, height) * PADDING_FRACTION
    side = max(width, height) + 2 * padding
    left, top = x + width / 2 - side / 2, y + height / 2 - side / 2
    root.set("viewBox", f"{left:g} {top:g} {side:g} {side:g}")
    root.set("width", str(PREVIEW_SIZE))
    root.set("height", str(PREVIEW_SIZE))
    root.insert(0, ET.Element(f"{{{SVG}}}rect", {
        "x": f"{left:g}", "y": f"{top:g}", "width": f"{side:g}",
        "height": f"{side:g}", "fill": paper,
    }))
    ET.register_namespace("", SVG)
    return ET.tostring(root, encoding="unicode")


def read_icon_previews(manifest_path, assets):
    """Preflight assigned SVGs for existing groups before the node-group build.

    Ignore assignments for missing groups. Match existing groups by name and
    verify their source module. Non-asset groups need no preview.
    """
    manifest_path = Path(manifest_path).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
    if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
        raise ValueError("Icon manifest schema_version must be 1")
    entries = manifest.get("icons")
    if not isinstance(entries, list):
        raise ValueError("Icon manifest icons must be a list")
    paper = manifest.get("palette", {}).get("paper")
    if not isinstance(paper, str) or not re.fullmatch(r"#[0-9a-fA-F]{6}", paper):
        raise ValueError("Icon palette.paper must be a six-digit hex color")
    required = {name for name, meta in assets.items() if "catalog_id" in meta}
    seen, previews = set(), {}
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("node"), str):
            raise ValueError("Every icon assignment must have a node name")
        name = entry["node"]
        if name not in assets:
            print(f"Skipping icon assignment for missing node group: {name}")
            continue
        if name in seen:
            raise ValueError(f"Duplicate icon assignment: {name}")
        seen.add(name)
        if entry.get("module") != assets[name]["module"]:
            raise ValueError(f"{name}: icon module does not match the source manifest")
        filename = entry.get("file")
        if not isinstance(filename, str) or not filename.strip():
            raise ValueError(f"{name}: icon file must be a relative SVG path")
        relative = Path(filename)
        source = (manifest_path.parent / relative).resolve()
        if relative.is_absolute() or not source.is_relative_to(manifest_path.parent):
            raise ValueError(f"{name}: icon path must stay inside the icon pack")
        if source.suffix.lower() != ".svg" or not source.is_file():
            raise ValueError(f"{name}: SVG icon file missing: {source}")
        try:
            prepared = preview_svg(source.read_text(encoding="utf-8-sig"), paper)
        except (ET.ParseError, ValueError) as error:
            raise ValueError(f"{name}: invalid SVG icon: {error}") from error
        if name in required:
            previews[name] = prepared
    missing = sorted(required - previews.keys(), key=str.casefold)
    if missing:
        raise ValueError("Missing asset icons: " + ", ".join(missing))
    return previews


def assign_icon_preview(group, svg):
    """Load synchronously; Blender embeds both preview buffers in the ID itself."""
    import bpy

    with tempfile.TemporaryDirectory(prefix="nodepack-preview-") as temporary:
        filename = Path(temporary) / "preview.svg"
        filename.write_text(svg, encoding="utf-8")
        with bpy.context.temp_override(id=group):
            result = bpy.ops.ed.lib_id_load_custom_preview(filepath=str(filename))
        preview = group.preview
        if (result != {"FINISHED"} or preview is None
                or tuple(preview.image_size) != (PREVIEW_SIZE, PREVIEW_SIZE)
                or not preview.is_image_custom or not preview.is_icon_custom
                or min(preview.icon_size) <= 0):
            raise ValueError(f"{group.name}: Blender failed to embed a custom icon preview")
