#!/usr/bin/env python3
"""Flatten ShadowQuests, ChestESP and Freecam code into one BetterHitreg Fabric mod.

No child fabric.mod.json or META-INF/jars entries are retained. Fabric API modules
are supplied by BetterHitreg's existing fabric-api dependency. Cloth Config is
flattened for the integrated configuration screens. MixinExtras is supplied as an
external Fabric dependency and must not be flattened a second time.
"""
from __future__ import annotations

from pathlib import Path, PurePosixPath
import io
import json
import os
import re
import sys
import tempfile
import zipfile

if len(sys.argv) != 5:
    raise SystemExit(
        "Usage: flatten_integrated_features.py "
        "<betterhitreg.jar> <shadowquests.jar> <chestesp.jar> <freecam.jar>"
    )

parent_path, shadow_path, chest_path, freecam_path = map(
    lambda value: Path(value).resolve(), sys.argv[1:]
)

SKIP_MOD_IDS = {
    "modmenu",
    "fabric-api",
    "fabric-api-base",
    "fabric-key-binding-api-v1",
    "fabric-key-mapping-api-v1",
    "fabric-lifecycle-events-v1",
    "fabric-resource-loader-v1",
    "fabric-screen-api-v1",
    "fabric-registry-sync-v0",
    "mixinextras",
}
TOP_LEVEL_FEATURES = {
    "reentityoutliner": {"main"},
    "chestesp": {"main"},
    "freecam": {"client"},
}
EXPECTED_MIXINS = {
    "betterhitreg.mixins.json",
    "reentityoutliner.mixins.json",
    "reentityoutliner.fabric.mixins.json",
    "chestesp.mixins.json",
    "freecam-common.mixins.json",
    "freecam-fabric.mixins.json",
}
MINECRAFT_VERSION = (26, 1)


def fail(message: str) -> None:
    raise SystemExit(message)


def parse_metadata(archive: zipfile.ZipFile, origin: str) -> dict:
    try:
        return json.loads(archive.read("fabric.mod.json"))
    except KeyError:
        return {}


def version_tuple(value: str) -> tuple[int, ...]:
    return tuple(int(part) for part in re.findall(r"\d+", value))


def condition_matches(expression: str) -> bool:
    match = re.fullmatch(r"\s*(>=|<=|>|<|==|=)\s*([0-9]+(?:\.[0-9]+)*)\s*", expression)
    if not match:
        fail(f"Unsupported access-widener preprocessor condition: {expression!r}")
    operator, version_text = match.groups()
    target = version_tuple(version_text)
    length = max(len(MINECRAFT_VERSION), len(target))
    left = MINECRAFT_VERSION + (0,) * (length - len(MINECRAFT_VERSION))
    right = target + (0,) * (length - len(target))
    if operator in ("=", "=="):
        return left == right
    if operator == ">=":
        return left >= right
    if operator == "<=":
        return left <= right
    if operator == ">":
        return left > right
    return left < right


def access_widener_directives(metadata: dict, archive: zipfile.ZipFile, origin: str) -> list[str]:
    path = metadata.get("accessWidener")
    if not path:
        return []
    try:
        raw = archive.read(path).decode("utf-8")
    except KeyError:
        fail(f"{origin}: metadata references missing access widener {path!r}")

    lines = raw.splitlines()
    header_index = next((i for i, line in enumerate(lines) if line.strip()), None)
    if header_index is None:
        fail(f"{origin}: empty access widener {path!r}")
    header = " ".join(lines[header_index].split())
    header_parts = header.split()
    if len(header_parts) < 3 or header_parts[-1] != "official":
        fail(f"{origin}: expected official namespace in access widener header, got {header!r}")
    if header_parts[0] not in {"accessWidener", "classTweaker"}:
        fail(f"{origin}: unknown access widener format {header!r}")

    directives: list[str] = []
    enabled = True
    for line in lines[header_index + 1:]:
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("#? if "):
            enabled = condition_matches(stripped[len("#? if "):])
            continue
        if stripped.startswith("#"):
            continue
        if enabled:
            directives.append(" ".join(stripped.split()))
    return directives


def iter_entrypoint_values(value):
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def entrypoint_class(value) -> str | None:
    if isinstance(value, str):
        return value.split("::", 1)[0].replace(".", "/") + ".class"
    if isinstance(value, dict):
        target = value.get("value")
        if isinstance(target, str):
            return target.split("::", 1)[0].replace(".", "/") + ".class"
    return None


