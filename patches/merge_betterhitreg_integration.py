#!/usr/bin/env python3
"""Merge the integrated-settings and Freecam-gate Mixins into BetterHitreg."""
from pathlib import Path
import json
import os
import sys
import tempfile
import zipfile

if len(sys.argv) != 3:
    raise SystemExit("Usage: merge_betterhitreg_integration.py <BetterHitreg.jar> <integration.jar>")

parent_path = Path(sys.argv[1]).resolve()
patch_path = Path(sys.argv[2]).resolve()

with zipfile.ZipFile(parent_path, "r") as source:
    parent_entries = [(info, source.read(info.filename)) for info in source.infolist()]
    manifest = json.loads(source.read("fabric.mod.json"))

if manifest.get("id") != "betterhitreg" or manifest.get("name") != "BetterHitreg":
    raise SystemExit(f"Unexpected BetterHitreg parent metadata: {manifest.get('id')!r}/{manifest.get('name')!r}")

with zipfile.ZipFile(patch_path, "r") as patch:
    patch_entries = [(info, patch.read(info.filename)) for info in patch.infolist()
                     if not info.is_dir()
                     and info.filename != "META-INF/MANIFEST.MF"
                     and info.filename != "fabric.mod.json"]

patched_paths = {info.filename for info, _ in patch_entries}
required = {
    "you/jass/betterhitreg/AddonGate.class",
    "you/jass/betterhitreg/FreecamIntegration.class",
    "you/jass/betterhitreg/IntegratedSuiteMod.class",
    "you/jass/betterhitreg/mixin/IntegratedSuiteSettingsMixin.class",
    "you/jass/betterhitreg/mixin/ScreenAccessor.class",
    "you/jass/betterhitreg/mixin/FreecamGateMixin.class",
    "you/jass/betterhitreg/mixin/FreecamFabricMixin.class",
    "you/jass/betterhitreg/mixin/FreecamStateAccessor.class",
    "you/jass/betterhitreg/mixin/KeyMappingAccessor.class",
}
missing = required - patched_paths
if missing:
    raise SystemExit(f"Integration JAR is missing compiled classes: {sorted(missing)}")

entrypoints = manifest.setdefault("entrypoints", {})
main = entrypoints.setdefault("main", [])
if isinstance(main, dict):
    main = main.setdefault("main", [])
if "you.jass.betterhitreg.IntegratedSuiteMod" not in main:
    main.append("you.jass.betterhitreg.IntegratedSuiteMod")

manifest.setdefault("depends", {})["java"] = ">=25"
manifest.setdefault("depends", {})["mixinextras"] = ">=0.5.5"

mixin_name = "betterhitreg.mixins.json"
mixin_bytes = None
for info, data in parent_entries:
    if info.filename == mixin_name:
        mixin_bytes = data
        break
if mixin_bytes is None:
    raise SystemExit(f"BetterHitreg parent JAR has no {mixin_name}")

mixin_config = json.loads(mixin_bytes)
mixin_names = mixin_config.setdefault("mixins", [])
for name in (
    "IntegratedSuiteSettingsMixin",
    "ScreenAccessor",
    "FreecamGateMixin",
    "FreecamFabricMixin",
    "FreecamStateAccessor",
    "KeyMappingAccessor",
):
    if name not in mixin_names:
        mixin_names.append(name)

if "betterhitreg-integrated.refmap.json" in patched_paths:
    mixin_config["refmap"] = "betterhitreg-integrated.refmap.json"
mixin_bytes = (json.dumps(mixin_config, indent=2) + "\n").encode("utf-8")

fd, temp_path = tempfile.mkstemp(prefix=parent_path.stem + "-", suffix=".jar", dir=parent_path.parent)
os.close(fd)
try:
    with zipfile.ZipFile(temp_path, "w") as out:
        written = set()
        for info, data in parent_entries:
            if info.filename == "fabric.mod.json":
                data = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
            elif info.filename == mixin_name:
                data = mixin_bytes
            out.writestr(info, data)
            written.add(info.filename)

        for info, data in patch_entries:
            if info.filename in written:
                raise SystemExit(f"Refusing to overwrite an existing BetterHitreg entry: {info.filename}")
            out.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED)
            written.add(info.filename)

    with zipfile.ZipFile(temp_path, "r") as check:
        updated = json.loads(check.read("fabric.mod.json"))
        assert updated["id"] == "betterhitreg"
        assert "you.jass.betterhitreg.IntegratedSuiteMod" in updated["entrypoints"]["main"]
        configured = json.loads(check.read(mixin_name))["mixins"]
        for name in (
            "IntegratedSuiteSettingsMixin",
            "ScreenAccessor",
            "FreecamGateMixin",
            "FreecamFabricMixin",
            "FreecamStateAccessor",
            "KeyMappingAccessor",
        ):
            assert name in configured, name
        for class_name in required:
            assert class_name in check.namelist(), class_name

    os.replace(temp_path, parent_path)
finally:
    if os.path.exists(temp_path):
        os.unlink(temp_path)

print(f"Merged integrated settings and Freecam gate into {parent_path} ({parent_path.stat().st_size} bytes)")
