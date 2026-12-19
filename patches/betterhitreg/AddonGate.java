package you.jass.betterhitreg;

import you.jass.betterhitreg.settings.Settings;
import you.jass.betterhitreg.settings.Toggle;

/**
 * Coordinates the nested client modules through BetterHitreg's two explicit
 * consent switches. The parent BetterHitreg mod itself always remains loaded.
 */
public final class AddonGate {
    private static boolean lastGateEnabled;
    private static boolean startupEnforced;

    private AddonGate() {
    }

    public static boolean isEnabled() {
        return Toggle.INTEGRATED_TOOLS.toggled()
                && Toggle.CONFIRM_SERVER_PERMISSION.toggled();
    }

    public static void initialize() {
        lastGateEnabled = isEnabled();
        startupEnforced = false;
        if (lastGateEnabled) {
            setFreecamBindingsEnabled(true);
        }
    }

    /** Called immediately after either integrated-suite checkbox changes. */
    public static void onSettingsChanged() {
        boolean enabled = isEnabled();
        lastGateEnabled = enabled;
        startupEnforced = true;
        if (enabled) {
            setFreecamBindingsEnabled(true);
        } else {
            emergencyDisableChildren();
        }
    }

    /** Also catches settings edits made outside the BetterHitreg screen. */
    public static void enforce() {
        boolean enabled = isEnabled();
        if (!startupEnforced) {
            startupEnforced = true;
            if (enabled) {
                setFreecamBindingsEnabled(true);
            } else {
                emergencyDisableChildren();
            }
        } else if (enabled != lastGateEnabled) {
            if (enabled) {
                setFreecamBindingsEnabled(true);
            } else {
                emergencyDisableChildren();
            }
        }
        lastGateEnabled = enabled;
    }

    /** Emergency button: clear both consent switches and disable every child. */
    public static void emergencyDisable() {
        Settings.setBoolean(Toggle.INTEGRATED_TOOLS.key(), false);
        Settings.setBoolean(Toggle.CONFIRM_SERVER_PERMISSION.key(), false);
        lastGateEnabled = false;
        startupEnforced = true;
        emergencyDisableChildren();
    }

    private static void emergencyDisableChildren() {
        invokeStatic("net.reentityoutliner.config.ShadowQuestsGate",
                "emergencyDisableVisuals");
        invokeStaticBoolean("net.reentityoutliner.config.ChestEspBridge",
                "setEnabled", false);
        invokeStatic("net.xolt.freecam.Freecam",
                "forceDisableForIntegratedSuite");
        setFreecamBindingsEnabled(false);
    }

    private static void setFreecamBindingsEnabled(boolean enabled) {
        invokeStaticBoolean("net.xolt.freecam.fabric.FreecamFabric",
                "setIntegrationGateEnabled", enabled);
    }

    private static void invokeStatic(String className, String methodName) {
        try {
            Class<?> type = Class.forName(className);
            type.getMethod(methodName).invoke(null);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // Nested mods may still be initializing; each child also enforces this gate locally.
        }
    }

    private static void invokeStaticBoolean(String className, String methodName, boolean value) {
        try {
            Class<?> type = Class.forName(className);
            type.getMethod(methodName, boolean.class).invoke(null, value);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // The child bridge may not be initialized yet; startup enforcement retries once in-game.
        }
    }
}