def is_license_file(path: str) -> bool:
    base = PurePosixPath(path).name.lower()
    return (
        "license" in base
        or "licence" in base
        or base.startswith("copying")
        or base.startswith("notice")
    )


def safe_component(value: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "-", value).strip("-") or "library"


if not parent_path.is_file():
    fail(f"Missing BetterHitreg parent JAR: {parent_path}")
for candidate in (shadow_path, chest_path, freecam_path):
    if not candidate.is_file():
        fail(f"Missing integrated feature JAR: {candidate}")

with zipfile.ZipFile(parent_path, "r") as parent_archive:
    parent_entries = [
        (info, parent_archive.read(info.filename))
        for info in parent_archive.infolist()
        if not info.is_dir()
    ]
    try:
        parent_metadata = json.loads(parent_archive.read("fabric.mod.json"))
    except KeyError:
        fail("BetterHitreg parent JAR has no fabric.mod.json")
    try:
        parent_aw = parent_archive.read("unobfuscated.classtweaker").decode("utf-8")
    except KeyError:
        fail("BetterHitreg parent JAR has no unobfuscated.classtweaker")

if parent_metadata.get("id") != "betterhitreg" or parent_metadata.get("name") != "BetterHitreg":
    fail(
        "Expected BetterHitreg as the sole parent mod, got "
        f"{parent_metadata.get('name')!r}/{parent_metadata.get('id')!r}"
    )

parent_names = {info.filename for info, _ in parent_entries}
parent_file_data = {info.filename: data for info, data in parent_entries}
forbidden_parent_paths = {
    name for name in parent_names
    if name.startswith("META-INF/jars/") or name.endswith(".jar") and name != parent_path.name
}
if forbidden_parent_paths:
    fail(f"Unexpected pre-existing nested JAR content in BetterHitreg: {sorted(forbidden_parent_paths)}")

parent_aw_lines = parent_aw.splitlines()
if not parent_aw_lines or " ".join(parent_aw_lines[0].split()) != "classTweaker v2 official":
    fail("BetterHitreg access widener must be 'classTweaker v2 official'")

merged_files: dict[str, bytes] = {}
merged_origins: dict[str, str] = {}
merged_aw: list[str] = []
licenses: set[str] = set()
feature_versions: dict[str, str] = {}
feature_ids_seen: set[str] = set()
excluded_entrypoint_classes: set[str] = set()
all_mixins: list[object] = []
required_external_mods: set[str] = set()


def add_file(path: str, data: bytes, origin: str) -> None:
    normalized = str(PurePosixPath(path))
    if normalized.startswith("../") or normalized.startswith("/"):
        fail(f"Refusing unsafe archive path {path!r} from {origin}")
    if normalized in parent_file_data:
        previous_parent = parent_file_data[normalized]
        if previous_parent == data:
            return
        if normalized.startswith("META-INF/services/"):
            old_lines = previous_parent.decode("utf-8", errors="replace").splitlines()
            new_lines = data.decode("utf-8", errors="replace").splitlines()
            combined = list(dict.fromkeys(
                line.strip() for line in old_lines + new_lines if line.strip()
            ))
            merged_files[normalized] = ("\n".join(combined) + "\n").encode("utf-8")
            return
        fail(
            f"Conflicting flattened file {normalized!r}: "
            f"BetterHitreg parent differs from {origin}"
        )
    if normalized in merged_files:
        previous = merged_files[normalized]
        if previous == data:
            return
        if normalized.startswith("META-INF/services/"):
            old_lines = previous.decode("utf-8", errors="replace").splitlines()
            new_lines = data.decode("utf-8", errors="replace").splitlines()
            combined = list(dict.fromkeys(
                line.strip() for line in old_lines + new_lines if line.strip()
            ))
            merged_files[normalized] = ("\n".join(combined) + "\n").encode("utf-8")
            return
        fail(
            f"Conflicting flattened file {normalized!r}: "
            f"{merged_origins[normalized]} differs from {origin}"
        )
    merged_files[normalized] = data
    merged_origins[normalized] = origin


