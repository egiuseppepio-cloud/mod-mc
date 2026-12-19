# ShadowQuests — Minecraft Java 26.1 (Fabric)

ShadowQuests helps you spot nearby creatures and threats before they surprise you. Select the mobs you want to highlight: their glowing outlines remain visible through obstacles, making it easier to notice them while exploring caves, forests, and other dangerous areas.

## Features

- Select the mob and entity types whose outlines you want to show.
- See selected entities through obstacles to make threats easier to notice.
- Open the password-gated **Advanced Visual Tools** panel for the separately named **Player ESP** and **ChestESP** controls.
- Use **Emergency Disable All** to turn off every ShadowQuests outline and ChestESP immediately.
- Player outlines and ChestESP have independent switches.
- In-game mod name: **ShadowQuests**.
- Exact Minecraft target: **26.1** (not 26.1.1).

ChestESP remains separately identified to Fabric Loader and in the installed-mod list. The advanced panel is a local settings screen, not an anti-cheat bypass or a way to conceal installed mods from a server.

## Runtime requirements

- Minecraft **26.1**
- Fabric API: `0.145.1+26.1`
- Fabric Loader: `0.18.5`
- Java: **25**

## Controls

- Press `;` to open the entity selector.
- Select the mobs/entities you want to highlight, then enable the general outline switch.
- The advanced panel opens from the small entry point in the top-left corner of the selector. On first use, create a password of at least 6 characters.
- **Player ESP** is independent from the general mob-outline switch.
- **ChestESP** highlights supported containers through walls. Its own settings remain available through the supported Fabric configuration interface.
- **Emergency Disable All** disables the global entity outline switch, clears each stored outline selection (including Player ESP), and disables ChestESP.

The password is stored as PBKDF2-HMAC-SHA256 with a random salt in `config/shadowquests.players.pwd`. This is a local client-side access gate, **not server-side authentication or anti-tamper security**. A person who can modify the client or its files can bypass it. Delete the password file to reset it.

## Privacy

The bundled ChestESP source includes optional anonymous usage analytics. This ShadowQuests build disables that telemetry in code and sets its default preference to off.

## Build and download

The workflow **Build ShadowQuests for Minecraft 26.1** checks out pinned source revisions, builds both Fabric components with Java 25, nests ChestESP as a separately identified Fabric mod, verifies both metadata files, and uploads the final JAR as the GitHub Actions artifact `shadowquests-fabric-26.1`.

Open **Actions → Build ShadowQuests for Minecraft 26.1 → latest successful run → Artifacts** to download the JAR.

## Attribution and licenses

- **Re:Entity Outliner**: [SioGabx/ReEntityOutliner](https://github.com/SioGabx/ReEntityOutliner), MIT License. This is the ShadowQuests base.
- **ChestESP**: [Wurst-Imperium/ChestESP](https://github.com/Wurst-Imperium/ChestESP), branch `26.1`, GPL-3.0-or-later. It is included as a nested, separately identified Fabric mod, and its license and attribution are retained.

See [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
