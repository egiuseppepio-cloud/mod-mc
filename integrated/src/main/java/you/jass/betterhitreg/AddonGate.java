package you.jass.betterhitreg;

import you.jass.betterhitreg.settings.Settings;

/**
 * Three BetterHitreg switches control access to the integrated suite.
 * The only valid access combination is: suite enabled, emergency mode off,
 * and multiplayer rules acknowledged.
 */
public final class AddonGate {
    public static final String ENABLE_KEY = "integratedTools";
    public static final String EMERGENCY_MODE_KEY = "integratedEmergencyMode";
    public static final String SERVER_PERMISSION_KEY = "confirmServerPermission";
    public static final String FREECAM_FEATURE_KEY = "integratedFreecam";

    private AddonGate() {
    }

    /** Access is unlocked only by switches 1 and 3; switch 2 must stay off. */
    public static boolean isAccessUnlocked() {
        return Settings.getBoolean(ENABLE_KEY)
                && !Settings.getBoolean(EMERGENCY_MODE_KEY)
                && Settings.getBoolean(SERVER_PERMISSION_KEY);
    }

    /** BetterHitreg's F4 camera control follows the same three-switch gate. */
    public static boolean isFeatureCameraEnabled() {
        return isAccessUnlocked();
    }

    /** Freecam needs both suite access and its own switch in the hidden menu. */
    public static boolean isFeatureFreecamEnabled() {
        return isAccessUnlocked() && Settings.getBoolean(FREECAM_FEATURE_KEY);
    }

    public static void setFeatureFreecamEnabled(boolean enabled) {
        boolean allowed = enabled && isAccessUnlocked();
        Settings.setBoolean(FREECAM_FEATURE_KEY, allowed);
        FreecamIntegration.setBindingsEnabled(allowed);
        if (!allowed) {
            FreecamIntegration.forceDisable();
        }
    }

    /** Apply the saved state after BetterHitreg settings are initialized. */
    public static void initialize() {
        onSettingsChanged();
    }

    /** Reconcile every integrated control whenever one of the three switches changes. */
    public static synchronized void onSettingsChanged() {
        boolean unlocked = isAccessUnlocked();
        IntegratedModuleBridge.setBindingsEnabled(unlocked);
        FreecamIntegration.setBindingsEnabled(isFeatureFreecamEnabled());

        if (!unlocked) {
            disableIntegratedFeatures();
        }
    }

    /** Emergency Mode is latched on and shuts down camera, visuals, ChestESP and Freecam. */
    public static synchronized void emergencyDisable() {
        Settings.setBoolean(EMERGENCY_MODE_KEY, true);
        disableIntegratedFeatures();

        // Also force the live camera state off, including when its controls were
        // already removed before the user entered Emergency Mode.
        IntegratedModuleBridge.forceDisable();
        FreecamIntegration.forceDisable();
    }

    private static void disableIntegratedFeatures() {
        Settings.setBoolean(FREECAM_FEATURE_KEY, false);
        IntegratedModuleBridge.setBindingsEnabled(false);
        FreecamIntegration.setBindingsEnabled(false);

        invokeStatic("net.reentityoutliner.config.ShadowQuestsGate",
                "emergencyDisableVisuals");
        invokeStaticBoolean("net.reentityoutliner.config.ChestEspBridge",
                "setEnabled", false);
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