def add_licenses(archive: zipfile.ZipFile, mod_id: str, origin: str) -> None:
    for info in archive.infolist():
        if info.is_dir() or not is_license_file(info.filename):
            continue
        basename = PurePosixPath(info.filename).name
        destination = f"META-INF/licenses/{safe_component(mod_id)}/{basename}"
        add_file(destination, archive.read(info.filename), f"{origin}:{info.filename}")


def process_archive(payload: bytes, origin: str, fallback_id: str | None = None) -> None:
    try:
        archive = zipfile.ZipFile(io.BytesIO(payload), "r")
    except zipfile.BadZipFile:
        fail(f"Invalid nested archive from {origin}")

    with archive:
        metadata = parse_metadata(archive, origin)
        mod_id = metadata.get("id") or fallback_id or safe_component(PurePosixPath(origin).stem)

        if mod_id == "mixinextras":
            required_external_mods.add(mod_id)
            print(
                f"Skipping bundled MixinExtras from {origin}; it must be provided once "
                "by the user's Fabric profile."
            )
            return

        if mod_id in SKIP_MOD_IDS or mod_id.startswith("fabric-"):
            print(f"Skipping {mod_id} from {origin}; supplied by BetterHitreg's Fabric API dependency.")
            return

        if metadata:
            feature_versions.setdefault(mod_id, str(metadata.get("version", "unknown")))
            if mod_id in TOP_LEVEL_FEATURES:
                feature_ids_seen.add(mod_id)

            raw_license = metadata.get("license")
            if isinstance(raw_license, str):
                licenses.add(raw_license)
            elif isinstance(raw_license, list):
                licenses.update(str(item) for item in raw_license if item)

            for group, values in (metadata.get("entrypoints") or {}).items():
                allowed_groups = TOP_LEVEL_FEATURES.get(mod_id, set())
                if group in allowed_groups:
                    for value in iter_entrypoint_values(values):
                        entrypoints = parent_metadata.setdefault("entrypoints", {})
                        target = entrypoints.setdefault(group, [])
                        if not isinstance(target, list):
                            target = [target]
                            entrypoints[group] = target
                        if value not in target:
                            target.append(value)
                else:
                    for value in iter_entrypoint_values(values):
                        class_path = entrypoint_class(value)
                        if class_path:
                            excluded_entrypoint_classes.add(class_path)

            for mixin in iter_entrypoint_values(metadata.get("mixins")):
                if mixin not in all_mixins:
                    all_mixins.append(mixin)

            merged_aw.extend(access_widener_directives(metadata, archive, origin))
        add_licenses(archive, mod_id, origin)

        nested_paths = {
            item.get("file")
            for item in metadata.get("jars", [])
            if isinstance(item, dict) and isinstance(item.get("file"), str)
        }

        for nested_path in sorted(nested_paths):
            try:
                nested_payload = archive.read(nested_path)
            except KeyError:
                fail(f"{origin}: metadata references missing nested JAR {nested_path!r}")
            nested_stem = PurePosixPath(nested_path).stem
            process_archive(
                nested_payload,
                f"{origin}!/{nested_path}",
                fallback_id=safe_component(nested_stem),
            )

        aw_path = metadata.get("accessWidener")
        child_icon = metadata.get("icon")
        for info in archive.infolist():
            name = info.filename
            if info.is_dir():
                continue
            if name == "fabric.mod.json" or name in nested_paths:
                continue
            # The resulting JAR has one BetterHitreg identity and icon; child mod icons are unused.
            if child_icon and name == child_icon:
                continue
            if name == aw_path:
                continue
            if name == "META-INF/MANIFEST.MF" or name.startswith("META-INF/jars/"):
                continue
            upper_name = name.upper()
            if upper_name.endswith((".SF", ".RSA", ".DSA", ".EC")):
                continue
            if is_license_file(name):
                continue
            if name.endswith(".jar"):
                fail(f"Unlisted nested JAR file found in {origin}: {name}")
            if name.endswith(".class") and name in excluded_entrypoint_classes:
                continue
            add_file(name, archive.read(name), f"{origin}:{name}")


for path, feature_id in (
    (shadow_path, "reentityoutliner"),
    (chest_path, "chestesp"),
    (freecam_path, "freecam"),
):
    with zipfile.ZipFile(path, "r") as check:
        metadata = parse_metadata(check, str(path))
        actual_id = metadata.get("id")
        if actual_id != feature_id:
            fail(f"{path.name}: expected {feature_id!r}, got {actual_id!r}")
    process_archive(path.read_bytes(), str(path), fallback_id=feature_id)

