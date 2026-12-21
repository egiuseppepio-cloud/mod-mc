package you.jass.betterhitreg;

import you.jass.betterhitreg.settings.Settings;

/** Central, fail-closed permission gate for BetterHitreg's integrated features. */
public final class AddonGate {
    public static final String ENABLE_KEY = "integratedTools";
    public static final String EMERGENCY_MODE_KEY = "integratedEmergencyMode";
    public static final String SERVER_PERMISSION_KEY = "confirmServerPermission";
    public static final String FREECAM_FEATURE_KEY = "integratedFreecam";
    private static final String GATE_MIGRATION_KEY = "integratedGateV2Migrated";
    private static final String CAMERA_BRIDGE =
            "you.jass.betterhitreg.IntegratedModuleBridge";

    private AddonGate() {
    }

    /** Access requires switch 1 and switch 3 ON, while the private safety lock is OFF. */
    public static boolean isAccessUnlocked() {
        return Settings.getBoolean(ENABLE_KEY)
                && !Settings.getBoolean(EMERGENCY_MODE_KEY)
                && Settings.getBoolean(SERVER_PERMISSION_KEY);
    }

    /** BetterHitreg's integrated camera control obeys the same access gate. */
    public static boolean isFeatureCameraEnabled() {
        return isAccessUnlocked();
    }

    /** Freecam additionally needs its own feature switch in the password-protected menu. */
    public static boolean isFreecamGateEnabled() {
        return isAccessUnlocked() && Settings.getBoolean(FREECAM_FEATURE_KEY);
    }

    public static void setFeatureFreecamEnabled(boolean enabled) {
        Settings.setBoolean(FREECAM_FEATURE_KEY, enabled);
        FreecamIntegration.setBindingsEnabled(isFreecamGateEnabled());
    }

    /** Run after BetterHitreg has loaded its settings. */
    public static void initialize() {
        // Older builds accidentally latched the second switch ON when switch 1 or 3 was turned off.
        // Clear only that legacy state once; later user choices are persisted normally.
        if (!Settings.getBoolean(GATE_MIGRATION_KEY)) {
            Settings.setBoolean(EMERGENCY_MODE_KEY, false);
            Settings.setBoolean(GATE_MIGRATION_KEY, true);
        }
        onSettingsChanged();
    }

    /** Reconcile runtime feature state without changing the user's saved feature choices. */
    public static synchronized void onSettingsChanged() {
        boolean unlocked = isAccessUnlocked();
        invokeStaticBoolean(CAMERA_BRIDGE, "setBindingsEnabled", unlocked);
        FreecamIntegration.setBindingsEnabled(isFreecamGateEnabled());
        if (!unlocked) {
            FreecamIntegration.forceDisable();
        }
    }

    /** Internal safety-lock action. The lock itself is never described in the visible UI. */
    public static synchronized void emergencyDisable() {
        Settings.setBoolean(EMERGENCY_MODE_KEY, true);
        onSettingsChanged();
    }

    private static void invokeStaticBoolean(String className, String methodName, boolean value) {
        try {
            Class<?> type = Class.forName(className);
            type.getMethod(methodName, boolean.class).invoke(null, value);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // The integrated module may not have initialized yet.
        }
    }
}
