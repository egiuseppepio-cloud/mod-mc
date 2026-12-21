#!/usr/bin/env python3
"""Port the pinned BetterHitreg v1.0.7 source to MC 26.1 and apply stability fixes."""
from pathlib import Path
import json
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "betterhitreg-source").resolve()


def replace_once(relative_path: str, old: str, new: str) -> None:
    path = ROOT / relative_path
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise SystemExit(
            f"{relative_path}: expected exactly one occurrence of {old!r}, found {count}"
        )
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Build the release source against the exact Fabric/Minecraft line used by the profile.
replace_once("gradle.properties", "mod_version=1.0.7+26.2", "mod_version=1.0.7+26.1")
replace_once("gradle.properties", "minecraft_version=26.2", "minecraft_version=26.1")
replace_once("gradle.properties", "loader_version=0.19.0", "loader_version=0.20.1")
replace_once("gradle.properties", "fabric_version=0.157.0+26.2", "fabric_version=0.155.3+26.1.2")
replace_once("build.gradle", "minecraftVersion = '26.2'", "minecraftVersion = '26.1'")
replace_once("build.gradle", "loaderVersion = '0.19.0'", "loaderVersion = '0.20.1'")

settings = "src/main/java/you/jass/betterhitreg/settings/Settings.java"
replace_once(
    settings,
    """        for (Style style : Style.values()) {""",
    """        // Integrated suite settings are first-class persisted properties, not transient extras.
        categories.put("integratedTools", "toggle");
        defaults.setProperty("integratedTools", "false");
        categories.put("integratedEmergencyMode", "toggle");
        defaults.setProperty("integratedEmergencyMode", "false");
        categories.put("confirmServerPermission", "toggle");
        defaults.setProperty("confirmServerPermission", "false");
        categories.put("integratedFreecam", "toggle");
        defaults.setProperty("integratedFreecam", "false");
        categories.put("integratedGateV2Migrated", "toggle");
        defaults.setProperty("integratedGateV2Migrated", "false");

        for (Style style : Style.values()) {""",
)
replace_once(
    settings,
    """    public static int getHitreg() {
        return Integer.parseInt(get("hitreg"));
    }""",
    """    public static int getHitreg() {
        return Math.max(0, Math.min(5000, getInt("hitreg")));
    }""",
)
replace_once(
    settings,
    """                writeCategory(writer, "Configure", grouped.get("configure"));
                writeCategory(writer, "Render", grouped.get("render"));
                writeCategory(writer, "UI", grouped.get("ui"));
                writeCategory(writer, "Tracked", grouped.get("tracked"));
                writeCategory(writer, "Toggle", grouped.get("toggle"));""",
    """                // Serialize every category, including BetterHitreg's integrated-suite switches.
                for (String category : new TreeSet<>(grouped.keySet())) {
                    String title = Character.toUpperCase(category.charAt(0)) + category.substring(1);
                    writeCategory(writer, title, grouped.get(category));
                }""",
)

style = "src/main/java/you/jass/betterhitreg/settings/Style.java"
replace_once(
    style,
    """    public void set(String hex, int opacity) {
        this.hex = hex;
        this.opacity = opacity;""",
    """    public void set(String hex, int opacity) {
        if (hex == null || !hex.matches("(?i)[0-9a-f]{6}")) {
            throw new IllegalArgumentException("Color must be six hexadecimal digits");
        }
        this.hex = hex.toUpperCase(java.util.Locale.ROOT);
        this.opacity = Math.max(0, Math.min(255, opacity));""",
)
replace_once(
    style,
    "Settings.setInt(opacityKey(), opacity);",
    "Settings.setInt(opacityKey(), this.opacity);",
)

replace_once(
    style,
    """    public static void updateAll() {
        for (Style style : Style.values()) style.update();
    }""",
    """    public static void updateAll() {
        for (Style style : Style.values()) {
            String savedHex = Settings.get(style.colorKey());
            if (savedHex != null && savedHex.matches("(?i)[0-9a-f]{6}")) {
                style.hex = savedHex.toUpperCase(java.util.Locale.ROOT);
            }
            style.opacity = Math.max(0, Math.min(255, Settings.getInt(style.opacityKey())));
            style.update();
        }
    }""",
)

