package you.jass.betterhitreg;

import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.xolt.freecam.config.ModBindings;
import you.jass.betterhitreg.mixin.FreecamStateAccessor;
import you.jass.betterhitreg.mixin.KeyMappingAccessor;

import java.util.Map;

/** Integrates Freecam's controls with the feature toggle in BetterHitreg's hidden menu. */
public final class FreecamIntegration {
    private static boolean initialized;
    private static Boolean appliedEnabled;

    private FreecamIntegration() {
    }

    /** Called at the end of FreecamFabric's original client initialization. */
    public static synchronized void onFreecamInitialized() {
        initialized = true;
        applyBindings(AddonGate.isFeatureFreecamEnabled());
    }

    /** Enables or removes Freecam's key mappings when the hidden-menu feature switch changes. */
    public static synchronized void setBindingsEnabled(boolean enabled) {
        if (initialized) {
            applyBindings(enabled);
        }
    }

    /** Restores the actual player camera/input state without using the user-facing toggle. */
    public static synchronized void forceDisable() {
        if (FreecamStateAccessor.betterhitreg$isTripodEnabled()) {
            FreecamStateAccessor.betterhitreg$onDisableTripod();
            FreecamStateAccessor.betterhitreg$setTripodEnabled(false);
            FreecamStateAccessor.betterhitreg$onDisabled();
        } else if (FreecamStateAccessor.betterhitreg$isFreecamEnabled()) {
            FreecamStateAccessor.betterhitreg$onDisableFreecam();
            FreecamStateAccessor.betterhitreg$setFreecamEnabled(false);
            FreecamStateAccessor.betterhitreg$onDisabled();
        }
    }

    private static void applyBindings(boolean enabled) {
        if (appliedEnabled != null && appliedEnabled == enabled) {
            return;
        }

        if (enabled) {
            ModBindings.forEach(KeyMappingHelper::registerKeyMapping);
        } else {
            forceDisable();
            Map<String, KeyMapping> mappings = KeyMappingAccessor.betterhitreg$getAll();
            mappings.keySet().removeIf(id -> id.startsWith("key.freecam."));
        }

        KeyMapping.resetMapping();
        appliedEnabled = enabled;
    }
}
