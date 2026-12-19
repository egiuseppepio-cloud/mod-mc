#!/usr/bin/env python3
"""Prepare ChestESP for Minecraft 26.1 and gate it through BetterHitreg."""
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


replace_once("gradle.properties", "loader_version=0.18.4", "loader_version=0.18.5")

# Start OFF on a fresh install.
replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspConfig.java",
    "public boolean enable = true;",
    "public boolean enable = false;",
)

# The parent may turn this mod on only after BOTH BetterHitreg switches are enabled.
replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspMod.java",
    "if(this.enabled == enabled)",
    """if(enabled && !isIntegratedSuiteEnabled())
            return;
        if(this.enabled == enabled && configHolder.get().enable == enabled)""",
)

replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspMod.java",
    """\tpublic void onUpdate()
\t{
\t\tsetEnabled(configHolder.get().enable);""",
    """\tpublic void onUpdate()
\t{
\t\tif(!isIntegratedSuiteEnabled())
\t\t{
\t\t\tsetEnabled(false);
\t\t\treturn;
\t\t}
\t\tsetEnabled(configHolder.get().enable);""",
)

replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspMod.java",
    """\tpublic static ChestEspMod getInstance()
\t{""",
    """\tprivate static boolean isIntegratedSuiteEnabled()
\t{
\t\ttry
\t\t{
\t\t\tClass<?> gate = Class.forName("you.jass.betterhitreg.AddonGate");
\t\t\treturn Boolean.TRUE.equals(gate.getMethod("isEnabled").invoke(null));
\t\t}catch(ReflectiveOperationException | LinkageError exception)
\t\t{
\t\t\treturn false;
\t\t}
\t}

\tpublic static void emergencyDisable()
\t{
\t\tChestEspMod instance = getInstance();
\t\tif(instance != null)
\t\t\tinstance.setEnabled(false);
\t}

\tpublic static ChestEspMod getInstance()
\t{""",
)

# Disable optional usage analytics in this bundled build.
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

print("Prepared ChestESP for Minecraft 26.1 / Java 25.")
print("ChestESP starts OFF, requires both BetterHitreg switches, and telemetry is disabled.")