missing_ids = {"reentityoutliner", "chestesp", "freecam"} - feature_ids_seen
if missing_ids:
    fail(f"Did not flatten all required integrated features: {sorted(missing_ids)}")

if "mixinextras" not in required_external_mods:
    fail("Integrated feature JARs did not provide the expected external MixinExtras dependency.")

dependencies = parent_metadata.setdefault("depends", {})
if not isinstance(dependencies, dict):
    fail("BetterHitreg fabric.mod.json has an invalid 'depends' section.")
dependencies["mixinextras"] = ">=0.4.1"

for expected_group, expected_values in {
    "main": [
        "net.reentityoutliner.ReEntityOutliner",
        "net.wimods.chestesp.ChestEspModInitializer",
    ],
    "client": [
        "net.xolt.freecam.fabric.FreecamFabric",
    ],
}.items():
    values = parent_metadata.setdefault("entrypoints", {}).setdefault(expected_group, [])
    if not isinstance(values, list):
        values = [values]
        parent_metadata["entrypoints"][expected_group] = values
    for expected in expected_values:
        if expected not in values:
            fail(f"Flattened {expected_group} entrypoint missing: {expected}")

parent_mixins = parent_metadata.setdefault("mixins", [])
if not isinstance(parent_mixins, list):
    parent_mixins = [parent_mixins]
    parent_metadata["mixins"] = parent_mixins
for mixin in all_mixins:
    if mixin not in parent_mixins:
        parent_mixins.append(mixin)

# MixinExtras owns this config in its external nested mod; BetterHitreg must not register it.
def mixin_config_name(value):
    return value if isinstance(value, str) else value.get("config")

parent_mixins[:] = [
    value for value in parent_mixins
    if mixin_config_name(value) != "mixinextras.init.mixins.json"
]

for mixin_name in EXPECTED_MIXINS:
    if mixin_name not in merged_files and mixin_name not in parent_names:
        fail(f"Required integrated Mixin config is missing: {mixin_name}")

# Flattened children are no longer Fabric mods: no nested-JAR declaration survives.
parent_metadata.pop("jars", None)
if licenses:
    base_license = parent_metadata.get("license")
    if isinstance(base_license, str):
        licenses.add(base_license)
    elif isinstance(base_license, list):
        licenses.update(str(item) for item in base_license if item)
    parent_metadata["license"] = sorted(licenses)

parent_metadata.setdefault("custom", {})["integratedFeatures"] = {
    "entityOutlines": {
        "source": "SioGabx/ReEntityOutliner",
        "version": feature_versions.get("reentityoutliner", "unknown"),
    },
    "chestEsp": {
        "source": "Wurst-Imperium/ChestESP",
        "version": feature_versions.get("chestesp", "unknown"),
    },
    "freecam": {
        "source": "MinecraftFreecam/Freecam",
        "version": feature_versions.get("freecam", "unknown"),
    },
}

aw_seen = set()
aw_additions = []
for directive in merged_aw:
    if directive not in aw_seen and directive not in parent_aw:
        aw_additions.append(directive)
        aw_seen.add(directive)
updated_aw = parent_aw.rstrip() + ("\n" if aw_additions else "") + "\n".join(aw_additions)
if not updated_aw.endswith("\n"):
    updated_aw += "\n"

# Validate key flattened classes and library pieces before writing the final archive.
required_classes = {
    "net/reentityoutliner/ReEntityOutliner.class",
    "net/reentityoutliner/config/ConfigScreen.class",
    "net/reentityoutliner/config/ShadowQuestsGate.class",
    "net/reentityoutliner/config/ShadowQuestsPlayersScreen.class",
    "net/wimods/chestesp/ChestEspModInitializer.class",
    "net/wimods/chestesp/ChestEspMod.class",
    "net/wimods/chestesp/ChestEspConfig.class",
    "net/xolt/freecam/Freecam.class",
    "net/xolt/freecam/fabric/FreecamFabric.class",
    "net/xolt/freecam/config/gui/ConfigScreenProvider.class",
    "me/shedaniel/autoconfig/AutoConfig.class",
    "you/jass/betterhitreg/AddonGate.class",
    "you/jass/betterhitreg/FreecamIntegration.class",
    "you/jass/betterhitreg/mixin/IntegratedSuiteSettingsMixin.class",
    "you/jass/betterhitreg/mixin/FreecamGateMixin.class",
    "you/jass/betterhitreg/mixin/FreecamFabricMixin.class",
    "you/jass/betterhitreg/mixin/FreecamStateAccessor.class",
    "you/jass/betterhitreg/mixin/KeyMappingAccessor.class",
}
available = parent_names | set(merged_files)
missing_classes = required_classes - available
if missing_classes:
    fail(f"Flattened JAR is missing required classes: {sorted(missing_classes)}")

