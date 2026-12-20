package net.reentityoutliner.config;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;

import java.lang.reflect.Method;
import java.util.Optional;

/** Bridge into the ChestESP code that has been flattened into BetterHitreg. */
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
            return Boolean.TRUE.equals(instance.getClass().getMethod("isEnabled").invoke(instance));
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    public static boolean setEnabled(boolean enabled) {
        try {
            Object instance = getInstance();
            if (instance == null) {
                return false;
            }
            instance.getClass().getMethod("setEnabled", boolean.class).invoke(instance, enabled);
            return isEnabled() == enabled;
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    /** Opens the original full ChestESP settings screen without Mod Menu. */
    public static boolean openConfigScreen(Screen parent) {
        try {
            Class<?> configType = Class.forName("net.wimods.chestesp.ChestEspConfig");
            Class<?> clientApi = Class.forName("me.shedaniel.autoconfig.AutoConfigClient");
            Object result = clientApi.getMethod("getConfigScreen", Class.class, Screen.class)
                    .invoke(null, configType, parent);
            if (result instanceof Optional<?> optional && optional.isPresent()
                    && optional.get() instanceof Screen screen) {
                Minecraft.getInstance().setScreen(screen);
                return true;
            }
            return false;
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }
}