setting = "src/main/java/you/jass/betterhitreg/settings/Setting.java"
replace_once(
    setting,
    """    public double get() {
        return Settings.getDouble(key);
    }""",
    """    public double get() {
        double value = Settings.getDouble(key);
        if (!Double.isFinite(value)) {
            value = Double.parseDouble(defaultValue);
        }
        return switch (this) {
            case GRID_SIZE -> Math.max(0, Math.min(128, value));
            case GRID_RANGE -> Math.max(1, Math.min(128, value));
            case APPROACH_HITBOX_RANGE -> Math.max(1, Math.min(64, value));
            case SOUND_RECENCY_THRESHOLD -> Math.max(0, Math.min(1000, value));
            case MUFFLE_AMOUNT, SHARPEN_AMOUNT -> Math.max(0, Math.min(1, value));
            case METRONOME -> Math.max(0, Math.min(1200, value));
            default -> value;
        };
    }""",
)

commands = "src/main/java/you/jass/betterhitreg/settings/Commands.java"
replace_once(
    commands,
    """    public static int setHitreg(int hitreg) {
        if (hitreg < 0) hitreg = 0;""",
    """    public static int setHitreg(int hitreg) {
        hitreg = Math.max(0, Math.min(5000, hitreg));""",
)
replace_once(
    commands,
    """    public static int setMuffle(int muffle) {
        if (muffle <= 0) {""",
    """    public static int setMuffle(int muffle) {
        muffle = Math.max(0, Math.min(100, muffle));
        if (muffle <= 0) {""",
)
replace_once(
    commands,
    """    public static int setSharpen(int sharpen) {
        if (sharpen <= 0) {""",
    """    public static int setSharpen(int sharpen) {
        sharpen = Math.max(0, Math.min(100, sharpen));
        if (sharpen <= 0) {""",
)
replace_once(
    commands,
    """    public static int setMetronome(int metronome) {
        if (metronome < 0) metronome = 0;
        if (metronome == 0) message("metronome §cdisabled", "/hitreg metronome");
        else message("metronome §7set to §f" + metronome + " §7ticks (" + (metronome * 50) + "ms)", "/hitreg metronome " + metronome);""",
    """    public static int setMetronome(int metronome) {
        metronome = Math.max(0, Math.min(1200, metronome));
        if (metronome == 0) message("metronome §cdisabled", "/hitreg setMetronome");
        else message("metronome §7set to §f" + metronome + " §7ticks (" + (metronome * 50) + "ms)", "/hitreg setMetronome " + metronome);""",
)
replace_once(
    commands,
    """    public static int setGridSize(int size) {
        Settings.setInt("floor_grid_size", size);""",
    """    public static int setGridSize(int size) {
        size = Math.max(0, Math.min(128, size));
        Settings.setInt("floor_grid_size", size);""",
)
replace_once(
    commands,
    """    public static int setGridRange(int range) {
        Settings.setInt("floor_grid_range", range);""",
    """    public static int setGridRange(int range) {
        range = Math.max(1, Math.min(128, range));
        Settings.setInt("floor_grid_range", range);""",
)
replace_once(
    commands,
    """    public static int setSoundRecencyThreshold(int threshold) {
        Settings.setInt("sound_recency_threshold", threshold);""",
    """    public static int setSoundRecencyThreshold(int threshold) {
        threshold = Math.max(0, Math.min(1000, threshold));
        Settings.setInt("sound_recency_threshold", threshold);""",
)
replace_once(
    commands,
    """    public static int setApproachHitboxRange(int range) {
        Settings.setInt("approach_hitbox_range", range);""",
    """    public static int setApproachHitboxRange(int range) {
        range = Math.max(1, Math.min(64, range));
        Settings.setInt("approach_hitbox_range", range);""",
)
replace_once(
    commands,
    """message(style.name() + " current color: #" + style.hex() + " opacity: " + style.opacity(), "hitreg color " + style.name());""",
    """message(style.name() + " current color: #" + style.hex() + " opacity: " + style.opacity(), "/hitreg color " + style.name());""",
)
replace_once(
    commands,
    """message("Invalid hexadecimal color", "hitreg color " + style.name());""",
    """message("Invalid hexadecimal color", "/hitreg color " + style.name());""",
)
replace_once(
    commands,
    """message("Changed " + style.name() + " from #" + oldHex + " " + oldOpacity + " to #" + newHex + " " + newOpacity, "hitreg color " + style.name());""",
    """message("Changed " + style.name() + " from #" + oldHex + " " + oldOpacity + " to #" + newHex + " " + newOpacity, "/hitreg color " + style.name());""",
)