for mixin_name in EXPECTED_MIXINS:
    if mixin_name not in available:
        fail(f"Flattened JAR is missing Mixin config resource: {mixin_name}")

for directive in (
    "accessible field net/minecraft/client/KeyMapping key",
    "mutable field net/minecraft/client/gui/components/Button onPress",
    "accessible class net/minecraft/client/gui/components/OptionsList$Entry",
):
    if directive not in updated_aw:
        fail(f"Merged class tweaker is missing required directive: {directive}")

out_parent = []
for info, data in parent_entries:
    name = info.filename
    if name == "fabric.mod.json" or name == "unobfuscated.classtweaker":
        continue
    if name.startswith("META-INF/jars/") or name.endswith(".jar"):
        continue
    if name == "mixinextras.init.mixins.json" or name.startswith("com/llamalad7/mixinextras/"):
        continue
    out_parent.append((info, data))

out_path = parent_path
fd, temporary_path = tempfile.mkstemp(
    prefix=out_path.stem + "-flattened-", suffix=".jar", dir=out_path.parent
)
os.close(fd)
try:
    with zipfile.ZipFile(temporary_path, "w") as output:
        for info, data in out_parent:
            if info.filename in merged_files:
                output.writestr(info, merged_files.pop(info.filename), compress_type=zipfile.ZIP_DEFLATED)
            else:
                output.writestr(info, data)
        output.writestr(
            "fabric.mod.json",
            (json.dumps(parent_metadata, indent=2) + "\n").encode("utf-8"),
            compress_type=zipfile.ZIP_DEFLATED,
        )
        output.writestr(
            "unobfuscated.classtweaker",
            updated_aw.encode("utf-8"),
            compress_type=zipfile.ZIP_DEFLATED,
        )
        for name, data in sorted(merged_files.items()):
            output.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)

    with zipfile.ZipFile(temporary_path, "r") as check:
        final_metadata = json.loads(check.read("fabric.mod.json"))
        names = set(check.namelist())
        assert final_metadata["id"] == "betterhitreg"
        assert final_metadata["name"] == "BetterHitreg"
        assert "jars" not in final_metadata
        assert not any(name.startswith("META-INF/jars/") for name in names)
        assert not any(
            name.endswith("fabric.mod.json") and name != "fabric.mod.json"
            for name in names
        )
        assert all(path in names for path in required_classes)
        assert all(path in names for path in EXPECTED_MIXINS)
        assert "mixinextras.init.mixins.json" not in names
        assert not any(path.startswith("com/llamalad7/mixinextras/") for path in names)
        assert final_metadata["depends"]["mixinextras"] == ">=0.4.1"
        assert "net.reentityoutliner.ReEntityOutliner" in final_metadata["entrypoints"]["main"]
        assert "net.wimods.chestesp.ChestEspModInitializer" in final_metadata["entrypoints"]["main"]
        assert "net.xolt.freecam.fabric.FreecamFabric" in final_metadata["entrypoints"]["client"]
        assert all(
            item not in json.dumps(final_metadata.get("entrypoints", {}))
            for item in ("ModMenuIntegration", "ChestEspModMenuApi", "ClothConfigModMenuDemo")
        )
        access_text = check.read("unobfuscated.classtweaker").decode("utf-8")
        assert "accessible field net/minecraft/client/KeyMapping key" in access_text
        assert "mutable field net/minecraft/client/gui/components/Button onPress" in access_text

    os.replace(temporary_path, out_path)
finally:
    if os.path.exists(temporary_path):
        os.unlink(temporary_path)

print(f"Flattened all integrated features into {out_path} ({out_path.stat().st_size} bytes)")
print("Fabric Loader sees only BetterHitreg; ShadowQuests, ChestESP and Freecam are code/resources in the same JAR.")
