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
        super(Component.literal("ShadowQuests - Advanced Visual Tools"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        playerSettings = ConfigManager.getOrCreateEntityProperties(EntityType.PLAYER);
        int left = this.width / 2 - 115;
        int top = this.height / 2 - 58;

        this.addRenderableWidget(Button.builder(playerLabel(), button -> {
                    playerSettings.outlined = !playerSettings.outlined;
                    ConfigManager.save();
                    button.setMessage(playerLabel());
                })
                .size(230, 22)
                .pos(left, top)
                .build());

        this.addRenderableWidget(Button.builder(chestEspLabel(), button -> {
                    boolean next = !ChestEspBridge.isEnabled();
                    boolean changed = ChestEspBridge.setEnabled(next);
                    button.setMessage(changed ? chestEspLabel()
                            : Component.literal("ChestESP: NOT AVAILABLE"));
                })
                .size(230, 22)
                .pos(left, top + 28)
                .build());

        this.addRenderableWidget(Button.builder(Component.literal("Emergency Disable All"), button -> {
                    ConfigManager.setOutliningEntities(false);
                    for (EntityTypesProperties settings : ConfigManager.outlinedEntityTypes.values()) {
                        if (settings != null) {
                            settings.outlined = false;
                        }
                    }
                    ConfigManager.save();

                    boolean chestEspStopped = ChestEspBridge.setEnabled(false);
                    button.setMessage(Component.literal(chestEspStopped
                            ? "All Visual Tools Disabled"
                            : "Visual Tools Disabled (ChestESP unavailable)"));
                })
                .size(230, 22)
                .pos(left, top + 58)
                .build());

        this.addRenderableWidget(Button.builder(Component.literal("Back"), button ->
                        Minecraft.getInstance().setScreen(parent))
                .size(230, 20)
                .pos(left, top + 90)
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
}
