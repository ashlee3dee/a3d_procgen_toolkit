"""Shared configuration, usable in host Python and Blender without dependencies.

Select another pack with NODEPACK_CONFIG or run.py --config. Relative paths
belong to the configuration file's directory, never the process working folder.
Machine-specific executables can be supplied through BLENDER or GIFSICLE.
"""
import json
import os
import re
from pathlib import Path

DEFAULT_CONFIG = Path(__file__).resolve().parents[1] / "toolkit.json"
SCHEMA = {
    "pack": dict(name=str, prefix=str, author=str, tags=list, catalog_parent=str),
    "paths": dict.fromkeys(("source", "manifest", "catalogs", "blend", "output", "exports",
                           "libraries", "reference", "site", "images", "image_backups", "site_template"), str),
    "runtime": dict(blender=str, minimum_blender=list, nodebpy=str, gifsicle=str),
    "build": dict(compress=bool),
    "documentation": dict(exclude=list),
    "gifs": dict(lossy=int, colors=int),
}
# Older or unrelated packs can build without an icon library.
OPTIONAL_KEYS = {"paths": {"icon_manifest": str}}


class Config:
    def __init__(self, filename=None):
        self.filename = Path(filename or os.environ.get("NODEPACK_CONFIG") or DEFAULT_CONFIG).resolve()
        self.root = self.filename.parent
        self.data = json.loads(self.filename.read_text(encoding="utf-8-sig"))
        if not isinstance(self.data, dict) or type(self.data.get("schema_version")) is not int or self.data.get("schema_version") != 1:
            raise ValueError("schema_version must be 1")
        if set(self.data) != set(SCHEMA) | {"schema_version"}:
            raise ValueError("Configuration has missing or unknown sections")
        for section, defaults in SCHEMA.items():
            values = self.data[section]
            optional = OPTIONAL_KEYS.get(section, {})
            if (not isinstance(values, dict) or not set(defaults) <= set(values)
                    or set(values) - set(defaults) - set(optional)):
                raise ValueError(f"Invalid keys in configuration section {section}")
            for key, value in values.items():
                expected = defaults[key] if key in defaults else optional[key]
                if type(value) is not expected:
                    raise ValueError(f"Invalid type for {section}.{key}")
        for key, value in self.data["paths"].items():
            if not value.strip():
                raise ValueError(f"paths.{key} cannot be empty")
        for section, key in (("pack", "tags"), ("documentation", "exclude")):
            if any(not isinstance(x, str) for x in self.data[section][key]):
                raise ValueError(f"{section}.{key} must contain strings")
        version = self.data["runtime"]["minimum_blender"]
        if len(version) != 3 or any(type(x) is not int or x < 0 for x in version):
            raise ValueError("runtime.minimum_blender must contain three nonnegative integers")
        source = self.path("source")
        if not source.name.isidentifier():
            raise ValueError("paths.source must end in a Python package name")
        if not 0 <= self.data["gifs"]["lossy"] <= 200:
            raise ValueError("gifs.lossy must be between 0 and 200")
        colors = self.data["gifs"]["colors"]
        if colors != 0 and not 2 <= colors <= 256:
            raise ValueError("gifs.colors must be 0 or between 2 and 256")
        if not re.fullmatch(r"nodebpy==[0-9]+(?:\.[0-9]+)+", self.data["runtime"]["nodebpy"]):
            raise ValueError("runtime.nodebpy must be an exact pin, e.g. nodebpy==520.31.0")
        if self.path("images") == self.path("image_backups"):
            raise ValueError("Image backups must be separate from compressed images")

    def path(self, name):
        return (self.root / Path(self.data["paths"][name]).expanduser()).resolve()

    @property
    def package(self):
        return self.path("source").name

    def executable(self, name):
        value = os.environ.get(name.upper()) or self.data["runtime"][name]
        path = Path(value).expanduser()
        return str((self.root / path).resolve()) if path.is_absolute() or path.parent != Path(".") else value


CONFIG = Config()
