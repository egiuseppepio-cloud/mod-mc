#!/usr/bin/env python3
"""Embed a separately identifiable ChestESP Fabric mod as a nested JAR."""
from pathlib import Path
import json
import os
import sys
import tempfile
import zipfile

if len(sys.argv) != 3:
    raise SystemExit("Usage: embed_chestesp.py <shadowquests.jar> <chestesp.jar>")

shadowquests = Path(sys.argv[1]).resolve()
chestesp = Path(sys.argv[2]).resolve()
nested_path = "META-INF/jars/chestesp.jar"

with zipfile.ZipFile(chestesp, "r") as nested:
    nested_metadata = json.loads(nested.read("fabric.mod.json"))
    if nested_metadata.get("id") != "chestesp":
        raise SystemExit("Nested JAR is not the expected ChestESP mod.")
    if nested_metadata.get("depends", {}).get("minecraft") != "~26.1":
        raise SystemExit("ChestESP metadata is not pinned to Minecraft 26.1.")

with zipfile.ZipFile(shadowquests, "r") as source:
    infos = source.infolist()
    entries = [(info, source.read(info.filename)) for info in infos]
    metadata_info = next((info for info in infos if info.filename == "fabric.mod.json"), None)
    if metadata_info is None:
        raise SystemExit("ShadowQuests JAR has no fabric.mod.json.")
    metadata = json.loads(source.read("fabric.mod.json"))

if any(info.filename == nested_path for info, _ in entries):
    raise SystemExit("ChestESP is already embedded in this JAR.")

nested_mods = metadata.setdefault("jars", [])
if not any(item.get("file") == nested_path for item in nested_mods):
    nested_mods.append({"file": nested_path})

updated_entries = []
for info, content in entries:
    if info.filename == "fabric.mod.json":
        content = (json.dumps(metadata, indent=2) + "\n").encode("utf-8")
    updated_entries.append((info, content))

fd, temp_name = tempfile.mkstemp(
    prefix=shadowquests.stem + "-", suffix=".jar", dir=shadowquests.parent
)
os.close(fd)
try:
    with zipfile.ZipFile(temp_name, "w") as output:
        for info, content in updated_entries:
            output.writestr(info, content)
        output.writestr(nested_path, chestesp.read_bytes(), compress_type=zipfile.ZIP_DEFLATED)

    with zipfile.ZipFile(temp_name, "r") as result:
        outer_metadata = json.loads(result.read("fabric.mod.json"))
        if not any(item.get("file") == nested_path for item in outer_metadata.get("jars", [])):
            raise SystemExit("Nested ChestESP entry is missing from ShadowQuests metadata.")
        with zipfile.ZipFile(result.open(nested_path), "r") as embedded:
            embedded_metadata = json.loads(embedded.read("fabric.mod.json"))
            if embedded_metadata.get("id") != "chestesp":
                raise SystemExit("Embedded ChestESP metadata verification failed.")

    os.replace(temp_name, shadowquests)
finally:
    if os.path.exists(temp_name):
        os.unlink(temp_name)

print(f"Embedded {chestesp.name} as {nested_path}.")
print("ChestESP remains separately identified by Fabric Loader.")
