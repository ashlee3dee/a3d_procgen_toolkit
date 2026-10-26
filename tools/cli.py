"""Portable commands for source-driven node packs."""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
COMMANDS = {
    "config": "validate and display configuration",
    "doctor": "check Blender, dependencies, source imports, and manifest",
    "setup": "install the configured nodebpy into Blender's local library",
    "build": "build synchronized sources (options: --output FILE)",
    "sync": "explicitly reconcile assets.json with source discovery",
    "export": "export to an empty directory (--output DIR, --keep-positions, --keep-reroutes)",
    "pull": "write the reference from Blender (--output FILE, --prefix TEXT)",
    "push": "apply reference descriptions (--dry-run, --only-empty, --save)",
    "diff": "compare group names (--new FILE, --old FILE, --prefix TEXT)",
    "site": "generate the configured static reference site",
    "gifs": "compress GIFs (--lossy 0-200, --colors 2-256)",
    "test": "run the standard-library unit tests (-v for details)",
}


def absolute_file_options(arguments):
    """Resolve explicit file options before changing the child's cwd."""
    result = []
    file_options = {"--output", "--reference", "--catalogs", "--old", "--new"}
    pending = False
    for argument in arguments:
        if pending:
            result.append(str(Path(argument).expanduser().resolve()))
            pending = False
        elif argument in file_options:
            result.append(argument)
            pending = True
        elif "=" in argument and argument.split("=", 1)[0] in file_options:
            name, value = argument.split("=", 1)
            result.append(name + "=" + str(Path(value).expanduser().resolve()))
        else:
            result.append(argument)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", help="pack JSON file (also NODEPACK_CONFIG)")
    sub = parser.add_subparsers(dest="command", required=True)
    for name, description in COMMANDS.items():
        p = sub.add_parser(name, help=description, description=description)
        p.add_argument("--config", default=argparse.SUPPRESS, help="pack JSON file")
        if name in ("doctor", "setup", "build", "sync", "export", "pull", "push", "diff"):
            p.add_argument("--blender", help="Blender executable")
        if name in ("export", "pull", "push", "diff"):
            p.add_argument("--blend", help="input .blend")
    args, extra = parser.parse_known_args(argv)
    extra = absolute_file_options(extra)
    if args.config:
        os.environ["NODEPACK_CONFIG"] = str(Path(args.config).resolve())
    try:
        from project_config import Config
        cfg = Config()
        os.environ["NODEPACK_CONFIG"] = str(cfg.filename)
        if args.command == "config":
            if extra:
                parser.error("config does not take additional options")
            import json
            print(json.dumps(cfg.data, indent=2))
            print(f"Configuration: {cfg.filename}\nPath root: {cfg.root}")
            return 0
        if args.command == "test":
            cmd = [sys.executable, "-m", "unittest", "discover", "-s", TOOLS.parent / "tests", *extra]
        elif args.command in ("site", "gifs"):
            script = "build_site.py" if args.command == "site" else "compress_gifs.py"
            cmd = [sys.executable, TOOLS / script, *extra]
        else:
            blender = shutil.which(args.blender or cfg.executable("blender"))
            if not blender:
                raise ValueError("Blender not found. Use --blender, BLENDER, or runtime.blender.")
            script = {"doctor": "runtime.py", "setup": "runtime.py", "build": "build_nodegroups.py",
                      "sync": "build_nodegroups.py", "export": "export_nodegroups.py",
                      "pull": "node_to_markdown.py", "push": "markdown_to_node.py",
                      "diff": "diff_nodegroups.py"}[args.command]
            cmd = [blender, "--factory-startup", "-b", "--python-exit-code", "1"]
            if args.command in ("export", "pull", "push", "diff"):
                blend = args.blend or os.environ.get("NODEPACK_BLEND") or os.environ.get("A3D_BLEND") or cfg.path("blend")
                blend = Path(blend).expanduser().resolve()
                if args.command != "diff":
                    if not blend.is_file():
                        raise ValueError(f"Blend file not found: {blend}")
                    cmd.append(blend)
                else:
                    has_new = any(x == "--new" or x.startswith("--new=") for x in extra)
                    has_old = any(x == "--old" or x.startswith("--old=") for x in extra)
                    if not has_new:
                        extra = ["--new", str(blend), *extra]
                    elif args.blend and not has_old:
                        extra = ["--old", str(blend), *extra]
            flags = [args.command] if args.command in ("doctor", "setup") else []
            if args.command == "sync":
                flags = ["--sync"]
            cmd += ["--python", TOOLS / script, "--", *flags, *extra]
        print("+ " + subprocess.list2cmdline([str(x) for x in cmd]), flush=True)
        return subprocess.run([str(x) for x in cmd], cwd=cfg.root).returncode
    except (ValueError, OSError) as error:
        parser.exit(1, f"error: {error}\n")
