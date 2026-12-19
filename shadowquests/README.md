# ShadowQuests — Minecraft Java 26.1 (Fabric)

ShadowQuests helps you spot nearby creatures and threats before they surprise you. Select the mobs you want to highlight: their glowing outlines remain visible through obstacles, making it easier to notice them while exploring caves, forests, and other dangerous areas.

## Features

- Select the mob and entity types whose outlines you want to show.
- See selected entities through obstacles to make threats easier to notice.
- Keep player outlines in a separate password-gated hidden panel.
- The player-outline switch works independently from the general mob-outline switch.
- In-game mod name: **ShadowQuests**.
- Exact Minecraft target: **26.1** (not 26.1.1).

## Runtime requirements

- Minecraft **26.1**
- Fabric API: `0.144.4+26.1`
- Fabric Loader: `0.18.5`
- Java: **25**

## Controls

- Press `;` to open the entity selector.
- Select the mobs/entities you want to highlight, then enable the general outline switch.
- The hidden player panel is opened from the tiny unlabeled square in the top-left corner of the selector. On first use, create a password of at least 6 characters.
- Player outlines have their own ON/OFF control and do not require the general outline switch.

The password is stored as PBKDF2-HMAC-SHA256 with a random salt in `config/shadowquests.players.pwd`. This is a local client-side access gate, **not server-side authentication or anti-tamper security**. A person who can modify the client or its files can bypass it. Delete the password file to reset it.

## Build and download

The workflow **Build ShadowQuests for Minecraft 26.1** checks out the upstream source, applies the recipe in `patches/shadowquests_26_1.py`, builds the Fabric JAR with Java 25, verifies the embedded mod metadata, and uploads the result as the GitHub Actions artifact `shadowquests-fabric-26.1`.

Open **Actions → Build ShadowQuests for Minecraft 26.1 → latest successful run → Artifacts** to download the JAR.

## Attribution and license

This is a Fabric 26.1 rebrand/derivative of [Re:Entity Outliner](https://github.com/SioGabx/ReEntityOutliner), based on upstream branch `26.1-multiloader`. The upstream project is MIT-licensed. Original copyright and license notices are retained in the built mod. Re:Entity Outliner is a continuation of adamviola's Entity Outliner.
