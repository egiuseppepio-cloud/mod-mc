#!/usr/bin/env python3
"""Patch Freecam 26.1 to obey BetterHitreg's two-switch gate and Controls visibility."""
from pathlib import Path
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "freecam").resolve()


def replace_once(relative_path: str, old: str, new: str) -> None:
    path = ROOT / relative_path
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(
            f"{relative_path}: expected exactly one occurrence of {old!r}, found {count}"
        )
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Build the Freecam Fabric project for the 26.1 source set.
replace_once(
    "stonecutter.gradle.kts",
    'stonecutter active "26.4"',
    'stonecutter active "26.1"',
)

freecam = "common/src/main/java/net/xolt/freecam/Freecam.java"

replace_once(
    freecam,
    """    public static void preTick(Minecraft mc) {
        // Disable if the previous tick asked us to,""",
    """    public static void preTick(Minecraft mc) {
        if (!isIntegratedSuiteEnabled()) {
            if (isEnabled()) {
                forceDisableForIntegratedSuite();
            }
            return;
        }

        // Disable if the previous tick asked us to,""",
)

replace_once(
    freecam,
    """    public static void postTick(Minecraft mc) {
        ModBindings.forEach(Tickable::tick);
    }""",
    """    public static void postTick(Minecraft mc) {
        if (!isIntegratedSuiteEnabled()) {
            if (isEnabled()) {
                forceDisableForIntegratedSuite();
            }
            return;
        }
        ModBindings.forEach(Tickable::tick);
    }""",
)

replace_once(
    freecam,
    """    public static void onDisconnect() {
        if (isEnabled()) {
            toggle();
        }
        tripods.clear();
    }""",
    """    public static void onDisconnect() {
        if (!isIntegratedSuiteEnabled()) {
            forceDisableForIntegratedSuite();
        } else if (isEnabled()) {
            toggle();
        }
        tripods.clear();
    }""",
)

replace_once(
    freecam,
    """    public static boolean activateTripodHandler() {
        boolean activated = false;""",
    """    public static boolean activateTripodHandler() {
        if (!isIntegratedSuiteEnabled()) {
            return false;
        }
        boolean activated = false;""",
)

replace_once(
    freecam,
    """    public static boolean resetTripodHandler() {
        boolean reset = false;""",
    """    public static boolean resetTripodHandler() {
        if (!isIntegratedSuiteEnabled()) {
            return false;
        }
        boolean reset = false;""",
)

replace_once(
    freecam,
    """    public static void toggle() {
        if (isRestrictedOnServer()) {""",
    """    public static void toggle() {
        if (!isIntegratedSuiteEnabled()) {
            if (isEnabled()) {
                forceDisableForIntegratedSuite();
            }
            return;
        }

        if (isRestrictedOnServer()) {""",
)

replace_once(
    freecam,
    """    private static void toggleTripod(TripodSlot tripod) {
        if (tripod == TripodSlot.NONE) {""",
    """    private static void toggleTripod(TripodSlot tripod) {
        if (!isIntegratedSuiteEnabled()) {
            if (isEnabled()) {
                forceDisableForIntegratedSuite();
            }
            return;
        }

        if (tripod == TripodSlot.NONE) {""",
)

replace_once(
    freecam,
    """    public static void switchControls() {
        if (!isEnabled()) {""",
    """    public static void switchControls() {
        if (!isIntegratedSuiteEnabled() || !isEnabled()) {""",
)

replace_once(
    freecam,
    """    public static void toggleOutline() {
        if (!isEnabled()) {""",
    """    /** Restore the player camera and controls even if the integration gate was just closed. */
    public static void forceDisableForIntegratedSuite() {
        if (tripodEnabled) {
            if (freeCamera != null) {
                onDisableTripod();
            }
            tripodEnabled = false;
            onDisabled();
        } else if (freecamEnabled) {
            if (freeCamera != null) {
                onDisableFreecam();
            }
            freecamEnabled = false;
            onDisabled();
        }
    }

    private static boolean isIntegratedSuiteEnabled() {
        try {
            Class<?> gate = Class.forName("you.jass.betterhitreg.AddonGate");
            return Boolean.TRUE.equals(gate.getMethod("isAccessUnlocked").invoke(null));
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    public static void toggleOutline() {
        if (!isIntegratedSuiteEnabled() || !isEnabled()) {""",
)

# Replace the Fabric entrypoint: its Freecam key mappings exist only while both
# BetterHitreg checkboxes are enabled. Removing mappings from KeyMapping.ALL
# makes them disappear from the Controls screen rather than merely disabling them.
fabric_entrypoint = ROOT / "fabric/src/main/java/net/xolt/freecam/fabric/FreecamFabric.java"
fabric_entrypoint.write_text("""package net.xolt.freecam.fabric;

import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.xolt.freecam.Freecam;
import net.xolt.freecam.config.ModBindings;
import net.xolt.freecam.config.ModConfig;
import net.xolt.freecam.mixins.KeyMappingAccessor;

import java.util.Map;

public class FreecamFabric implements ClientModInitializer {
    private static boolean initialized;
    private static boolean requestedGateEnabled;
    private static boolean mappingsRegistered;

    @Override
    public void onInitializeClient() {
        ModConfig.setup();
        initialized = true;
        requestedGateEnabled = readBetterHitregGate();
        synchronizeMappings();

        ClientTickEvents.START_CLIENT_TICK.register(Freecam::preTick);
        ClientTickEvents.END_CLIENT_TICK.register(Freecam::postTick);
    }

    /** Called reflectively by BetterHitreg whenever either consent switch changes. */
    public static synchronized void setIntegrationGateEnabled(boolean enabled) {
        requestedGateEnabled = enabled;
        if (initialized) {
            synchronizeMappings();
        }
    }

    private static boolean readBetterHitregGate() {
        try {
            Class<?> gate = Class.forName("you.jass.betterhitreg.AddonGate");
            return Boolean.TRUE.equals(gate.getMethod("isAccessUnlocked").invoke(null));
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    private static void synchronizeMappings() {
        boolean shouldRegister = requestedGateEnabled && readBetterHitregGate();
        if (shouldRegister && !mappingsRegistered) {
            ModBindings.forEach(KeyMappingHelper::registerKeyMapping);
            mappingsRegistered = true;
            KeyMapping.resetMapping();
        } else if (!shouldRegister) {
            Freecam.forceDisableForIntegratedSuite();
            Map<String, KeyMapping> all = KeyMappingAccessor.betterhitreg$getAll();
            all.keySet().removeIf(key -> key.startsWith("key.freecam."));
            KeyMapping.resetMapping();
            mappingsRegistered = false;
        }
    }
}
""", encoding="utf-8")

accessor = ROOT / "common/src/main/java/net/xolt/freecam/mixins/KeyMappingAccessor.java"
accessor.parent.mkdir(parents=True, exist_ok=True)
accessor.write_text("""package net.xolt.freecam.mixins;

import net.minecraft.client.KeyMapping;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

import java.util.Map;

@Mixin(KeyMapping.class)
public interface KeyMappingAccessor {
    @Accessor("ALL")
    static Map<String, KeyMapping> betterhitreg$getAll() {
        throw new AssertionError("Mixin accessor");
    }
}
""", encoding="utf-8")

replace_once(
    "common/src/main/resources/freecam-common.mixins.json5",
    '    "KeyMappingMixin",',
    '    "KeyMappingMixin",\n    "KeyMappingAccessor",',
)

print("Prepared Freecam for Minecraft 26.1.")
print("Freecam controls are registered only while both BetterHitreg switches are ON.")
