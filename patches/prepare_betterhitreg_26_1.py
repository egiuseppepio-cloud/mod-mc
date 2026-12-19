#!/usr/bin/env python3
"""Patch BetterHitreg master into the Minecraft 26.1 suite parent."""
from pathlib import Path
import shutil
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "betterhitreg").resolve()
RECIPE = Path(__file__).resolve().parent


def replace_once(relative_path: str, old: str, new: str) -> None:
    path = ROOT / relative_path
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(
            f"{relative_path}: expected exactly one occurrence of {old!r}, found {count}"
        )
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Build against the exact 26.1 toolchain with the Java 25 runtime.
replace_once("build.gradle", "minecraftVersion = '26.3'", "minecraftVersion = '26.1'")
replace_once("build.gradle", "loaderVersion = '0.19.3'", "loaderVersion = '0.18.5'")
replace_once("build.gradle", "fabricVersion = 'auto'", "fabricVersion = '0.145.1+26.1'")

# Add two persisted BetterHitreg switches. BOTH are required to unlock any nested module.
replace_once(
    "src/main/java/you/jass/betterhitreg/settings/Toggle.java",
    "import you.jass.betterhitreg.utility.MultiVersion;",
    "import you.jass.betterhitreg.AddonGate;\nimport you.jass.betterhitreg.utility.MultiVersion;",
)
replace_once(
    "src/main/java/you/jass/betterhitreg/settings/Toggle.java",
    '    TOGGLE("toggle", "custom hitreg", true),',
    '''    TOGGLE("toggle", "custom hitreg", true),
    INTEGRATED_TOOLS("integratedTools", "integrated tools", false),
    CONFIRM_SERVER_PERMISSION("confirmServerPermission", "confirm server permission", false),''',
)
replace_once(
    "src/main/java/you/jass/betterhitreg/settings/Toggle.java",
    "        boolean value = Settings.toggle(key);",
    """        boolean value = Settings.toggle(key);
        if (this == INTEGRATED_TOOLS || this == CONFIRM_SERVER_PERMISSION) {
            AddonGate.onSettingsChanged();
        }""",
)

# Add two visible checkboxes at the bottom of BetterHitreg's settings screen.
replace_once(
    "src/main/java/you/jass/betterhitreg/ui/UIScreen.java",
    "        int panelHeight = 260;",
    "        int panelHeight = 340;",
)
replace_once(
    "src/main/java/you/jass/betterhitreg/ui/UIScreen.java",
    '''                v -> {Commands.setSetting(Setting.GRID_SIZE, v);}
        ));
    }''',
    '''                v -> {Commands.setSetting(Setting.GRID_SIZE, v);}
        ));

        widgets.add(new UILabel(
                panelWidthCenter - column1Start,
                panelHeightCenter + 126,
                font, "Integrated Add-ons",
                category, false, false
        ));

        widgets.add(new UICheckbox(
                panelWidthCenter - column1Start,
                panelHeightCenter + 144,
                10, horizontalGap,
                font, "Enable Integrated Suite",
                checkbox, true,
                Toggle.INTEGRATED_TOOLS.toggled(),
                checked -> Toggle.INTEGRATED_TOOLS.toggle()
        ));

        widgets.add(new UICheckbox(
                panelWidthCenter - column1Start,
                panelHeightCenter + 160,
                10, horizontalGap,
                font, "Confirm Server Permission",
                checkbox, true,
                Toggle.CONFIRM_SERVER_PERMISSION.toggled(),
                checked -> Toggle.CONFIRM_SERVER_PERMISSION.toggle()
        ));
    }''',
)

# Ensure the add-on gate is initialized after BetterHitreg settings are loaded,
# and continuously enforce emergency shutdown if either checkbox is switched off.
replace_once(
    "src/main/java/you/jass/betterhitreg/BetterHitreg.java",
    "        Settings.initialize();\n        Style.updateAll();",
    "        Settings.initialize();\n        AddonGate.initialize();\n        Style.updateAll();",
)
replace_once(
    "src/main/java/you/jass/betterhitreg/BetterHitreg.java",
    "        ClientTickEvents.START_CLIENT_TICK.register(client -> tick());",
    "        ClientTickEvents.START_CLIENT_TICK.register(client -> tick());\n        ClientTickEvents.END_CLIENT_TICK.register(client -> AddonGate.enforce());",
)

# Add the gate controller to BetterHitreg's source set.
target = ROOT / "src/main/java/you/jass/betterhitreg/AddonGate.java"
target.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(RECIPE / "betterhitreg" / "AddonGate.java", target)

print("Prepared BetterHitreg as the Minecraft 26.1 / Java 25 suite parent.")
print("Integrated modules require BOTH BetterHitreg switches to be ON.")
