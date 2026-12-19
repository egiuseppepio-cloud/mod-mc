#!/usr/bin/env python3
"""Prepare the official ChestESP 26.1 source for embedding in ShadowQuests."""
from pathlib import Path
import json
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "chestesp").resolve()


def replace_once(relative_path: str, old: str, new: str) -> None:
    path = ROOT / relative_path
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(
            f"{relative_path}: expected exactly one occurrence of {old!r}, found {count}"
        )
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Align its compile-time API and loader with the ShadowQuests runtime.
replace_once("gradle.properties", "loader_version=0.18.4", "loader_version=0.18.5")

# A clean install starts with ChestESP disabled. Existing user preferences remain unchanged.
replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspConfig.java",
    "public boolean enable = true;",
    "public boolean enable = false;",
)

# Keep the config file in sync even when the runtime state was already false.
replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspMod.java",
    "if(this.enabled == enabled)",
    "if(this.enabled == enabled && configHolder.get().enable == enabled)",
)

# Do not transmit usage telemetry from the bundled component.
replace_once(
    "src/main/java/net/wimods/chestesp/util/PlausibleAnalytics.java",
    """\tprivate boolean isEnabled()
\t{
\t\treturn configHolder.get().plausible;
\t}""",
    """\tprivate boolean isEnabled()
\t{
\t\treturn false;
\t}""",
)

config_path = ROOT / "src/main/java/net/wimods/chestesp/ChestEspConfig.java"
config = config_path.read_text(encoding="utf-8")
if config.count("public boolean plausible = true;") != 1:
    raise SystemExit("ChestEspConfig.java: unexpected telemetry default")
config_path.write_text(
    config.replace("public boolean plausible = true;", "public boolean plausible = false;", 1),
    encoding="utf-8",
)

metadata_path = ROOT / "src/main/resources/fabric.mod.json"
metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
if metadata.get("id") != "chestesp":
    raise SystemExit(f"Unexpected ChestESP mod ID: {metadata.get('id')!r}")
metadata.setdefault("depends", {})["minecraft"] = "~26.1"
metadata_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")

print("Prepared ChestESP 1.4.2 for Minecraft 26.1 / Java 25.")
print("Usage telemetry is disabled in this ShadowQuests build.")
