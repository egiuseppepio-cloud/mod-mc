package you.jass.betterhitreg.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.components.Renderable;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.narration.NarratableEntry;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.gen.Invoker;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Constant;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyConstant;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import you.jass.betterhitreg.AddonGate;
import you.jass.betterhitreg.settings.Settings;
import you.jass.betterhitreg.settings.Style;
import you.jass.betterhitreg.ui.UICheckbox;
import you.jass.betterhitreg.ui.UIElement;
import you.jass.betterhitreg.ui.UILabel;
import you.jass.betterhitreg.ui.UITheme;

import java.awt.Color;
import java.lang.reflect.Constructor;
import java.util.List;

/** Adds two access switches and their hidden 9x9 entry point to BetterHitreg Custom Settings. */
@Mixin(targets = "you.jass.betterhitreg.ui.UIScreen")
public abstract class IntegratedSuiteSettingsMixin {
    @Shadow @Final private List<UIElement> widgets;

    @Invoker("addRenderableWidget")
    protected abstract <T extends GuiEventListener & Renderable & NarratableEntry> T
            betterhitreg$addRenderableWidget(T widget);

    @Unique
    private Button betterhitreg$hiddenMenuButton;

    @ModifyConstant(method = "init", constant = @Constant(intValue = 260))
    private int betterhitreg$expandSettingsPanel(int original) {
        return 340;
    }

    @Inject(method = "init", at = @At("TAIL"))
    private void betterhitreg$addIntegratedSuiteSwitches(CallbackInfo ci) {
        Screen screen = (Screen) (Object) this;
        int centerX = screen.width / 2;
        int centerY = screen.height / 2;

        Color border = Style.BORDER.color();
        Color text = Style.TEXT.color();
        Color hovered = Style.HOVERED.color();
        Color highlighted = Style.HIGHLIGHTED.color();

        UITheme checkboxTheme = new UITheme(
                border, border, text, hovered, highlighted
        );
        UITheme categoryTheme = new UITheme(
                border, border, border, border, border
        );

        widgets.add(new UILabel(
                centerX - 155,
                centerY + 122,
                Minecraft.getInstance().font,
                "Integrated Add-ons",
                categoryTheme,
                false,
                false
        ));

        widgets.add(new UICheckbox(
                centerX - 155,
                centerY + 142,
                10,
                180,
                Minecraft.getInstance().font,
                "Enable Integrated Add-ons",
                checkboxTheme,
                true,
                Settings.getBoolean(AddonGate.ENABLE_KEY),
                checked -> {
                    Settings.setBoolean(AddonGate.ENABLE_KEY, checked);
                    AddonGate.onSettingsChanged();
                    betterhitreg$refreshHiddenMenuButton();
                }
        ));

        widgets.add(new UICheckbox(
                centerX - 155,
                centerY + 160,
                10,
                180,
                Minecraft.getInstance().font,
                "Confirm Server Permission",
                checkboxTheme,
                true,
                Settings.getBoolean(AddonGate.SERVER_PERMISSION_KEY),
                checked -> {
                    Settings.setBoolean(AddonGate.SERVER_PERMISSION_KEY, checked);
                    AddonGate.onSettingsChanged();
                    betterhitreg$refreshHiddenMenuButton();
                }
        ));

        betterhitreg$hiddenMenuButton = Button.builder(Component.empty(),
                        button -> betterhitreg$openHiddenMenu(screen))
                .size(9, 9)
                .pos(centerX + 165, centerY + 158)
                .build();
        betterhitreg$refreshHiddenMenuButton();
        betterhitreg$addRenderableWidget(betterhitreg$hiddenMenuButton);
    }

    @Unique
    private void betterhitreg$refreshHiddenMenuButton() {
        if (betterhitreg$hiddenMenuButton != null) {
            betterhitreg$hiddenMenuButton.visible = AddonGate.isAccessUnlocked();
            betterhitreg$hiddenMenuButton.active = AddonGate.isAccessUnlocked();
        }
    }

    @Unique
    private void betterhitreg$openHiddenMenu(Screen parent) {
        if (!AddonGate.isAccessUnlocked()) {
            return;
        }
        try {
            Class<?> gate = Class.forName("net.reentityoutliner.config.ShadowQuestsGate");
            Constructor<?> constructor = gate.getConstructor(Screen.class);
            Minecraft.getInstance().setScreen((Screen) constructor.newInstance(parent));
        } catch (ReflectiveOperationException | LinkageError exception) {
            System.err.println("[BetterHitreg] Could not open integrated hidden menu: " + exception);
        }
    }
}
