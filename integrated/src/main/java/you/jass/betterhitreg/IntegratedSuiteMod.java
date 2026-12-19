package you.jass.betterhitreg;

import net.fabricmc.api.ModInitializer;

/** Starts the fail-closed gate after BetterHitreg's own settings have initialized. */
public final class IntegratedSuiteMod implements ModInitializer {
    @Override
    public void onInitialize() {
        AddonGate.initialize();
    }
}
