package you.jass.betterhitreg.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.Renderable;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.narration.NarratableEntry;
import net.minecraft.client.gui.screens.Screen;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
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
import you.jass.betterhitreg.ui.UIUtils;

import java.awt.Color;
import java.lang.reflect.Constructor;
import java.util.List;

/** Adds two access switches and their hidden 9x9 entry point to BetterHitreg Custom Settings. */
@Mixin(targets = "you.jass.betterhitreg.ui.UIScreen")
public abstract class IntegratedSuiteSettingsMixin {
    @Shadow @Final private List<UIElement> widgets;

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

        // Keep the 9x9 entry inside the custom widget layer. UIScreen draws its
        // custom panel after vanilla Screen widgets, which would otherwise cover
        // a native Button registered through Screen.addRenderableWidget().
        int hiddenX = Math.max(4, Math.min(centerX + 160, screen.width - 13));
        int hiddenY = Math.max(4, Math.min(centerY + 155, screen.height - 13));
        widgets.add(new UIElement() {
            @Override
            public void render(Object renderer, int mouseX, int mouseY) {
                if (!AddonGate.isAccessUnlocked()) {
                    return;
                }
                boolean hovered = mouseX >= hiddenX && mouseX < hiddenX + 9
                        && mouseY >= hiddenY && mouseY < hiddenY + 9;
                UIUtils.drawRectangle(renderer, hiddenX, hiddenY, 9, 9,
                        hovered ? Style.HIGHLIGHTED.color() : Style.BORDER.color());
                UIUtils.renderOutline(renderer, hiddenX, hiddenY, 9, 9,
                        hovered ? Style.TEXT.color() : Style.HIGHLIGHTED.color());
                if (hovered) {
                    UIUtils.drawRectangle(renderer, hiddenX + 2, hiddenY + 2, 5, 5,
                            Style.TEXT.color());
                }
            }

            @Override
            public boolean mouseClicked(double mouseX, double mouseY, int button) {
                if (button == 0 && AddonGate.isAccessUnlocked()
                        && mouseX >= hiddenX && mouseX < hiddenX + 9
                        && mouseY >= hiddenY && mouseY < hiddenY + 9) {
                    betterhitreg$openHiddenMenu(screen);
                    return true;
                }
                return false;
            }

            @Override
            public boolean mouseDragged(double mouseX, double mouseY, int button,
                                        double deltaX, double deltaY) {
                return false;
            }

            @Override
            public boolean mouseReleased(double mouseX, double mouseY, int button) {
                return false;
            }
        });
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