hitreg = "src/main/java/you/jass/betterhitreg/hitreg/Hitreg.java"
replace_once(
    hitreg,
    """    public static int shouldFilter;
""",
    "",
)
replace_once(
    hitreg,
    """message("fight §7took §f" + formatTime(duration) + " §7(#" + fightsThisSession + "/#" + Settings.getInt("total_fights") + ")", "/hitreg alertDelays");""",
    """message("fight §7took §f" + formatTime(duration) + " §7(#" + fightsThisSession + "/#" + Settings.getInt("total_fights") + ")", "/hitreg alertFights");""",
)
replace_once(
    hitreg,
    """message("Your §7Accuracy: §f" + Math.round((((float) yourHits / yourSwings) * 100)) + "% §7(" + yourHits + "/" + yourSwings + ")", "/hitreg alertDelays");""",
    """message("Your §7Accuracy: §f" + Math.min(100, Math.round((((float) yourHits / yourSwings) * 100))) + "% §7(" + yourHits + "/" + yourSwings + ")", "/hitreg alertFights");""",
)
replace_once(
    hitreg,
    """message("Their §7Accuracy: §f" + Math.round((((float) theirHits / theirSwings) * 100)) + "% §7(" + theirHits + "/" + theirSwings + ")", "/hitreg alertDelays");""",
    """message("Their §7Accuracy: §f" + Math.min(100, Math.round((((float) theirHits / theirSwings) * 100))) + "% §7(" + theirHits + "/" + theirSwings + ")", "/hitreg alertFights");""",
)

hit_tracker = "src/main/java/you/jass/betterhitreg/utility/HitTracker.java"
replace_once(
    hit_tracker,
    """message("§7this may have been due to shield desync", "hitreg alertGhosts");""",
    """message("§7this may have been due to shield desync", "/hitreg alertGhosts");""",
)

render = "src/main/java/you/jass/betterhitreg/utility/Render.java"
replace_once(render, "        if (step != 0) {", "        if (step > 0) {")
replace_once(
    render,
    """        int alpha = (int) (255 * (1 - fadeProgress));""",
    """        int alpha = (int) (Style.GRID.opacity() * (1 - fadeProgress));""",
)

particle = "src/main/java/you/jass/betterhitreg/mixin/ParticleMixin.java"
replace_once(
    particle,
    """        if (Toggle.HIDE_ALL_PARTICLES.toggled()) cir.setReturnValue(null);""",
    """        if (Toggle.HIDE_ALL_PARTICLES.toggled() && parameters.getType() == ParticleTypes.CRIT) cir.setReturnValue(null);""",
)

network = "src/main/java/you/jass/betterhitreg/mixin/NetworkMixin.java"
replace_once(
    network,
    """        if (Toggle.HIDE_ANIMATIONS.toggled()) return new DontAnimate(damageSource);
        else if (damageSource != null && damageSource.getEntity() != null && client.player != null && client.player.getId() == damageSource.getEntity().getId() && lastHitHandled && withinFight && System.currentTimeMillis() - lastAttack <= 1000) return new DontAnimate(damageSource);
        return damageSource;""",
    """        // Only the explicit setting suppresses damage animations. Do not blanket-hide
        // every projectile, sweep target, or other damage event during a one-second window.
        if (Toggle.HIDE_ANIMATIONS.toggled()) return new DontAnimate(damageSource);
        return damageSource;""",
)

packet = "src/main/java/you/jass/betterhitreg/utility/PacketProcessor.java"
replace_once(
    packet,
    """    private static final Queue<Sound> delayedSounds = new LinkedList<>();""",
    """    private static final Queue<Sound> delayedSounds = new java.util.concurrent.ConcurrentLinkedQueue<>();

    /** Drop delayed audio from a previous world/server before another session starts. */
    public static void clearDelayedSounds() {
        delayedSounds.clear();
    }""",
)

