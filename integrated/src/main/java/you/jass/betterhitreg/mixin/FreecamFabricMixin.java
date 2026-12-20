package you.jass.betterhitreg.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import you.jass.betterhitreg.FreecamIntegration;

/** Applies the BetterHitreg Freecam feature state after Freecam registers its native controls. */
@Mixin(targets = "net.xolt.freecam.fabric.FreecamFabric")
public abstract class FreecamFabricMixin {
    @Inject(method = "onInitializeClient", at = @At("TAIL"))
    private void betterhitreg$initializeIntegratedFreecam(CallbackInfo ci) {
        FreecamIntegration.onFreecamInitialized();
    }
}
