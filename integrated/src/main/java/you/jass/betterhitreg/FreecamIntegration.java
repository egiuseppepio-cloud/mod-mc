package you.jass.betterhitreg;

import net.fabricmc.fabric.api.client.keymapping.v1.KeyMappingHelper;
import net.minecraft.client.KeyMapping;
import net.xolt.freecam.config.ModBindings;
import you.jass.betterhitreg.mixin.FreecamStateAccessor;
import you.jass.betterhitreg.mixin.KeyMappingAccessor;

import java.util.Map;

/**
 * Keeps Freecam's controls out of Minecraft's Controls screen while the
 * BetterHitreg two-switch gate is closed. The upstream Freecam JAR is not
 * modified; this class coordinates its public key binding API.
 */
public final class FreecamIntegration {
    private static boolean freecamInitialized;
    private static boolean requestedEnabled;
    private static Boolean appliedEnabled;

    private FreecamIntegration() {
    }

    /** Called by a Mixin at the end of FreecamFabric.onInitializeClient(). */
    public static synchronized void onFreecamInitialized() {
        freecamInitialized = true;
        requestedEnabled = AddonGate.isEnabled();

        // Freecam's original entrypoint registered the key mappings immediately
        // before this TAIL injection. Keep them if the gate is open; otherwise
        // remove them now. Future re-enables register the same memoized objects.
        if (requestedEnabled) {
            KeyMapping.resetMapping();
            appliedEnabled = true;
        } else {
            applyBindings(false);
        }
    }

    /** Called by AddonGate whenever either consent switch changes. */
    public static synchronized void setBindingsEnabled(boolean enabled) {
        requestedEnabled = enabled;
        if (freecamInitialized) {
            applyBindings(enabled && AddonGate.isEnabled());
        }
    }

    /**
     * Restore the original camera/player state through Freecam's own private
     * shutdown callbacks. This also works when a server restriction would
     * otherwise reject Freecam.toggle().
     */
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
            // ModBindings returns the same memoized mapping instances that the
            // upstream Freecam entrypoint initially registered.
            ModBindings.forEach(KeyMappingHelper::registerKeyMapping);
        } else {
            Map<String, KeyMapping> mappings = KeyMappingAccessor.betterhitreg$getAll();
            mappings.keySet().removeIf(id -> id.startsWith("key.freecam."));
        }

        KeyMapping.resetMapping();
        appliedEnabled = enabled;
    }
}
