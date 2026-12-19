package you.jass.betterhitreg;

import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import you.jass.betterhitreg.settings.Settings;

/**
 * Two-switch gate for the integrated client modules.
 *
 * BetterHitreg remains loaded and visible in the Mods list. These switches
 * control only the nested optional tools.
 */
public final class AddonGate {
    public static final String ENABLE_KEY = "integratedTools";
    public static final String SERVER_PERMISSION_KEY = "confirmServerPermission";

    private static boolean initialized;
    private static boolean lastAppliedState;

    private AddonGate() {
    }

    public static boolean isEnabled() {
        return Settings.getBoolean(ENABLE_KEY)
                && Settings.getBoolean(SERVER_PERMISSION_KEY);
    }

    public static void initialize() {
        ClientTickEvents.END_CLIENT_TICK.register(client -> enforce());
    }

    /** Called when either checkbox changes in BetterHitreg's Custom Settings UI. */
    public static synchronized void onSettingsChanged() {
        applyCurrentState();
    }

    /** Called by the emergency action in the integrated advanced-tools panel. */
    public static synchronized void emergencyDisable() {
        Settings.setBoolean(ENABLE_KEY, false);
        Settings.setBoolean(SERVER_PERMISSION_KEY, false);
        apply(false);
    }

    /** Also enforces the gate for edits made directly in BetterHitreg's config. */
    public static synchronized void enforce() {
        boolean enabled = isEnabled();
        if (!initialized || enabled != lastAppliedState) {
            apply(enabled);
        }
    }

    private static void applyCurrentState() {
        apply(isEnabled());
    }

    private static void apply(boolean enabled) {
        initialized = true;
        lastAppliedState = enabled;

        if (enabled) {
            setFreecamBindingsEnabled(true);
            return;
        }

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
            // Nested modules may still be initializing; enforcement retries on the client tick.
        }
    }

    private static void invokeStaticBoolean(String className, String methodName, boolean value) {
        try {
            Class<?> type = Class.forName(className);
            type.getMethod(methodName, boolean.class).invoke(null, value);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // Nested modules may still be initializing; enforcement retries on the client tick.
        }
    }
}
