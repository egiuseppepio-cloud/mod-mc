# BetterHitreg Integrated Suite — Minecraft Java 26.1

BetterHitreg is the visible parent mod in the normal Fabric Mods list. ShadowQuests, ChestESP, and Freecam are included in the same BetterHitreg distribution.

## Three-switch activation

Open BetterHitreg's **Custom Settings** screen. The **BetterHitreg Suite Control** section contains exactly three switches:

1. **Enable BetterHitreg Integrated Suite** — must be ON.
2. **Emergency Mode - Disable All Features** — must be OFF.
3. **I Confirm Multiplayer Server Rules** — must be ON.

Only the combination **1 ON + 2 OFF + 3 ON** unlocks the 9x9 entry square and the integrated camera controls. Combinations such as 1+2 or all three ON remain locked.

Turning off switch 1 or switch 3 automatically latches Emergency Mode ON. Emergency Mode disables BetterHitreg's F4 camera controls, clears all ShadowQuests entity/player outlines, disables ChestESP, and forces Freecam off. To unlock again, keep switches 1 and 3 ON and turn Emergency Mode OFF.

The server-rules switch is an explicit user acknowledgement, not a server permission check or a method of bypassing server rules. Check each server's rules before enabling client features.

## Integrated features

- **BetterHitreg** — hit-registration diagnostics, hit visuals, camera and its own settings and controls.
- **ShadowQuests** — entity outlines through obstacles, with Player ESP in the password-gated advanced panel.
- **ChestESP** — container highlighting bundled in the same BetterHitreg distribution.
- **Freecam** — free-camera and tripod functionality, controlled by the advanced panel.

## Runtime requirements

- Minecraft **26.1**
- Java **25**
- Fabric Loader **0.18.5** or newer
- Fabric API **0.145.1+26.1**

## Important multiplayer note

Freecam changes the client camera and may be disallowed by individual multiplayer servers. BetterHitreg's confirmation checkbox is an explicit user acknowledgement, not a server permission check or a way to bypass server rules. Check each server's rules before enabling the integrated features.

The password gate in the advanced panel is local client UI only. It is not server authentication or anti-tamper security; a person who can modify the client or its files can bypass it.

## Build

The workflow **Build BetterHitreg Integrated Suite for Minecraft 26.1** starts with the official BetterHitreg 1.0.7+26.1 release, overlays the suite switches and integration Mixins, downloads the official Freecam Fabric build for the 26.1 release line, then builds ShadowQuests and ChestESP. The build verification checks the single BetterHitreg JAR before uploading the artifact called betterhitreg-suite-fabric-26.1.

See THIRD_PARTY_NOTICES.md for source revisions and licenses.
