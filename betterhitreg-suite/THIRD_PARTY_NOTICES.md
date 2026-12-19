# Third-party notices

## BetterHitreg
- Source: https://github.com/jasspir/BetterHitreg
- Source revision: 40686b621606a9d8776efc621f61fb217ada198a (tag v1.0.7)
- Upstream binary: BetterHitreg 1.0.7+26.1
- Upstream release asset SHA-256: f0988826ab5cb7116cf0b905fdceea02bba0e50170f1c0063184af326b2cba2b
- License: Apache License 2.0
- BetterHitreg remains the visible parent mod (mod ID betterhitreg); the integrated switches and gate are added as a Mixin overlay.

## Re:Entity Outliner / ShadowQuests
- Source: https://github.com/SioGabx/ReEntityOutliner
- Source revision: deec738f0a59e71838e2bf8df3e352f6dcbfdd83 from the 26.1-multiloader line
- License: MIT
- Rebranded in-game as ShadowQuests while retaining the upstream technical mod ID and configuration namespace.

## ChestESP
- Source: https://github.com/Wurst-Imperium/ChestESP
- Source revision: 8e38f249e1ca82055d1d45d986cb259431e33cda
- License: GNU General Public License v3.0 or later (GPL-3.0-or-later)
- Nested inside ShadowQuests at META-INF/jars/chestesp.jar; it is not duplicated as a second direct child of BetterHitreg.
- The integrated build disables the upstream optional usage analytics.

## Freecam
- Source: https://github.com/MinecraftFreecam/Freecam
- Source revision: 0ae7c2156325afc8bd7b1c7a0241b767fdbd6b04 (release v1.6.1)
- Upstream binary: freecam-fabric-1.6.1+mc26.1.2.jar
- Upstream release asset SHA-256: 637267195282a925be20e1e1bf2b6aaa479a0746d9acfca7488830a48cf04d86
- License: MIT
- The release metadata declares Minecraft compatibility for the 26.1 line; the build verifies the exact dependency constraint before embedding it.
- Retains mod ID freecam and upstream attribution.

Original license and attribution files are kept in the respective source JARs. The integrated package preserves these separate mod identities and does not attempt to conceal them from Fabric Loader.
