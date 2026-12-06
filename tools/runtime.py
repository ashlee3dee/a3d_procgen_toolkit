"""Install and diagnose dependencies using Blender's Python runtime."""
import argparse
import importlib.metadata
import subprocess
import sys
from pathlib import Path
import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from project_config import CONFIG


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("setup", "doctor"))
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    required = tuple(CONFIG.data["runtime"]["minimum_blender"])
    if bpy.app.version < required:
        raise RuntimeError(f"Blender {required} or newer required; found {bpy.app.version_string}")
    libraries = CONFIG.path("libraries")
    if args.command == "setup":
        libraries.mkdir(parents=True, exist_ok=True)
        subprocess.run([sys.executable, "-m", "ensurepip", "--upgrade"], check=True)
        # Pull in the "networkx" extra too: nodebpy's node-arrange layout uses it
        # for the Sugiyama auto-arrangement and otherwise falls back to a plainer
        # column layout for every generated tree.
        package, version = CONFIG.data["runtime"]["nodebpy"].split("==", 1)
        subprocess.run([sys.executable, "-m", "pip", "install", "--upgrade", "--target",
                        str(libraries), f"{package}[networkx]=={version}"], check=True)
    sys.path.insert(0, str(libraries))
    installed = importlib.metadata.version("nodebpy")
    expected = CONFIG.data["runtime"]["nodebpy"].split("==", 1)[1]
    if installed != expected:
        raise RuntimeError(f"nodebpy {expected} required; found {installed}. Run setup.")
    from nodebpy.builder import CustomGeometryGroup
    from nodegroup_assets import discover_groups, read_assets, reconcile_assets, validate_assets
    from node_reference import read_catalogs
    sys.path.insert(0, str(CONFIG.path("source").parent))
    groups = discover_groups(CONFIG.package, CustomGeometryGroup)
    if not groups:
        raise RuntimeError(f"No node groups in {CONFIG.path('source')}")
    existing = read_assets(CONFIG.path("manifest"))
    desired = reconcile_assets(groups, existing, CONFIG.package,
                               author=CONFIG.data["pack"]["author"], tags=CONFIG.data["pack"]["tags"])
    try:
        import networkx
        arrange_status = f"networkx {networkx.__version__} (Sugiyama)"
    except ImportError:
        arrange_status = "missing (falling back to simple arrangement; run setup)"
    print(f"Blender: {bpy.app.version_string}; Python: {sys.version.split()[0]}")
    print(f"nodebpy: {installed}; groups: {len(groups)}; auto-arrange: {arrange_status}")
    print(f"Configuration: {CONFIG.filename}")
    print("Manifest: synchronized" if existing == desired else "Manifest differs: run sync and review the diff")
    if not CONFIG.path("catalogs").is_file():
        raise RuntimeError(f"Catalog file missing: {CONFIG.path('catalogs')}")
    validate_assets(desired, read_catalogs(CONFIG.path("catalogs")))
    from nodegroup_previews import prepare_icon_previews
    previews = prepare_icon_previews(CONFIG, desired, generate_missing=args.command == "setup")
    print(f"Asset icons: {len(previews)} validated")


if __name__ == "__main__":
    main()
