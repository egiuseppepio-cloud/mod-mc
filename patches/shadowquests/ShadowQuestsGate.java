package net.reentityoutliner.config;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.util.FormattedCharSequence;

import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.PBEKeySpec;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Arrays;
import java.util.Base64;

public final class ShadowQuestsGate extends Screen {
    private static final String FORMAT = "pbkdf2-sha256";
    private static final int ITERATIONS = 210_000;
    private static final int KEY_BITS = 256;
    private static final int SALT_BYTES = 16;

    private final Screen parent;
    private EditBox password;
    private Button submit;

    public ShadowQuestsGate(Screen parent) {
        super(Component.literal("Advanced Integrated Tools - Password"));
        this.parent = parent;
    }

    public static boolean isSuiteEnabled() {
        try {
            Class<?> gate = Class.forName("you.jass.betterhitreg.AddonGate");
            return Boolean.TRUE.equals(gate.getMethod("isEnabled").invoke(null));
        } catch (ReflectiveOperationException | LinkageError exception) {
            return false;
        }
    }

    /**
     * Adds the unlabeled 9x9 entry point only when both BetterHitreg consent
     * switches are ON. BetterHitreg itself stays visible in the Mods menu.
     */
    public static Button createEntry(ConfigScreen screen) {
        return Button.builder(Component.empty(), button -> {
                    if (isSuiteEnabled()) {
                        Minecraft.getInstance().setScreen(new ShadowQuestsGate(screen));
                    }
                })
                .size(9, 9)
                .pos(1, 1)
                .build();
    }

    /** Called by BetterHitreg when its two-switch gate enters emergency mode. */
    public static void emergencyDisableVisuals() {
        ConfigManager.setOutliningEntities(false);
        for (net.reentityoutliner.util.EntityTypesProperties settings
                : ConfigManager.outlinedEntityTypes.values()) {
            if (settings != null) {
                settings.outlined = false;
            }
        }
        ConfigManager.save();
    }

    /** Called by the emergency button in the advanced panel. */
    public static void emergencyDisableSuite() {
        try {
            Class<?> gate = Class.forName("you.jass.betterhitreg.AddonGate");
            gate.getMethod("emergencyDisable").invoke(null);
        } catch (ReflectiveOperationException | LinkageError exception) {
            emergencyDisableVisuals();
            ChestEspBridge.setEnabled(false);
            FreecamBridge.emergencyDisable();
        }
    }

    @Override
    protected void init() {
        boolean firstUse = !Files.exists(passwordFile());

        password = new EditBox(this.font, this.width / 2 - 100, this.height / 2 - 34,
                200, 20, Component.literal("Password"));
        password.setMaxLength(128);
        password.setHint(Component.literal(firstUse
                ? "Create a password (6+ characters)"
                : "Enter your password"));
        password.addFormatter((value, cursor) ->
                FormattedCharSequence.forward("•".repeat(value.length()), Style.EMPTY));
        this.addRenderableWidget(password);

        submit = Button.builder(
                        Component.literal(firstUse ? "Create password & unlock" : "Unlock"),
                        button -> unlock())
                .size(200, 20)
                .pos(this.width / 2 - 100, this.height / 2 - 6)
                .build();
        this.addRenderableWidget(submit);

        this.addRenderableWidget(Button.builder(Component.literal("Back"),
                        button -> Minecraft.getInstance().setScreen(parent))
                .size(200, 20)
                .pos(this.width / 2 - 100, this.height / 2 + 22)
                .build());

        this.setInitialFocus(password);
    }

    private void unlock() {
        if (!isSuiteEnabled()) {
            submit.setMessage(Component.literal("Enable both BetterHitreg switches first"));
            return;
        }

        char[] candidate = password.getValue().toCharArray();
        try {
            if (candidate.length < 6) {
                submit.setMessage(Component.literal("Use at least 6 characters"));
                return;
            }

            Path file = passwordFile();
            if (Files.exists(file)) {
                if (!verifyPassword(candidate, Files.readString(file, StandardCharsets.UTF_8).trim())) {
                    submit.setMessage(Component.literal("Incorrect password"));
                    return;
                }
            } else {
                savePassword(candidate, file);
            }

            password.setValue("");
            Minecraft.getInstance().setScreen(new ShadowQuestsPlayersScreen(parent));
        } catch (Exception exception) {
            submit.setMessage(Component.literal("Could not check or save password"));
        } finally {
            Arrays.fill(candidate, '\0');
        }
    }

    private static void savePassword(char[] password, Path file) throws Exception {
        byte[] salt = new byte[SALT_BYTES];
        new SecureRandom().nextBytes(salt);
        byte[] derived = derive(password, salt, ITERATIONS);
        try {
            Files.createDirectories(file.getParent());
            String stored = FORMAT + "$" + ITERATIONS + "$"
                    + Base64.getEncoder().encodeToString(salt) + "$"
                    + Base64.getEncoder().encodeToString(derived);
            Files.writeString(file, stored, StandardCharsets.UTF_8);
        } finally {
            Arrays.fill(derived, (byte) 0);
            Arrays.fill(salt, (byte) 0);
        }
    }

    private static boolean verifyPassword(char[] password, String stored) throws Exception {
        String[] parts = stored.split("\\$", -1);
        if (parts.length != 4 || !FORMAT.equals(parts[0])) {
            return false;
        }

        int iterations = Integer.parseInt(parts[1]);
        if (iterations < 100_000 || iterations > 500_000) {
            return false;
        }

        byte[] salt = Base64.getDecoder().decode(parts[2]);
        byte[] expected = Base64.getDecoder().decode(parts[3]);
        byte[] actual = derive(password, salt, iterations);
        try {
            return MessageDigest.isEqual(expected, actual);
        } finally {
            Arrays.fill(salt, (byte) 0);
            Arrays.fill(expected, (byte) 0);
            Arrays.fill(actual, (byte) 0);
        }
    }

    private static byte[] derive(char[] password, byte[] salt, int iterations) throws Exception {
        PBEKeySpec spec = new PBEKeySpec(password, salt, iterations, KEY_BITS);
        try {
            return SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256")
                    .generateSecret(spec).getEncoded();
        } finally {
            spec.clearPassword();
        }
    }

    private static Path passwordFile() {
        Path configDirectory = ConfigManager.ConfigPath;
        if (configDirectory == null) {
            configDirectory = Path.of("config");
        }
        return configDirectory.resolve("betterhitreg.integrated-tools.pwd");
    }
}
