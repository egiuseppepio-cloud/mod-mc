package you.jass.betterhitreg.mixin;

import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import you.jass.betterhitreg.AddonGate;
import you.jass.betterhitreg.FreecamIntegration;

/** Freecam runs only when its own switch inside the hidden menu is enabled. */
@Mixin(targets = "net.xolt.freecam.Freecam")
public abstract class FreecamGateMixin {
    @Inject(method = "preTick", at = @At("HEAD"), cancellable = true)
    private static void betterhitreg$guardPreTick(Minecraft client, CallbackInfo ci) {
        if (!AddonGate.isFeatureFreecamEnabled()) {
            FreecamIntegration.forceDisable();
            ci.cancel();
        }
    }

    @Inject(method = "postTick", at = @At("HEAD"), cancellable = true)
    private static void betterhitreg$guardPostTick(Minecraft client, CallbackInfo ci) {
        if (!AddonGate.isFeatureFreecamEnabled()) {
            FreecamIntegration.forceDisable();
            ci.cancel();
        }
    }

    @Inject(method = "toggle", at = @At("HEAD"), cancellable = true)
    private static void betterhitreg$guardToggle(CallbackInfo ci) {
        if (!AddonGate.isFeatureFreecamEnabled()) {
            FreecamIntegration.forceDisable();
            ci.cancel();
        }
    }

    @Inject(method = "activateTripodHandler", at = @At("HEAD"), cancellable = true)
    private static void betterhitreg$guardTripodActivation(CallbackInfoReturnable<Boolean> cir) {
        if (!AddonGate.isFeatureFreecamEnabled()) {
            cir.setReturnValue(false);
        }
    }

    @Inject(method = "resetTripodHandler", at = @At("HEAD"), cancellable = true)
    private static void betterhitreg$guardTripodReset(CallbackInfoReturnable<Boolean> cir) {
        if (!AddonGate.isFeatureFreecamEnabled()) {
            cir.setReturnValue(false);
        }
    }

    @Inject(method = "switchControls", at = @At("HEAD"), cancellable = true)
    private static void betterhitreg$guardControlSwitch(CallbackInfo ci) {
        if (!AddonGate.isFeatureFreecamEnabled()) {
            ci.cancel();
        }
    }

    @Inject(method = "toggleOutline", at = @At("HEAD"), cancellable = true)
    private static void betterhitreg$guardOutlineToggle(CallbackInfo ci) {
        if (!AddonGate.isFeatureFreecamEnabled()) {
            ci.cancel();
        }
    }
}
