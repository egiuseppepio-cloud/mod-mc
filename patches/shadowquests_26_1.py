#!/usr/bin/env python3
"""Prepare the upstream Re:Entity Outliner source as ShadowQuests for MC 26.1.

The upstream checkout is modified only on the GitHub Actions runner. Every
replacement is asserted so an upstream change cannot silently create a
mislabelled or incorrectly targeted build.
"""
from pathlib import Path
import shutil
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream").resolve()
RECIPE = Path(__file__).resolve().parent
JAVA_TARGET = Path("common/src/main/java/net/reentityoutliner/config")


def replace_once(relative_path: str, old: str, new: str) -> None:
    path = ROOT / relative_path
    content = path.read_text(encoding="utf-8")
    count = content.count(old)
    if count != 1:
        raise SystemExit(
            f"{relative_path}: expected exactly one occurrence of {old!r}, found {count}"
        )
    path.write_text(content.replace(old, new, 1), encoding="utf-8")


# Exact Minecraft 26.1 toolchain (not 26.1.1).
replace_once("gradle.properties", "minecraft_version=26.1.1", "minecraft_version=26.1")
replace_once("gradle.properties", "minecraft_version_range=[26, 26.2)", "minecraft_version_range=[26.1, 26.2)")
replace_once("gradle.properties", "fabric_version=0.145.4+26.1.2", "fabric_version=0.145.1+26.1")
replace_once("gradle.properties", "fabric_loader_version=0.18.4", "fabric_loader_version=0.18.5")
replace_once("gradle.properties", "neo_form_version=26.1.2-1", "neo_form_version=26.1-1")

# Rebrand without changing the technical mod ID, config file, mixin names or
# package names: this preserves compatibility with existing Re:Entity settings.
replace_once("gradle.properties", "mod_name=ReEntityOutliner", "mod_name=ShadowQuests")
replace_once("gradle.properties", "mod_author=SioGabx", "mod_author=egiuseppepio-cloud")
replace_once("gradle.properties", "credits=adamviola", "credits=SioGabx / adamviola")
replace_once(
    "gradle.properties",
    "description=Allows you to select entity types to outline, making them visible through all obstructions within render distance.",
    "description=Highlights selected mobs through obstacles so nearby threats are easier to spot.",
)
replace_once(
    "gradle.properties",
    "homepage=https://legacy.curseforge.com/minecraft/mc-mods/re-entity-outliner",
    "homepage=https://github.com/egiuseppepio-cloud/mod-mc/tree/shadowquests-26.1",
)
replace_once(
    "gradle.properties",
    "sources=https://github.com/SioGabx/ReEntityOutliner",
    "sources=https://github.com/egiuseppepio-cloud/mod-mc/tree/shadowquests-26.1",
)
replace_once(
    "gradle.properties",
    "issues_page=https://github.com/SioGabx/ReEntityOutliner/issues",
    "issues_page=https://github.com/egiuseppepio-cloud/mod-mc/issues",
)

# Fabric's 26.1 setup uses Gradle 9.4 and Java 25.
replace_once(
    "gradle/wrapper/gradle-wrapper.properties",
    "gradle-9.3.0-bin.zip",
    "gradle-9.4.0-bin.zip",
)
replace_once("settings.gradle", "rootProject.name = 'ReEntityOutliner'", "rootProject.name = 'ShadowQuests'")

# Keep the original mod ID but brand log output and the in-game category title.
replace_once(
    "common/src/main/java/net/reentityoutliner/Constants.java",
    'public static final String MOD_NAME = "Re:EntityOutliner";',
    'public static final String MOD_NAME = "ShadowQuests";',
)
replace_once(
    "common/src/main/resources/assets/reentityoutliner/lang/en_us.json",
    '"key.category.re-entity-outliner.title": "Re:Entity Outliner",',
    '"key.category.re-entity-outliner.title": "ShadowQuests",',
)

# Keep the entire mod UI in English, even when Minecraft's locale is fr_fr.
english_language = ROOT / "common/src/main/resources/assets/reentityoutliner/lang/en_us.json"
french_language = ROOT / "common/src/main/resources/assets/reentityoutliner/lang/fr_fr.json"
if french_language.is_file():
    french_language.write_text(english_language.read_text(encoding="utf-8"), encoding="utf-8")

# Hide EntityType.PLAYER from the normal entity list, including an empty search.
replace_once(
    "common/src/main/java/net/reentityoutliner/util/EntitySearcher.java",
    """        if (query.isEmpty()) {
            return new ArrayList<>(allEntities);
        }""",
    """        if (query.isEmpty()) {
            List<EntityType<?>> visibleEntities = new ArrayList<>();
            for (EntityType<?> entityType : allEntities) {
                if (entityType != EntityType.PLAYER) {
                    visibleEntities.add(entityType);
                }
            }
            return visibleEntities;
        }""",
)
replace_once(
    "common/src/main/java/net/reentityoutliner/util/EntitySearcher.java",
    """        for (EntityType<?> entityType : allEntities) {
            boolean matchesAllTokens = true;""",
    """        for (EntityType<?> entityType : allEntities) {
            if (entityType == EntityType.PLAYER) {
                continue;
            }
            boolean matchesAllTokens = true;""",
)

# Player ESP uses its own per-entity setting and is independent of mob outlines.\n# Player ESP has its own setting and does not depend on the global mob-outline switch.
replace_once(
    "common/src/main/java/net/reentityoutliner/config/ConfigManager.java",
    """    public static void setOutliningEntities(boolean value) {
        outliningEntities = value;""",
    """    public static void setOutliningEntities(boolean value) {
        if (!isBetterHitregSuiteUnlocked()) return;
        outliningEntities = value;""",
)