betterhitreg = "src/main/java/you/jass/betterhitreg/BetterHitreg.java"
replace_once(
    betterhitreg,
    """import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;""",
    """import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayConnectionEvents;""",
)
replace_once(
    betterhitreg,
    """import you.jass.betterhitreg.utility.Render;""",
    """import you.jass.betterhitreg.utility.Render;
import you.jass.betterhitreg.utility.PacketProcessor;""",
)
replace_once(
    betterhitreg,
    """        Style.updateAll();
        ClientTickEvents.START_CLIENT_TICK.register(client -> tick());""",
    """        Style.updateAll();
        ClientPlayConnectionEvents.DISCONNECT.register((handler, minecraft) -> PacketProcessor.clearDelayedSounds());
        ClientTickEvents.START_CLIENT_TICK.register(client -> tick());""",
)
# Enable the correct 26.1 main-level render callback; tolerate whitespace changes in upstream comments.
import re
render_path = ROOT / betterhitreg
render_source = render_path.read_text(encoding="utf-8")
render_source, render_count = re.subn(
    r"(?m)^\\s*//\\s*LevelRenderEvents\\.END_MAIN\\.register\\(context -> \\{\\)\\s*\\n\\s*//\\s*Render\\.render\\(context\\.gameRenderer\\(\\)\\.getMainCamera\\(\\)\\);\\s*\\n\\s*//\\s*\\}\\);",
    "        LevelRenderEvents.END_MAIN.register(context -> {\\n            Render.render(context.gameRenderer().getMainCamera());\\n        });",
    render_source,
    count=1,
)
if render_count != 1:
    raise SystemExit(f"{betterhitreg}: expected one commented 26.1 render callback, found {render_count}")
render_path.write_text(render_source, encoding="utf-8")

# Remove the coarse one-second player-damage suppression; keep explicit user setting only.
# Make the delayed-sound queue safe against disconnect cleanup and packet callbacks.
mixins = "src/main/resources/betterhitreg.mixins.json"
mixin_json = json.loads((ROOT / mixins).read_text(encoding="utf-8"))
mixin_list = mixin_json.get("mixins", [])
if mixin_list.count("SoundFilterMixin") != 0:
    raise SystemExit("SoundFilterMixin is already declared; source tree is not pristine.")
mixin_list = [name for name in mixin_list if name != "WorldMixin"]
mixin_list.append("SoundFilterMixin")
mixin_json["mixins"] = list(dict.fromkeys(mixin_list))
(ROOT / mixins).write_text(json.dumps(mixin_json, indent=2) + "\n", encoding="utf-8")

# Use a per-SoundInstance wrapper to configure the exact audio channel; no global counter.
sound_mixin = ROOT / "src/main/java/you/jass/betterhitreg/mixin/SoundMixin.java"
sound_mixin.write_text("""package you.jass.betterhitreg.mixin;

import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.sounds.SoundEngine;
import net.minecraft.sounds.SoundSource;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import you.jass.betterhitreg.settings.Toggle;
import you.jass.betterhitreg.utility.MultiVersion;

@Mixin(SoundEngine.class)
public class SoundMixin {
    @Inject(method = "play(Lnet/minecraft/client/resources/sounds/SoundInstance;)Lnet/minecraft/client/sounds/SoundEngine$PlayResult;", at = @At("HEAD"), cancellable = true)
    private void betterhitreg$silenceNonHitSounds(SoundInstance sound, CallbackInfoReturnable<SoundEngine.PlayResult> cir) {
        if (sound == null || MultiVersion.getSoundPath(sound) == null || sound.getSource() != SoundSource.PLAYERS) return;
        String path = MultiVersion.getSoundPath(sound);
        if (path.startsWith("entity.player.attack")) {
            if (Toggle.LEGACY_SOUNDS.toggled()) cir.cancel();
            return;
        }
        if (path.startsWith("entity.player.hurt")) return;
        if (Toggle.SILENCE_NON_HITS.toggled()) cir.cancel();
    }
}
""", encoding="utf-8")

filter_interface = ROOT / "src/main/java/you/jass/betterhitreg/utility/FilterableChannel.java"
filter_interface.write_text("""package you.jass.betterhitreg.utility;

/** Implemented by the Minecraft audio Channel mixin for per-sound OpenAL filters. */
public interface FilterableChannel {
    void betterhitreg$applyFilters(float muffle, float sharpen);
}
""", encoding="utf-8")

