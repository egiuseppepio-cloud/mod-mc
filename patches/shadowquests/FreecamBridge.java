package net.reentityoutliner.config;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;

import java.lang.reflect.Method;

/** Bridge into the Freecam code that has been flattened into BetterHitreg. */
public final class FreecamBridge {
    private static final String MOD_CLASS = "net.xolt.freecam.Freecam";
    private static final String GATE_CLASS = "you.jass.betterhitreg.AddonGate";

    private FreecamBridge() {
    }

    private static Class<?> modClass() throws ReflectiveOperationException {
        return Class.forName(MOD_CLASS);
    }

    private static Class<?> gateClass() throws ReflectiveOperationException {
        return Class.forName(GATE_CLASS);
    }

    public static boolean isAvailable() {
        try {
            modClass();
            gateClass();
            return true;
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    /** Reports whether Freecam controls are allowed by the hidden menu. */
    public static boolean isEnabled() {
        try {
            return Boolean.TRUE.equals(gateClass().getMethod("isFeatureFreecamEnabled").invoke(null));
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    /** Enables or disables Freecam controls; activation still obeys server restrictions. */
    public static boolean setEnabled(boolean enabled) {
        try {
            if (!enabled) {
                emergencyDisable();
                return !isEnabled();
            }
            gateClass().getMethod("setFeatureFreecamEnabled", boolean.class).invoke(null, true);
            return isEnabled();
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    public static void emergencyDisable() {
        try {
            Class<?> integration = Class.forName("you.jass.betterhitreg.FreecamIntegration");
            integration.getMethod("forceDisable").invoke(null);
        } catch (ReflectiveOperationException | LinkageError ignored) {
            // The Freecam Mixin also prevents use while its feature flag is false.
        }
        try {
            gateClass().getMethod("setFeatureFreecamEnabled", boolean.class).invoke(null, false);
        } catch (ReflectiveOperationException | LinkageError ignored) {
        }
    }

    /** Opens Freecam's original configuration provider, backed by bundled Cloth Config. */
    public static boolean openConfigScreen(Screen parent) {
        try {
            Class<?> providerType = Class.forName("net.xolt.freecam.config.gui.ConfigScreenProvider");
            Object provider = providerType.getMethod("provider").invoke(null);
            Object result = providerType.getMethod("getConfigScreen", Screen.class).invoke(provider, parent);
            if (result instanceof Screen configScreen) {
                Minecraft.getInstance().setScreen(configScreen);
                return true;
            }
            return false;
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }
}