replace_once(
    "common/src/main/java/net/reentityoutliner/config/ConfigManager.java",
    "    public static Path ConfigPath = null;",
    """    public static boolean isBetterHitregSuiteUnlocked() {
        try {
            Class<?> gate = Class.forName("you.jass.betterhitreg.AddonGate");
            return Boolean.TRUE.equals(gate.getMethod("isAccessUnlocked").invoke(null));
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    public static boolean shouldOutlineEntityType(EntityType<?> entityType) {
        if (!isBetterHitregSuiteUnlocked()) return false;
        EntityTypesProperties settings = getOrCreateEntityProperties(entityType);
        if (settings == null || !settings.outlined) return false;
        return entityType == EntityType.PLAYER || outliningEntities;
    }

    public static Path ConfigPath = null;""",
)

replace_once(
    "common/src/main/java/net/reentityoutliner/mixin/MixinEntity.java",
    "if (isOutliningEntities()) {",
    "if (ConfigManager.shouldOutlineEntityType(this.getType())) {",
)

replace_once(
    "common/src/main/java/net/reentityoutliner/mixin/MixinMinecraft.java",
    "if (isOutliningEntities()){",
    "if (ConfigManager.shouldOutlineEntityType(entity.getType())){",
)

replace_once(
    "fabric/src/main/java/net/reentityoutliner/ReEntityOutliner.java",
    """        while (OUTLINE_BIND.consumeClick()) {
            setOutliningEntities(!isOutliningEntities());
        }

        while (CONFIG_BIND.consumeClick()) {
            client.setScreen(new ConfigScreen(null));
        }""",
    """        while (OUTLINE_BIND.consumeClick()) {
            if (ShadowQuestsGate.isSuiteEnabled()) {
                setOutliningEntities(!isOutliningEntities());
            }
        }

        while (CONFIG_BIND.consumeClick()) {
            if (ShadowQuestsGate.isSuiteEnabled()) {
                client.setScreen(new ConfigScreen(null));
            }
        }""",
)

    """    public static boolean shouldOutlineEntityType(EntityType<?> entityType) {
        EntityTypesProperties settings = getOrCreateEntityProperties(entityType);
        if (settings == null || !settings.outlined) {
            return false;
        }
        // Player ESP is independent; regular entity outlines still use the master switch.
        return entityType == EntityType.PLAYER || outliningEntities;
    }

    public static Path ConfigPath = null;""",
)
replace_once(
    "common/src/main/java/net/reentityoutliner/mixin/MixinEntity.java",
    "if (isOutliningEntities()) {",
    "if (ConfigManager.shouldOutlineEntityType(this.getType())) {",
)
replace_once(
    "common/src/main/java/net/reentityoutliner/mixin/MixinMinecraft.java",
    "if (isOutliningEntities()){",
    "if (ConfigManager.shouldOutlineEntityType(entity.getType())){",
)

# Add the two new screens to the common source set.
destination = ROOT / JAVA_TARGET
destination.mkdir(parents=True, exist_ok=True)
for source_name in ("ShadowQuestsGate.java", "ShadowQuestsPlayersScreen.java", "ChestEspBridge.java", "FreecamBridge.java"):
    source = RECIPE / "shadowquests" / source_name
    if not source.is_file():
        raise SystemExit(f"Missing source addition: {source}")
    shutil.copy2(source, destination / source_name)

print("Prepared ShadowQuests for Minecraft 26.1 (Fabric)")
print("Minecraft: 26.1 | Fabric API: 0.145.1+26.1 | Loader: 0.18.5 | Java: 25")
print("Player entities are hidden from the normal selector and require the password gate.")
    """    public static boolean shouldOutlineEntityType(EntityType<?> entityType) {
        EntityTypesProperties settings = getOrCreateEntityProperties(entityType);
        if (settings == null || !settings.outlined) {
            return false;
        }
        // Player ESP is independent; regular entity outlines still use the master switch.
        return entityType == EntityType.PLAYER || outliningEntities;
    }

    public static Path ConfigPath = null;""",
)
replace_once(
    "common/src/main/java/net/reentityoutliner/mixin/MixinEntity.java",
    "if (isOutliningEntities()) {",
    "if (ConfigManager.shouldOutlineEntityType(this.getType())) {",
)
replace_once(
    "common/src/main/java/net/reentityoutliner/mixin/MixinMinecraft.java",
    "if (isOutliningEntities()){",
    "if (ConfigManager.shouldOutlineEntityType(entity.getType())){",
)

# Add the two new screens to the common source set.
destination = ROOT / JAVA_TARGET
destination.mkdir(parents=True, exist_ok=True)
for source_name in ("ShadowQuestsGate.java", "ShadowQuestsPlayersScreen.java", "ChestEspBridge.java", "FreecamBridge.java"):
    source = RECIPE / "shadowquests" / source_name
    if not source.is_file():
        raise SystemExit(f"Missing source addition: {source}")
    shutil.copy2(source, destination / source_name)

print("Prepared ShadowQuests for Minecraft 26.1 (Fabric)")
print("Minecraft: 26.1 | Fabric API: 0.145.1+26.1 | Loader: 0.18.5 | Java: 25")
print("Player entities are hidden from the normal selector and require the password gate.")
