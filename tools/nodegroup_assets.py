"""Discover source groups and reconcile their persistent asset metadata."""

import importlib
import inspect
import json
import os
import pkgutil
import tempfile
from pathlib import Path


UNCATEGORIZED = "00000000-0000-0000-0000-000000000000"


def discover_groups(package_name, base_class):
    """Find concrete groups defined in the package, excluding imported aliases.

    Import every module before returning so a broken source cannot look like a
    deleted asset. Multiple group classes in one module are supported.
    """
    package = importlib.import_module(package_name)
    modules = [package]
    module_names = sorted(
        item.name for item in pkgutil.walk_packages(
            package.__path__, package.__name__ + ".", onerror=_import_error
        )
    )
    modules.extend(importlib.import_module(name) for name in module_names)
    groups = {}
    for module in modules:
        for cls in vars(module).values():
            if (not inspect.isclass(cls) or cls is base_class
                    or not issubclass(cls, base_class)
                    or cls.__module__ != module.__name__ or inspect.isabstract(cls)):
                continue
            name = getattr(cls, "_name", None)
            if not isinstance(name, str) or not name.strip():
                raise ValueError(f"{module.__name__}.{cls.__name__} has no group name")
            previous = groups.get(name)
            if previous is not None and previous is not cls:
                raise ValueError(
                    f"Duplicate node group {name!r}: "
                    f"{previous.__module__}.{previous.__name__} and "
                    f"{cls.__module__}.{cls.__name__}"
                )
            groups[name] = cls
    return dict(sorted(groups.items(), key=lambda item: (item[0].casefold(), item[0])))


def _import_error(package_name):
    raise ImportError(f"Could not discover node groups in {package_name}")


def reconcile_assets(groups, existing, package_name="nodegroups", *, author="", tags=()):
    """Keep metadata by group name; derive source locations and new defaults.

    A renamed group also retains metadata when its module/class is unchanged.
    Existing entries without catalog_id retain their non-asset status.
    """
    if not isinstance(existing, dict) or any(not isinstance(v, dict) for v in existing.values()):
        raise ValueError("Asset manifest must map group names to metadata objects")
    assets = {}
    prefix = package_name + "."
    for name, cls in groups.items():
        module = cls.__module__
        if module == package_name:
            module = "__init__"
        elif module.startswith(prefix):
            module = module[len(prefix):]
        else:
            raise ValueError(f"Group {name!r} is outside {package_name}")
        meta = existing.get(name)
        if meta is None:
            candidates = [value for old_name, value in existing.items()
                          if old_name not in groups and value.get("module") == module
                          and value.get("class") == cls.__name__]
            if len(candidates) > 1:
                raise ValueError(f"Ambiguous previous metadata for {name!r}")
            meta = candidates[0] if candidates else {
                "catalog_id": UNCATEGORIZED,
                "description": getattr(cls, "_tree_properties", {}).get("description", ""),
                "tags": list(tags),
                "author": author,
            }
        assets[name] = {**meta, "class": cls.__name__, "module": module}
    return dict(sorted(assets.items(), key=lambda item: (item[0].casefold(), item[0])))


def read_assets(path):
    path = Path(path)
    return json.loads(path.read_text(encoding="utf-8-sig")) if path.exists() else {}


def validate_assets(assets, catalog_ids):
    """Reject malformed metadata and unresolved catalogs before building assets."""
    import uuid
    for name, meta in assets.items():
        if "catalog_id" not in meta:
            continue
        catalog_id = meta["catalog_id"]
        uuid.UUID(catalog_id)
        if catalog_id != UNCATEGORIZED and catalog_id not in catalog_ids:
            raise ValueError(f"{name}: catalog {catalog_id} is missing from the catalog file")
        if any(not isinstance(meta.get(key), str) for key in ("description", "author")):
            raise ValueError(f"{name}: asset description and author must be strings")
        tags = meta.get("tags")
        if not isinstance(tags, list) or any(not isinstance(tag, str) for tag in tags):
            raise ValueError(f"{name}: asset tags must be a list of strings")


def write_assets(path, assets):
    """Atomically replace the manifest; leave an unchanged file untouched."""
    path = Path(path)
    content = json.dumps(assets, indent=2, ensure_ascii=False) + "\n"
    if path.exists() and path.read_text(encoding="utf-8-sig") == content:
        return
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="\n",
                                         dir=path.parent, prefix=path.name + ".",
                                         suffix=".tmp", delete=False) as stream:
            temporary = Path(stream.name)
            stream.write(content)
        os.replace(temporary, path)
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
