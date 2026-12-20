package you.jass.betterhitreg;

import you.jass.betterhitreg.settings.Settings;

/**
 * The two BetterHitreg checkboxes unlock the hidden-menu entry point only.
 * Feature switches inside that menu independently control integrated tools.
 */
public final class AddonGate {
    public static final String ENABLE_KEY = "integratedTools";
    public static final String SERVER_PERMISSION_KEY = "confirmServerPermission";
    public static final String FREECAM_FEATURE_KEY = "integratedFreecam";

    private AddonGate() {
    }

    /** Both access checkboxes must be enabled before the hidden square is visible. */
    public static boolean isAccessUnlocked() {
        return Settings.getBoolean(ENABLE_KEY)
                && Settings.getBoolean(SERVER_PERMISSION_KEY);
    }

    /** Backwards-compatible method used by the hidden password screen. */
    public static boolean isEnabled() {
        return isAccessUnlocked();
    }

    /** Independent feature switch inside the hidden menu. */
    public static boolean isFeatureFreecamEnabled() {
        return Settings.getBoolean(FREECAM_FEATURE_KEY);
    }

    public static void setFeatureFreecamEnabled(boolean enabled) {
        Settings.setBoolean(FREECAM_FEATURE_KEY, enabled);
        FreecamIntegration.setBindingsEnabled(enabled);
    }

    /** No runtime feature gates are tied to the two menu-access checkboxes. */
    public static void initialize() {
        FreecamIntegration.setBindingsEnabled(isFeatureFreecamEnabled());
    }

    public static void onSettingsChanged() {
        // Only the visibility of the hidden square changes.
    }

    /** Emergency mode disables all integrated features and relocks the hidden menu. */
    public static synchronized void emergencyDisable() {
        Settings.setBoolean(ENABLE_KEY, false);
        Settings.setBoolean(SERVER_PERMISSION_KEY, false);
        setFeatureFreecamEnabled(false);

        invokeStatic("net.reentityoutliner.config.ShadowQuestsGate",
                "emergencyDisableVisuals");
        invokeStaticBoolean("net.reentityoutliner.config.ChestEspBridge",
                "setEnabled", false);
        FreecamIntegration.forceDisable();
    }

    private static void invokeStatic(String className, String methodName) {
        try {
            Class<?> type = Class.forName(className);
            type.getMethod(methodName).invoke(null);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // A feature may not have initialized yet.
        }
    }

    private static void invokeStaticBoolean(String className, String methodName, boolean value) {
        try {
            Class<?> type = Class.forName(className);
            type.getMethod(methodName, boolean.class).invoke(null, value);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // A feature may not have initialized yet.
        }
    }
}
