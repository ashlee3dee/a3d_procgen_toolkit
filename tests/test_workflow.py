"""Configuration and command contracts without requiring Blender."""
import copy
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from project_config import Config, DEFAULT_CONFIG
import cli
from nodegroup_assets import discover_groups, reconcile_assets, validate_assets
from nodegroup_previews import prepare_icon_previews, read_icon_previews


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "pack.json"
        self.data = json.loads(DEFAULT_CONFIG.read_text(encoding="utf-8"))

    def load(self):
        self.path.write_text(json.dumps(self.data), encoding="utf-8")
        return Config(self.path)

    def test_paths_follow_config_not_working_directory(self):
        self.data["paths"]["source"] = "src/my_pack"
        cfg = self.load()
        self.assertEqual(cfg.path("source"), (self.path.parent / "src" / "my_pack").resolve())
        self.assertEqual(cfg.package, "my_pack")

    def test_rejects_invalid_configuration(self):
        original = copy.deepcopy(self.data)
        for section, key, value in (("paths", "source", "bad-name"), ("build", "compress", 1),
                                    ("runtime", "minimum_blender", [True, 2, 0]),
                                    ("pack", "tags", [1]), ("gifs", "colors", 1)):
            with self.subTest(key=key):
                self.data = copy.deepcopy(original)
                self.data[section][key] = value
                with self.assertRaises(ValueError):
                    self.load()
        self.data = copy.deepcopy(original)
        self.data["paths"]["typo"] = "oops"
        with self.assertRaises(ValueError):
            self.load()

    def test_executable_override(self):
        cfg = self.load()
        with patch.dict(os.environ, {"BLENDER": "bin/blender"}):
            self.assertEqual(Path(cfg.executable("blender")), (self.path.parent / "bin" / "blender").resolve())


class CommandTests(unittest.TestCase):
    def invoke(self, arguments):
        with patch.dict(os.environ, {}, clear=True), patch("cli.shutil.which", return_value="blender"), patch("cli.subprocess.run") as run:
            run.return_value.returncode = 7
            self.assertEqual(cli.main(arguments), 7)
            return run.call_args.args[0], run.call_args.kwargs

    def test_factory_startup_exit_code_and_forwarding(self):
        cmd, kwargs = self.invoke(["build", "--output", "custom.blend"])
        self.assertIn("--factory-startup", cmd)
        self.assertEqual(cmd[cmd.index("--python-exit-code") + 1], "1")
        self.assertEqual(cmd[-2:], ["--output", str(Path("custom.blend").resolve())])
        self.assertEqual(kwargs["cwd"], DEFAULT_CONFIG.parent)

    def test_sync_is_explicit(self):
        cmd, _ = self.invoke(["sync"])
        self.assertEqual(cmd[-1], "--sync")

    def test_selected_config_reaches_subprocess(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp) / "pack.json"
            config.write_bytes(DEFAULT_CONFIG.read_bytes())
            with patch.dict(os.environ, {}, clear=True), patch("cli.subprocess.run") as run:
                run.return_value.returncode = 0
                self.assertEqual(cli.main(["test", "--config", str(config)]), 0)
                self.assertEqual(os.environ["NODEPACK_CONFIG"], str(config.resolve()))
                self.assertEqual(run.call_args.kwargs["cwd"], config.parent.resolve())


class ManifestTests(unittest.TestCase):
    def test_unknown_catalog_and_invalid_metadata_fail(self):
        meta = {"catalog_id": "11111111-1111-1111-1111-111111111111",
                "description": "Example", "author": "Author", "tags": ["Pack"]}
        with self.assertRaisesRegex(ValueError, "missing"):
            validate_assets({"Example": meta}, {})
        validate_assets({"Example": meta}, {meta["catalog_id"]: "Example"})
        meta["tags"] = "Pack"
        with self.assertRaisesRegex(ValueError, "tags"):
            validate_assets({"Example": meta}, {meta["catalog_id"]: "Example"})

    def test_defaults_rename_and_nonasset_metadata(self):
        group = type("Example", (), {"__module__": "my_pack.example", "_name": "New",
                                    "_tree_properties": {"description": "Example"}})
        assets = reconcile_assets({"New": group}, {}, "my_pack", author="Author", tags=["Pack"])
        self.assertEqual(assets["New"]["author"], "Author")
        self.assertEqual(assets["New"]["tags"], ["Pack"])
        previous = {"Old": {"module": "example", "class": "Example", "custom": "keep"}}
        renamed = reconcile_assets({"New": group}, previous, "my_pack")
        self.assertEqual(renamed["New"]["custom"], "keep")
        self.assertNotIn("catalog_id", renamed["New"])

    def test_discovery_rejects_duplicate_names(self):
        base = type("Base", (), {})
        package = types.ModuleType("fake_pack")
        package.__path__ = []
        package.A = type("A", (base,), {"__module__": "fake_pack", "_name": "Same"})
        package.B = type("B", (base,), {"__module__": "fake_pack", "_name": "Same"})
        with patch.dict(sys.modules, {"fake_pack": package}):
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                discover_groups("fake_pack", base)


class IconPreviewTests(unittest.TestCase):
    def test_clean_setup_generates_icons_from_tracked_sources(self):
        cfg = Config(DEFAULT_CONFIG)
        assets = json.loads(cfg.path("manifest").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as tmp:
            cfg.data["paths"]["icon_manifest"] = str(Path(tmp) / "manifest.json")
            with self.assertRaisesRegex(ValueError, "Run setup"):
                prepare_icon_previews(cfg, assets)
            previews = prepare_icon_previews(cfg, assets, generate_missing=True)
            self.assertEqual(set(previews), set(assets))
            self.assertTrue((Path(tmp) / "fonts" / "orbitron-variable.ttf").is_file())
            self.assertTrue((Path(tmp) / "index.html").is_file())
            with patch("generate_node_icons.main", side_effect=AssertionError("Existing icons overwritten")):
                self.assertEqual(prepare_icon_previews(cfg, assets, generate_missing=True), previews)

    def test_unused_icons_do_not_block_active_previews(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            (path / "active.svg").write_text(
                '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"/>',
                encoding="utf-8",
            )
            manifest = {
                "schema_version": 1,
                "palette": {"paper": "#ffffff"},
                "icons": [
                    {"node": "Unused", "module": "old", "file": "missing.svg"},
                    {"node": "Unused", "module": "old", "file": "missing.svg"},
                    {"node": "Active", "module": "active", "file": "active.svg"},
                ],
            }
            manifest_path = path / "manifest.json"
            manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
            assets = {"Active": {"module": "active", "catalog_id": "catalog"}}
            previews = read_icon_previews(manifest_path, assets)
            self.assertEqual(set(previews), {"Active"})

    def test_active_assignments_still_require_valid_icons(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "manifest.json"
            manifest = {
                "schema_version": 1,
                "palette": {"paper": "#ffffff"},
                "icons": [{"node": "Active", "module": "active", "file": "missing.svg"}],
            }
            assets = {"Active": {"module": "active", "catalog_id": "catalog"}}
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "SVG icon file missing"):
                read_icon_previews(path, assets)
            manifest["icons"][0]["module"] = "wrong"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "icon module does not match"):
                read_icon_previews(path, assets)
            manifest["icons"] = []
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Missing asset icons: Active"):
                read_icon_previews(path, assets)
