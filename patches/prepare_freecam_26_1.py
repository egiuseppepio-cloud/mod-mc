#!/usr/bin/env python3
"""Gate Freecam through BetterHitreg's two integrated-suite switches."""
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
    "common/src/main/java/net/xolt/freecam/Freecam.java",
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
    "common/src/main/java/net/xolt/freecam/Freecam.java",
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
    "common/src/main/java/net/xolt/freecam/Freecam.java",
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
    "common/src/main/java/net/xolt/freecam/Freecam.java",
    """    public static void switchControls() {
        if (!isEnabled()) {""",
    """    public static void switchControls() {
        if (!isIntegratedSuiteEnabled() || !isEnabled()) {""",
)

replace_once(
    "common/src/main/java/net/xolt/freecam/Freecam.java",
    """    public static void toggleOutline() {
        if (!isEnabled()) {""",
    """    /** Immediately restores the player camera and controls, even if server restrictions changed. */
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
            return Boolean.TRUE.equals(gate.getMethod("isEnabled").invoke(null));
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    public static void toggleOutline() {
        if (!isEnabled()) {""",
)

print("Prepared Freecam with a two-switch BetterHitreg gate and emergency camera restore.")
