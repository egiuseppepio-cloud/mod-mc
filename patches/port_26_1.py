#!/usr/bin/env python3
"""Apply the build-system migration for HeroBot's Fabric module on Minecraft 26.1.

The upstream checkout is modified only inside the CI runner. Every expected
replacement is checked so an upstream change cannot silently produce a
misconfigured or mislabeled JAR.
"""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "upstream").resolve()


def replace(path: str, old: str, new: str, count: int = 1) -> None:
    file = root / path
    text = file.read_text(encoding="utf-8")
    found = text.count(old)
    if found != count:
        raise SystemExit(
            f"{path}: expected {count} occurrence(s) of {old!r}, found {found}"
        )
    file.write_text(text.replace(old, new), encoding="utf-8")


# 26.1 toolchain and compatible Fabric libraries.
replace("gradle/libs.versions.toml", 'java = "21"', 'java = "25"')
replace("gradle/libs.versions.toml", 'minecraft = "1.21.11"', 'minecraft = "26.1"')
replace("gradle/libs.versions.toml", 'fabric-loader = "0.18.3"', 'fabric-loader = "0.18.4"')
replace(
    "gradle/libs.versions.toml",
    'fabric-api = "0.141.3+1.21.11"',
    'fabric-api = "0.145.1+26.1"',
)
# Modrinth's immutable version ID for Carpet 26.1.
replace("gradle/libs.versions.toml", 'carpet = "1.4.194"', 'carpet = "ygtmLbO3"')
replace(
    "gradle/libs.versions.toml",
    'carpet = { group = "maven.modrinth", name = "carpet", version.ref = "carpet" }',
    'carpet = { group = "maven.modrinth", name = "TQTTVgYE", version.ref = "carpet" }',
)
replace(
    "gradle/libs.versions.toml",
    'fabric-loom = { id = "fabric-loom", version.ref = "loom" }',
    'fabric-loom = { id = "net.fabricmc.fabric-loom", version.ref = "loom" }',
)

# Fabric's 26.1 toolchain: Gradle 9.4, Java 25 and the non-remapping Loom plugin.
replace(
    "gradle/wrapper/gradle-wrapper.properties",
    "gradle-9.2.1-bin.zip",
    "gradle-9.4.0-bin.zip",
)

# The 26.1 Loom plugin uses ordinary Gradle configurations and does not remap jars.
replace(
    "herobot-mod/build.gradle.kts",
    "    mappings(loom.officialMojangMappings())\n",
    "",
)
replace(
    "herobot-mod/build.gradle.kts",
    "    modImplementation(libs.fabric.loader)",
    "    implementation(libs.fabric.loader)",
)
replace(
    "herobot-mod/build.gradle.kts",
    "    modImplementation(libs.fabric.api)",
    "    implementation(libs.fabric.api)",
)
replace(
    "herobot-mod/build.gradle.kts",
    "    modCompileOnly(libs.carpet)",
    "    compileOnly(libs.carpet)",
)
replace(
    "herobot-mod/build.gradle.kts",
    '        archiveClassifier = "dev-shadow"\n        destinationDirectory = layout.buildDirectory.dir("devlibs")',
    '        archiveClassifier = ""',
)
replace(
    "herobot-mod/build.gradle.kts",
    "    remapJar {\n        inputFile = shadowJar.flatMap { it.archiveFile }\n    }\n",
    "",
)

# The root aggregation task must consume the now-final shaded Fabric jar.
replace(
    "build.gradle.kts",
    'tasks.named("remapJar")',
    'tasks.named("shadowJar")',
)

# Make the declared metadata match the actual compiled game and loader versions.
replace(
    "herobot-mod/src/main/resources/fabric.mod.json",
    '"fabricloader": ">=0.15.11"',
    '"fabricloader": ">=0.18.4"',
)
replace(
    "herobot-mod/src/main/resources/fabric.mod.json",
    '"minecraft": "1.21.11"',
    '"minecraft": "26.1"',
)

# Minecraft 26.1 runs on Java 25; update all common/client/optional Mixin configs.
for mixin_config in (
    "herobot-mod/src/main/resources/herobot.mixins.json",
    "herobot-mod/src/main/resources/herobot.carpet.mixins.json",
    "herobot-mod/src/client/resources/herobot.client.mixins.json",
):
    replace(mixin_config, '"compatibilityLevel": "JAVA_21"', '"compatibilityLevel": "JAVA_25"')

print(f"Applied HeroBot Fabric 26.1 build migration in {root}")
