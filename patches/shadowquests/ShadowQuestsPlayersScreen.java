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
    private Button toggle;

    public ShadowQuestsPlayersScreen(Screen parent) {
        super(Component.literal("ShadowQuests · Hidden players"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        playerSettings = ConfigManager.getOrCreateEntityProperties(EntityType.PLAYER);

        this.addRenderableWidget(Button.builder(stateLabel(), button -> {
                    playerSettings.outlined = !playerSettings.outlined;
                    ConfigManager.save();
                    button.setMessage(stateLabel());
                })
                .size(230, 22)
                .pos(this.width / 2 - 115, this.height / 2 - 12)
                .build());

        this.addRenderableWidget(Button.builder(Component.literal("Back"), button ->
                        Minecraft.getInstance().setScreen(parent))
                .size(200, 20)
                .pos(this.width / 2 - 100, this.height / 2 + 20)
                .build());
    }

    private Component stateLabel() {
        return Component.literal("Player outlines: "
                + (playerSettings != null && playerSettings.outlined ? "ON" : "OFF"));
    }
}
