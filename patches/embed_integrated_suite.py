#!/usr/bin/env python3
"""Nest ShadowQuests and Freecam inside BetterHitreg; ChestESP stays nested in ShadowQuests."""
from pathlib import Path
import json
import os
import sys
import tempfile
import zipfile

if len(sys.argv) != 4:
    raise SystemExit(
        "Usage: embed_integrated_suite.py <betterhitreg.jar> <shadowquests.jar> <freecam.jar>"
    )

outer_path = Path(sys.argv[1]).resolve()
modules = [
    ("reentityoutliner", "shadowquests.jar", Path(sys.argv[2]).resolve()),
    ("freecam", "freecam.jar", Path(sys.argv[3]).resolve()),
]
nested_dir = "META-INF/jars"

with zipfile.ZipFile(outer_path, "r") as source:
    entries = [(info, source.read(info.filename)) for info in source.infolist()]
    manifest = json.loads(source.read("fabric.mod.json"))

if manifest.get("id") != "betterhitreg" or manifest.get("name") != "BetterHitreg":
    raise SystemExit(
        f"Expected visible BetterHitreg parent mod, got {manifest.get('name')!r}/{manifest.get('id')!r}"
    )

manifest.setdefault("depends", {})["java"] = ">=25"
manifest["depends"]["fabricloader"] = ">=0.18.5"
manifest["jars"] = [
    item for item in manifest.get("jars", [])
    if item.get("file") not in {
        f"{nested_dir}/shadowquests.jar",
        f"{nested_dir}/freecam.jar",
        f"{nested_dir}/chestesp.jar",
    }
]

nested_payloads = []
for expected_id, filename, path in modules:
    if not path.is_file():
        raise SystemExit(f"Missing nested module: {path}")

    nested_path = f"{nested_dir}/{filename}"
    with zipfile.ZipFile(path, "r") as nested:
        child_metadata = json.loads(nested.read("fabric.mod.json"))

    if child_metadata.get("id") != expected_id:
        raise SystemExit(
            f"{path.name}: expected mod id {expected_id!r}, got {child_metadata.get('id')!r}"
        )

    child_mc = str(child_metadata.get("depends", {}).get("minecraft", ""))
    if expected_id == "freecam":
        compatible = child_mc == ">=26.1.0 <26.2.0-0"
    else:
        compatible = child_mc.startswith(("~26.1", "26.1"))
    if not compatible:
        raise SystemExit(f"{path.name}: expected Minecraft 26.1 compatibility, got {child_mc!r}")

    child_metadata.setdefault("depends", {})["betterhitreg"] = "*"

    fd, temp_name = tempfile.mkstemp(prefix=path.stem + "-", suffix=".jar", dir=path.parent)
    os.close(fd)
    try:
        with zipfile.ZipFile(path, "r") as inp, zipfile.ZipFile(temp_name, "w") as out:
            for info in inp.infolist():
                data = inp.read(info.filename)
                if info.filename == "fabric.mod.json":
                    data = (json.dumps(child_metadata, indent=2) + "\n").encode("utf-8")
                out.writestr(info, data)
        nested_payloads.append((nested_path, Path(temp_name).read_bytes()))
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)

    manifest["jars"].append({"file": nested_path})

fd, temp_outer = tempfile.mkstemp(prefix=outer_path.stem + "-", suffix=".jar", dir=outer_path.parent)
os.close(fd)
try:
    with zipfile.ZipFile(temp_outer, "w") as out:
        for info, data in entries:
            if info.filename == "fabric.mod.json":
                data = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
            out.writestr(info, data)
        for nested_path, payload in nested_payloads:
            out.writestr(nested_path, payload, compress_type=zipfile.ZIP_DEFLATED)

    with zipfile.ZipFile(temp_outer, "r") as check:
        parent = json.loads(check.read("fabric.mod.json"))
        assert parent["name"] == "BetterHitreg"
        assert parent["id"] == "betterhitreg"
        direct_files = {item["file"] for item in parent.get("jars", [])}
        assert direct_files == {
            f"{nested_dir}/shadowquests.jar",
            f"{nested_dir}/freecam.jar",
        }, direct_files

        with zipfile.ZipFile(check.open(f"{nested_dir}/shadowquests.jar"), "r") as shadow:
            shadow_metadata = json.loads(shadow.read("fabric.mod.json"))
            assert shadow_metadata["id"] == "reentityoutliner"
            assert shadow_metadata["depends"]["betterhitreg"] == "*"
            assert {"file": f"{nested_dir}/chestesp.jar"} in shadow_metadata.get("jars", [])
            with zipfile.ZipFile(shadow.open(f"{nested_dir}/chestesp.jar"), "r") as chest:
                chest_metadata = json.loads(chest.read("fabric.mod.json"))
                assert chest_metadata["id"] == "chestesp"

        with zipfile.ZipFile(check.open(f"{nested_dir}/freecam.jar"), "r") as freecam:
            freecam_metadata = json.loads(freecam.read("fabric.mod.json"))
            assert freecam_metadata["id"] == "freecam"
            assert freecam_metadata["depends"]["betterhitreg"] == "*"

    os.replace(temp_outer, outer_path)
finally:
    if os.path.exists(temp_outer):
        os.unlink(temp_outer)

print("Verified BetterHitreg parent with nested ShadowQuests (including ChestESP) and Freecam.")
print(f"Final JAR: {outer_path} ({outer_path.stat().st_size} bytes)")
