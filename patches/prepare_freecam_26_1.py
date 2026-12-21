#!/usr/bin/env python3
"""Prepare Freecam 1.6.1 for BetterHitreg's permission gate on Minecraft 26.1."""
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


replace_once(
    "stonecutter.gradle.kts",
    'stonecutter active "26.4"',
    'stonecutter active "26.1"',
)

freecam = "common/src/main/java/net/xolt/freecam/Freecam.java"

replace_once(
    freecam,
    """    public static void preTick(Minecraft mc) {
        // Disable if the previous tick asked us to,
        // or Freecam is restricted on the current server
        if ((disableNextTick || isRestrictedOnServer()) && isEnabled()) {
            toggle();
        }
        disableNextTick = false;""",
    """    public static void preTick(Minecraft mc) {
        if (!isIntegratedSuiteEnabled()) {
            if (isEnabled()) forceDisableForIntegratedSuite();
            disableNextTick = false;
            return;
        }

        // A blacklist must force teardown directly. toggle() refuses to activate on a
        // restricted server, so using toggle() here left the camera stuck and spammed chat.
        if (isRestrictedOnServer() && isEnabled()) {
            boolean tripod = tripodEnabled;
            forceDisableForIntegratedSuite();
            ServerData server = MC.getCurrentServer();
            if (server != null && ((tripod && ModConfig.get().shouldNotifyTripod())
                    || (!tripod && ModConfig.get().shouldNotifyFreecam()))) {
                sendOverlayMessage(Component.translatable("freecam.msg.restricted.server", server.ip));
            }
        }

        if (disableNextTick && isEnabled()) forceDisableForIntegratedSuite();
        disableNextTick = false;""",
)

replace_once(
    freecam,
    """    public static void postTick(Minecraft mc) {
        ModBindings.forEach(Tickable::tick);
    }""",
    """    public static void postTick(Minecraft mc) {
        if (!isIntegratedSuiteEnabled()) {
            if (isEnabled()) forceDisableForIntegratedSuite();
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
        forceDisableForIntegratedSuite();
        tripods.clear();
    }""",
)

replace_once(
    freecam,
    """    public static boolean activateTripodHandler() {
        boolean activated = false;""",
    """    public static boolean activateTripodHandler() {
        if (!isIntegratedSuiteEnabled()) {
            forceDisableForIntegratedSuite();
            return false;
        }
        boolean activated = false;""",
)

replace_once(
    freecam,
    """    public static boolean resetTripodHandler() {
        boolean reset = false;""",
    """    public static boolean resetTripodHandler() {
        if (!isIntegratedSuiteEnabled()) return false;
        boolean reset = false;""",
)

replace_once(
    freecam,
    """    public static void toggle() {
        if (isRestrictedOnServer()) {
            if (ModConfig.get().shouldNotifyFreecam()) {
                sendOverlayMessage(Component.translatable("freecam.msg.restricted.server", MC.getCurrentServer().ip));
            }
            return;
        }""",
    """    public static void toggle() {
        if (!isIntegratedSuiteEnabled()) {
            forceDisableForIntegratedSuite();
            return;
        }

        if (isRestrictedOnServer()) {
            if (isEnabled()) forceDisableForIntegratedSuite();
            ServerData server = MC.getCurrentServer();
            if (server != null && ModConfig.get().shouldNotifyFreecam()) {
                sendOverlayMessage(Component.translatable("freecam.msg.restricted.server", server.ip));
            }
            return;
        }""",
)

replace_once(
    freecam,
    """    private static void toggleTripod(TripodSlot tripod) {
        if (tripod == TripodSlot.NONE) {""",
    """    private static void toggleTripod(TripodSlot tripod) {
        if (!isIntegratedSuiteEnabled()) {
            forceDisableForIntegratedSuite();
            return;
        }
        if (tripod == TripodSlot.NONE) {""",
)

replace_once(
    freecam,
    """        if (isRestrictedOnServer()) {
            if (ModConfig.get().shouldNotifyTripod()) {
                sendOverlayMessage(Component.translatable("freecam.msg.restricted.server", MC.getCurrentServer().ip));
            }
            return;
        }""",
    """        if (isRestrictedOnServer()) {
            if (isEnabled()) forceDisableForIntegratedSuite();
            ServerData server = MC.getCurrentServer();
            if (server != null && ModConfig.get().shouldNotifyTripod()) {
                sendOverlayMessage(Component.translatable("freecam.msg.restricted.server", server.ip));
            }
            return;
        }""",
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
    """    public static void toggleOutline() {
        if (!isIntegratedSuiteEnabled() || !isEnabled()) {""",
)

