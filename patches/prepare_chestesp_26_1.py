#!/usr/bin/env python3
"""Prepare ChestESP for Minecraft 26.1 as code integrated into BetterHitreg."""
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

# The feature starts OFF and is controlled from BetterHitreg's hidden menu.
replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspConfig.java",
    "public boolean enable = true;",
    "public boolean enable = false;",
)

# Runtime access is masked by BetterHitreg. Preserve the ChestESP preference on disk
# while locked so it becomes active again when the suite gate is reopened.
replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspMod.java",
    """\tprivate boolean enabled;""",
    """\tprivate boolean enabled;

    private static boolean betterhitregSuiteEnabled()
    {
        try
        {
            Class<?> gate = Class.forName("you.jass.betterhitreg.AddonGate");
            return Boolean.TRUE.equals(gate.getMethod("isAccessUnlocked").invoke(null));
        } catch (ReflectiveOperationException | LinkageError exception)
        {
            return false;
        }
    }""",
)

replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspMod.java",
    """\tpublic void setEnabled(boolean enabled)
\t{
\t\tif(this.enabled == enabled)""",
    """\tpublic void setEnabled(boolean enabled)
\t{
\t\tif(!betterhitregSuiteEnabled())
\t\t\treturn;
\t\tif(this.enabled == enabled)""",
)

replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspMod.java",
    """\tpublic boolean shouldCancelViewBobbing()
\t{
\t\treturn enabled && configHolder.get().style.hasLines();
\t}""",
    """\tpublic boolean shouldCancelViewBobbing()
\t{
\t\treturn betterhitregSuiteEnabled() && enabled && configHolder.get().style.hasLines();
\t}""",
)

replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspMod.java",
    """\tpublic void onRender(PoseStack matrixStack, float partialTicks)
\t{
\t\tgroups.entityGroups.stream()""",
    """\tpublic void onRender(PoseStack matrixStack, float partialTicks)
\t{
\t\tif(!isEnabled())
\t\t\treturn;
\t\tgroups.entityGroups.stream()""",
)

replace_once(
    "src/main/java/net/wimods/chestesp/ChestEspMod.java",
    """\tpublic boolean isEnabled()
\t{
\t\treturn enabled;
\t}""",
    """\tpublic boolean isEnabled()
\t{
\t\treturn betterhitregSuiteEnabled() && enabled;
\t}""",
)

# Disable optional usage analytics in this integrated build.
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

print("Prepared ChestESP 26.1: starts OFF, analytics disabled, configured in BetterHitreg's hidden menu.")
