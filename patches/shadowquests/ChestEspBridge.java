package net.reentityoutliner.config;

import java.lang.reflect.Method;

/**
 * Optional bridge to the separately identifiable ChestESP nested Fabric mod.
 * Reflection keeps the ShadowQuests core independent from ChestESP classes.
 */
public final class ChestEspBridge {
    private static final String MOD_CLASS = "net.wimods.chestesp.ChestEspMod";

    private ChestEspBridge() {
    }

    private static Object getInstance() throws ReflectiveOperationException {
        Class<?> type = Class.forName(MOD_CLASS);
        Method getter = type.getMethod("getInstance");
        return getter.invoke(null);
    }

    public static boolean isAvailable() {
        try {
            return getInstance() != null;
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    public static boolean isEnabled() {
        try {
            Object instance = getInstance();
            if (instance == null) {
                return false;
            }
            return (boolean) instance.getClass().getMethod("isEnabled").invoke(instance);
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    /**
     * Changes the ChestESP state and persists it through ChestESP's own config.
     * Returns false when the nested mod is not available or cannot be controlled.
     */
    public static boolean setEnabled(boolean enabled) {
        try {
            Object instance = getInstance();
            if (instance == null) {
                return false;
            }
            instance.getClass()
                    .getMethod("setEnabled", boolean.class)
                    .invoke(instance, enabled);
            return true;
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }
}