replace_once(
    freecam,
    """    @ApiStatus.AvailableSince("0.2.2")
    public static boolean isEnabled() {""",
    """    /** Restores the real player camera and controls even if the server forbids Freecam. */
    public static void forceDisableForIntegratedSuite() {
        if (tripodEnabled && freeCamera != null) {
            onDisableTripod();
        } else if (freecamEnabled && freeCamera != null) {
            onDisableFreecam();
        } else if (freeCamera != null) {
            onDisable();
        }

        tripodEnabled = false;
        freecamEnabled = false;
        playerControlEnabled = false;
        disableNextTick = false;
        outlineEnabled = false;

        if (MC.player != null && playerInput != null) {
            MC.player.input = playerInput;
        }
        if (freeCamera != null) {
            freeCamera.despawn();
            freeCamera = null;
        }
        MC.setCameraEntity(MC.player);
        playerInput = null;
        dummyPlayerInput = null;
        onDisabled();
    }

    private static boolean isIntegratedSuiteEnabled() {
        try {
            Class<?> gate = Class.forName("you.jass.betterhitreg.AddonGate");
            return Boolean.TRUE.equals(gate.getMethod("isFreecamGateEnabled").invoke(null));
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    @ApiStatus.AvailableSince("0.2.2")
    public static boolean isEnabled() {""",
)

# Don't append a second render state for the player if Visuals already outlines that player.
outline_mixin = ROOT / "common/src/main/java/net/xolt/freecam/mixins/EnablePlayerOutlineMixin.java"
if outline_mixin.is_file():
    source = outline_mixin.read_text(encoding="utf-8")
    if "betterhitreg$visualPlayerOutlineActive" not in source:
        source = source.replace(
            "import net.minecraft.world.entity.Entity;\n",
            "import net.minecraft.world.entity.Entity;\nimport net.minecraft.world.entity.EntityType;\n"
        )
        source = source.replace(
            "if (Freecam.isEnabled() && Freecam.isOutlineEnabled()) {",
            "if (Freecam.isEnabled() && Freecam.isOutlineEnabled() && !betterhitreg$visualPlayerOutlineActive()) {"
        )
        marker = '    @Inject(method = "extractVisibleEntities", at = @At("TAIL"))'
        helper = """    @org.spongepowered.asm.mixin.Unique
    private static boolean betterhitreg$visualPlayerOutlineActive() {
        try {
            Class<?> config = Class.forName("net.reentityoutliner.config.ConfigManager");
            return Boolean.TRUE.equals(config.getMethod("shouldOutlineEntityType", EntityType.class)
                    .invoke(null, EntityType.PLAYER));
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

"""
        if source.count(marker) != 1:
            raise SystemExit("EnablePlayerOutlineMixin.java: missing insertion point")
        source = source.replace(marker, helper + marker, 1)
        outline_mixin.write_text(source, encoding="utf-8")

# Notify BetterHitreg after the original one-time key registration has finished.
# This does not register/unregister any binding; it only enables immediate gate shutdown.
replace_once(
    "fabric/src/main/java/net/xolt/freecam/fabric/FreecamFabric.java",
    """        ModBindings.forEach(KeyMappingHelper::registerKeyMapping);
        ClientTickEvents.START_CLIENT_TICK.register(Freecam::preTick);""",
    """        ModBindings.forEach(KeyMappingHelper::registerKeyMapping);
        try {
            Class<?> integration = Class.forName("you.jass.betterhitreg.FreecamIntegration");
            integration.getMethod("onFreecamInitialized").invoke(null);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // The upstream Freecam initializer remains usable outside the integrated suite.
        }
        ClientTickEvents.START_CLIENT_TICK.register(Freecam::preTick);""",
)

# The original FreecamFabric initializer is preserved otherwise: every key is registered once.
print("Prepared Freecam for Minecraft 26.1.")
print("Native key mappings register once; runtime access only gates actions.")
print("Blacklist servers force camera teardown; duplicate player outline is avoided.")
