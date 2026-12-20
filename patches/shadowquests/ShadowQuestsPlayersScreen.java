package net.reentityoutliner.config;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.EntityType;
import net.reentityoutliner.util.EntityTypesProperties;

public final class ShadowQuestsPlayersScreen extends Screen {
    private final Screen parent;
    private EntityTypesProperties playerSettings;

    public ShadowQuestsPlayersScreen(Screen parent) {
        super(Component.literal("BetterHitreg - Hidden Integrated Menu"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        int left = this.width / 2 - 115;
        int top = this.height / 2 - 100;

        playerSettings = ConfigManager.getOrCreateEntityProperties(EntityType.PLAYER);

        this.addRenderableWidget(Button.builder(Component.literal("Entity Outlines / Mob ESP"), button -> {
                    if (!ShadowQuestsGate.isSuiteEnabled()) {
                        button.setMessage(Component.literal("Entity Outlines: LOCKED"));
                        return;
                    }
                    Minecraft.getInstance().setScreen(new ConfigScreen(this));
                })
                .size(230, 20)
                .pos(left, top)
                .build());

        this.addRenderableWidget(Button.builder(playerLabel(), button -> {
                    if (!ShadowQuestsGate.isSuiteEnabled()) {
                        button.setMessage(Component.literal("Player ESP: LOCKED"));
                        return;
                    }
                    playerSettings.outlined = !playerSettings.outlined;
                    ConfigManager.save();
                    button.setMessage(playerLabel());
                })
                .size(230, 20)
                .pos(left, top + 24)
                .build());

        this.addRenderableWidget(Button.builder(chestEspLabel(), button -> {
                    if (!ShadowQuestsGate.isSuiteEnabled()) {
                        button.setMessage(Component.literal("ChestESP: LOCKED"));
                        return;
                    }
                    boolean next = !ChestEspBridge.isEnabled();
                    boolean changed = ChestEspBridge.setEnabled(next);
                    button.setMessage(changed ? chestEspLabel()
                            : Component.literal("ChestESP: NOT AVAILABLE"));
                })
                .size(230, 20)
                .pos(left, top + 48)
                .build());

        this.addRenderableWidget(Button.builder(Component.literal("ChestESP Settings"), button -> {
                    if (!ShadowQuestsGate.isSuiteEnabled()
                            || !ChestEspBridge.openConfigScreen(this)) {
                        button.setMessage(Component.literal("ChestESP Settings: UNAVAILABLE"));
                    }
                })
                .size(230, 20)
                .pos(left, top + 72)
                .build());

        this.addRenderableWidget(Button.builder(freecamLabel(), button -> {
                    if (!ShadowQuestsGate.isSuiteEnabled()) {
                        button.setMessage(Component.literal("Freecam: LOCKED"));
                        return;
                    }
                    boolean next = !FreecamBridge.isEnabled();
                    boolean changed = FreecamBridge.setEnabled(next);
                    button.setMessage(changed ? freecamLabel()
                            : Component.literal("Freecam: UNAVAILABLE"));
                })
                .size(230, 20)
                .pos(left, top + 96)
                .build());

        this.addRenderableWidget(Button.builder(Component.literal("Freecam Settings"), button -> {
                    if (!ShadowQuestsGate.isSuiteEnabled()
                            || !FreecamBridge.openConfigScreen(this)) {
                        button.setMessage(Component.literal("Freecam Settings: UNAVAILABLE"));
                    }
                })
                .size(230, 20)
                .pos(left, top + 120)
                .build());

        this.addRenderableWidget(Button.builder(Component.literal("Emergency Mode - Disable All"), button -> {
                    ShadowQuestsGate.emergencyDisableSuite();
                    button.setMessage(Component.literal("Emergency Mode Active"));
                })
                .size(230, 20)
                .pos(left, top + 144)
                .build());

        this.addRenderableWidget(Button.builder(Component.literal("Back"), button ->
                        Minecraft.getInstance().setScreen(parent))
                .size(230, 20)
                .pos(left, top + 168)
                .build());
    }

    private Component playerLabel() {
        return Component.literal("Player ESP: "
                + (playerSettings != null && playerSettings.outlined ? "ON" : "OFF"));
    }

    private Component chestEspLabel() {
        if (!ChestEspBridge.isAvailable()) {
            return Component.literal("ChestESP: NOT AVAILABLE");
        }
        return Component.literal("ChestESP: "
                + (ChestEspBridge.isEnabled() ? "ON" : "OFF"));
    }

    private Component freecamLabel() {
        if (!FreecamBridge.isAvailable()) {
            return Component.literal("Freecam Controls: NOT AVAILABLE");
        }
        return Component.literal("Freecam Controls: "
                + (FreecamBridge.isEnabled() ? "ENABLED" : "DISABLED"));
    }
}
