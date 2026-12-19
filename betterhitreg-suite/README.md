# BetterHitreg Integrated Suite — Minecraft Java 26.1

BetterHitreg is the visible parent mod in the normal Fabric Mods list. ShadowQuests, ChestESP, and Freecam are included as identifiable nested Fabric mods with their upstream identities and licenses preserved.

## Two-switch activation

Open BetterHitreg's **Custom Settings** screen. The **Integrated Add-ons** section contains two separate consent switches:

1. **Enable Integrated Add-ons**
2. **Confirm Server Permission**

Both switches must be enabled to activate the integrated suite. When either switch is off, the 9x9 entry square is not added to the ShadowQuests entity selector, Freecam is forced off, ChestESP is disabled, Player ESP outlines are cleared, and Freecam key mappings are removed from Minecraft's Controls screen.

The switches are independent. Enabling only one does not partially activate the suite. **Emergency Mode - Disable All** in the advanced panel turns both switches off and applies the same shutdown.

## Integrated features

- **BetterHitreg** — hit-registration diagnostics, hit visuals, and its own settings and controls.
- **ShadowQuests** — entity outlines through obstacles, with Player ESP in the password-gated advanced panel.
- **ChestESP** — container highlighting, bundled inside ShadowQuests and separately identified to Fabric Loader.
- **Freecam** — free-camera and tripod functionality, controlled by the advanced panel. Its key mappings appear in Controls only while both BetterHitreg switches are enabled.

BetterHitreg remains visible in Mods. The nested components also retain their mod IDs and metadata; this build does not hide installed mods from Fabric Loader, servers, or anticheat tools and does not add an anticheat bypass.

## Runtime requirements

- Minecraft **26.1**
- Java **25**
- Fabric Loader **0.18.5** or newer
- Fabric API **0.145.1+26.1**

## Important multiplayer note

Freecam changes the client camera and may be disallowed by individual multiplayer servers. BetterHitreg's confirmation checkbox is an explicit user acknowledgement, not a server permission check or a method of bypassing server rules. Check each server's rules before enabling the integrated features.

The password gate in the advanced panel is local client UI only. It is not server authentication or anti-tamper security; a person who can modify the client or its files can bypass it.

## Build

The workflow **Build BetterHitreg Integrated Suite for Minecraft 26.1** starts with the official BetterHitreg 1.0.7+26.1 release, overlays the two-switch UI and Freecam gate Mixins, downloads the checksum-pinned official Freecam 1.6.1 Fabric build for the 26.1 release line, then builds ShadowQuests and ChestESP. It nests ChestESP inside ShadowQuests and packages both child mods under BetterHitreg, verifying every mod ID and the Freecam Minecraft dependency range before uploading the artifact called betterhitreg-suite-fabric-26.1.

See THIRD_PARTY_NOTICES.md for source revisions and licenses.
