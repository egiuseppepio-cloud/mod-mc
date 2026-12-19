package you.jass.betterhitreg.mixin;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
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
import you.jass.betterhitreg.ui.UIScreen;

import java.awt.Color;
import java.util.List;

/** Adds the two independent consent switches to BetterHitreg's existing UI. */
@Mixin(UIScreen.class)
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
                }
        ));
    }
}
