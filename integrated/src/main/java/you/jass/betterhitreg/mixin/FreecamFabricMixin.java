package you.jass.betterhitreg.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import you.jass.betterhitreg.AddonGate;
import you.jass.betterhitreg.FreecamIntegration;

/** Removes Freecam key mappings immediately after its normal client setup. */
@Mixin(targets = "net.xolt.freecam.fabric.FreecamFabric")
public abstract class FreecamFabricMixin {
    @Inject(method = "onInitializeClient", at = @At("TAIL"))
    private void betterhitreg$applyInitialGate(CallbackInfo ci) {
        FreecamIntegration.onFreecamInitialized();
        FreecamIntegration.setBindingsEnabled(AddonGate.isEnabled());
    }
}
