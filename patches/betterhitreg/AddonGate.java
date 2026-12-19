package you.jass.betterhitreg;

import you.jass.betterhitreg.settings.Settings;
import you.jass.betterhitreg.settings.Toggle;

/**
 * Coordinates the optional nested client modules.
 *
 * Both switches must be enabled. Turning either switch off immediately shuts
 * down the nested modules and clears the ShadowQuests outline selections.
 */
public final class AddonGate {
    private static boolean lastGateEnabled;

    private AddonGate() {
    }

    public static boolean isEnabled() {
        return Toggle.INTEGRATED_TOOLS.toggled()
                && Toggle.CONFIRM_SERVER_PERMISSION.toggled();
    }

    public static void initialize() {
        lastGateEnabled = isEnabled();
    }

    public static void onSettingsChanged() {
        boolean enabled = isEnabled();
        lastGateEnabled = enabled;
        if (!enabled) {
            emergencyDisableChildren();
        }
    }

    public static void enforce() {
        boolean enabled = isEnabled();
        if (!enabled && lastGateEnabled) {
            emergencyDisableChildren();
        }
        lastGateEnabled = enabled;
    }

    public static void emergencyDisable() {
        Settings.setBoolean(Toggle.INTEGRATED_TOOLS.key(), false);
        Settings.setBoolean(Toggle.CONFIRM_SERVER_PERMISSION.key(), false);
        lastGateEnabled = false;
        emergencyDisableChildren();
    }

    private static void emergencyDisableChildren() {
        invokeStatic("net.reentityoutliner.config.ShadowQuestsGate", "emergencyDisableVisuals");
        invokeStatic("net.wimods.chestesp.ChestEspMod", "emergencyDisable");
        invokeStatic("net.xolt.freecam.Freecam", "forceDisableForIntegratedSuite");
    }

    private static void invokeStatic(String className, String methodName) {
        try {
            Class<?> type = Class.forName(className);
            type.getMethod(methodName).invoke(null);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // Nested modules may not have initialized yet; each module also enforces the gate locally.
        }
    }
}
