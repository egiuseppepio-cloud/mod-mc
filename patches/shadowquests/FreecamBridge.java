package net.reentityoutliner.config;

import java.lang.reflect.Method;

/** Bridge to Freecam without making ShadowQuests compile against Freecam classes. */
public final class FreecamBridge {
    private static final String MOD_CLASS = "net.xolt.freecam.Freecam";

    private FreecamBridge() {
    }

    private static Class<?> modClass() throws ReflectiveOperationException {
        return Class.forName(MOD_CLASS);
    }

    public static boolean isAvailable() {
        try {
            modClass();
            return true;
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    public static boolean isEnabled() {
        try {
            Method method = modClass().getMethod("isEnabled");
            return Boolean.TRUE.equals(method.invoke(null));
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    public static boolean setEnabled(boolean enabled) {
        try {
            Class<?> type = modClass();
            boolean current = Boolean.TRUE.equals(type.getMethod("isEnabled").invoke(null));
            if (current != enabled) {
                type.getMethod("toggle").invoke(null);
            }
            return Boolean.TRUE.equals(type.getMethod("isEnabled").invoke(null)) == enabled;
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    public static void emergencyDisable() {
        try {
            Class<?> integration = Class.forName("you.jass.betterhitreg.FreecamIntegration");
            integration.getMethod("forceDisable").invoke(null);
            integration.getMethod("setBindingsEnabled", boolean.class).invoke(null, false);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // BetterHitreg's own client tick and Freecam Mixin also enforce the gate.
        }
    }
}
