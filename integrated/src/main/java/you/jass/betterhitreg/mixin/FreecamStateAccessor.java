package you.jass.betterhitreg.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;
import org.spongepowered.asm.mixin.gen.Invoker;

@Mixin(targets = "net.xolt.freecam.Freecam")
public interface FreecamStateAccessor {
    @Accessor("freecamEnabled")
    static boolean betterhitreg$isFreecamEnabled() {
        throw new AssertionError("Mixin accessor");
    }

    @Accessor("freecamEnabled")
    static void betterhitreg$setFreecamEnabled(boolean enabled) {
        throw new AssertionError("Mixin accessor");
    }

    @Accessor("tripodEnabled")
    static boolean betterhitreg$isTripodEnabled() {
        throw new AssertionError("Mixin accessor");
    }

    @Accessor("tripodEnabled")
    static void betterhitreg$setTripodEnabled(boolean enabled) {
        throw new AssertionError("Mixin accessor");
    }

    @Invoker("onDisableFreecam")
    static void betterhitreg$onDisableFreecam() {
        throw new AssertionError("Mixin invoker");
    }

    @Invoker("onDisableTripod")
    static void betterhitreg$onDisableTripod() {
        throw new AssertionError("Mixin invoker");
    }

    @Invoker("onDisabled")
    static void betterhitreg$onDisabled() {
        throw new AssertionError("Mixin invoker");
    }
}