source_mixin = ROOT / "src/main/java/you/jass/betterhitreg/mixin/SourceMixin.java"
source_mixin.write_text("""package you.jass.betterhitreg.mixin;

import com.mojang.blaze3d.audio.Channel;
import org.lwjgl.openal.AL;
import org.lwjgl.openal.AL10;
import org.lwjgl.openal.EXTEfx;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import you.jass.betterhitreg.utility.FilterableChannel;

@Mixin(Channel.class)
public abstract class SourceMixin implements FilterableChannel {
    @Final @Shadow private int source;
    @Unique private int betterhitreg$activeFilter;

    @Override
    public void betterhitreg$applyFilters(float muffle, float sharpen) {
        if (!AL.getCapabilities().ALC_EXT_EFX) return;
        betterhitreg$clearFilter();

        muffle = Math.max(0, Math.min(1, muffle));
        sharpen = Math.max(0, Math.min(1, sharpen));
        if (muffle <= 0 && sharpen <= 0) return;

        int filter = EXTEfx.alGenFilters();
        if (filter == 0) return;

        if (muffle > 0 && sharpen > 0) {
            EXTEfx.alFilteri(filter, EXTEfx.AL_FILTER_TYPE, EXTEfx.AL_FILTER_BANDPASS);
            EXTEfx.alFilterf(filter, EXTEfx.AL_BANDPASS_GAIN, 1.0f);
            EXTEfx.alFilterf(filter, EXTEfx.AL_BANDPASS_GAINLF, 1.0f - sharpen);
            EXTEfx.alFilterf(filter, EXTEfx.AL_BANDPASS_GAINHF, 1.0f - muffle);
        } else if (muffle > 0) {
            EXTEfx.alFilteri(filter, EXTEfx.AL_FILTER_TYPE, EXTEfx.AL_FILTER_LOWPASS);
            EXTEfx.alFilterf(filter, EXTEfx.AL_LOWPASS_GAINHF, 1.0f - muffle);
        } else {
            EXTEfx.alFilteri(filter, EXTEfx.AL_FILTER_TYPE, EXTEfx.AL_FILTER_HIGHPASS);
            EXTEfx.alFilterf(filter, EXTEfx.AL_HIGHPASS_GAINLF, 1.0f - sharpen);
        }

        AL10.alSourcei(source, EXTEfx.AL_DIRECT_FILTER, filter);
        betterhitreg$activeFilter = filter;
    }

    @Unique
    private void betterhitreg$clearFilter() {
        if (betterhitreg$activeFilter == 0 || !AL.getCapabilities().ALC_EXT_EFX) return;
        AL10.alSourcei(source, EXTEfx.AL_DIRECT_FILTER, 0);
        EXTEfx.alDeleteFilters(betterhitreg$activeFilter);
        betterhitreg$activeFilter = 0;
    }

    @Inject(method = "stop", at = @At("HEAD"))
    private void betterhitreg$releaseFilter(CallbackInfo ci) {
        betterhitreg$clearFilter();
    }
}
""", encoding="utf-8")

sound_filter_mixin = ROOT / "src/main/java/you/jass/betterhitreg/mixin/SoundFilterMixin.java"
sound_filter_mixin.write_text("""package you.jass.betterhitreg.mixin;

import com.mojang.blaze3d.audio.Channel;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.client.sounds.SoundEngine;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;
import you.jass.betterhitreg.hitreg.Hitreg;
import you.jass.betterhitreg.utility.FilterableChannel;
import you.jass.betterhitreg.utility.MultiVersion;

import java.util.function.Consumer;

/** Binds filter settings to the Channel created for this exact SoundInstance. */
@Mixin(SoundEngine.class)
public abstract class SoundFilterMixin {
    @ModifyArg(
            method = "play(Lnet/minecraft/client/resources/sounds/SoundInstance;)Lnet/minecraft/client/sounds/SoundEngine$PlayResult;",
            at = @At(value = "INVOKE",
                    target = "Lnet/minecraft/client/sounds/ChannelAccess$ChannelHandle;execute(Ljava/util/function/Consumer;)V",
                    ordinal = 0),
            index = 0
    )
    private Consumer<Channel> betterhitreg$filterThisSound(Consumer<Channel> original, SoundInstance sound) {
        String path = MultiVersion.getSoundPath(sound);
        if (path == null || (!path.startsWith("entity.player.attack") && !path.contains("hurt"))) {
            return original;
        }

        // Capture values with the sound request so another thread cannot consume a shared counter.
        float muffle = Hitreg.muffleAmount;
        float sharpen = Hitreg.sharpenAmount;
        if (muffle <= 0 && sharpen <= 0) return original;

        return channel -> {
            original.accept(channel);
            if (channel instanceof FilterableChannel filtered) {
                filtered.betterhitreg$applyFilters(muffle, sharpen);
            }
        };
    }
}
""", encoding="utf-8")

print("Prepared BetterHitreg source for 26.1.")
print("Gate settings and style colors persist; audio filters are per-sound and are released.")
print("Grid, hitreg, particles, accuracy, chat commands and disconnect cleanup are hardened.")
