package you.jass.betterhitreg;

import net.xolt.freecam.Freecam;

/** Bridges BetterHitreg's hidden Freecam switch to Freecam's runtime state. */
public final class FreecamIntegration {
    private static boolean initialized;

    private FreecamIntegration() {
    }

    /** Called after Freecam's original Fabric initializer has registered its key mappings. */
    public static synchronized void onFreecamInitialized() {
        initialized = true;
        if (!AddonGate.isFreecamGateEnabled() && Freecam.isEnabled()) {
            forceDisable();
        }
    }

    /**
     * Key mappings are intentionally never removed or re-registered. Fabric locks registration
     * after startup; only the action gate is changed at runtime.
     */
    public static synchronized void setBindingsEnabled(boolean enabled) {
        if (initialized && !enabled && Freecam.isEnabled()) {
            forceDisable();
        }
    }

    /** Restores the actual player camera and player input, even on a restricted server. */
    public static synchronized void forceDisable() {
        if (Freecam.isEnabled()) {
            Freecam.forceDisableForIntegratedSuite();
        }
    }
}
