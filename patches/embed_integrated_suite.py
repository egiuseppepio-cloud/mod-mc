#!/usr/bin/env python3
"""Add identifiable Fabric nested mods to the BetterHitreg parent JAR."""
from pathlib import Path
import json
import os
import sys
import tempfile
import zipfile

if len(sys.argv) < 3:
    raise SystemExit(
        "Usage: embed_integrated_suite.py <betterhitreg.jar> <shadowquests.jar> <chestesp.jar> <freecam.jar>"
    )

outer_path = Path(sys.argv[1]).resolve()
modules = [
    ("reentityoutliner", "shadowquests.jar", Path(sys.argv[2]).resolve()),
    ("chestesp", "chestesp.jar", Path(sys.argv[3]).resolve()),
    ("freecam", "freecam.jar", Path(sys.argv[4]).resolve()),
]

NESTED_DIR = "META-INF/jars"

with zipfile.ZipFile(outer_path, "r") as source:
    entries = [(info, source.read(info.filename)) for info in source.infolist()]
    manifest_raw = source.read("fabric.mod.json")

manifest = json.loads(manifest_raw)
if manifest.get("id") != "betterhitreg":
    raise SystemExit(f"Expected BetterHitreg parent mod, got {manifest.get('id')!r}")

manifest.setdefault("depends", {})["java"] = ">=25"
manifest.setdefault("depends", {})["fabricloader"] = ">=0.18.5"
manifest.setdefault("jars", [])

nested_payloads = []
for expected_id, filename, path in modules:
    if not path.is_file():
        raise SystemExit(f"Missing nested module: {path}")
    nested_path = f"{NESTED_DIR}/{filename}"

    with zipfile.ZipFile(path, "r") as nested:
        child_metadata = json.loads(nested.read("fabric.mod.json"))

    if child_metadata.get("id") != expected_id:
        raise SystemExit(
            f"{path.name}: expected mod id {expected_id!r}, got {child_metadata.get('id')!r}"
        )

    child_metadata.setdefault("depends", {})["betterhitreg"] = "*"
    if expected_id == "freecam":
        mc_req = child_metadata.get("depends", {}).get("minecraft", "")
        if not str(mc_req).startswith(("~26.1", "26.1")):
            raise SystemExit(f"Freecam Minecraft requirement is not 26.1-compatible: {mc_req!r}")

    # Update the nested manifest without unpacking or altering the component's code/license files.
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

    item = {"file": nested_path}
    if item not in manifest["jars"]:
        manifest["jars"].append(item)

fd, temp_outer = tempfile.mkstemp(
    prefix=outer_path.stem + "-", suffix=".jar", dir=outer_path.parent
)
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
        for expected_id, filename, _ in modules:
            nested_path = f"{NESTED_DIR}/{filename}"
            assert {"file": nested_path} in parent.get("jars", [])
            with zipfile.ZipFile(check.open(nested_path), "r") as nested:
                metadata = json.loads(nested.read("fabric.mod.json"))
                assert metadata.get("id") == expected_id
                assert metadata.get("depends", {}).get("betterhitreg") == "*"

    os.replace(temp_outer, outer_path)
finally:
    if os.path.exists(temp_outer):
        os.unlink(temp_outer)

print("Verified BetterHitreg with nested ShadowQuests, ChestESP and Freecam.")
print(f"Final JAR: {outer_path} ({outer_path.stat().st_size} bytes)")
