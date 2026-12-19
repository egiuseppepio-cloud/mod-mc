# ShadowQuests — Minecraft Java 26.1 (Fabric)

A Fabric 26.1 rebrand/derivative of [Re:Entity Outliner](https://github.com/SioGabx/ReEntityOutliner), based on upstream branch `26.1-multiloader`.

## What is changed

- In-game mod name: **ShadowQuests**.
- Exact Minecraft target: **26.1** (not 26.1.1).
- Fabric API: `0.144.4+26.1`; Fabric Loader: `0.18.5`; Java: `25`.
- Player entities are omitted from the regular entity selector.
- A tiny unlabeled entry point in the top-left of the selector opens the hidden player screen.
- First use requires creating a local password; later access requires the same password.
- The password is stored as PBKDF2-HMAC-SHA256 with a random salt in `config/shadowquests.players.pwd`.

The password gate is a local client-side UI gate, **not server-side authentication or anti-tamper security**. A person who can modify the client or its files can bypass it. Delete the password file to reset it.

## Build and download

The workflow **Build ShadowQuests for Minecraft 26.1** checks out the upstream source, applies the recipe in `patches/shadowquests_26_1.py`, builds the Fabric JAR with Java 25, verifies the embedded mod metadata, and uploads the result as the GitHub Actions artifact `shadowquests-fabric-26.1`.

Open **Actions → Build ShadowQuests for Minecraft 26.1 → latest successful run → Artifacts** to download the JAR.

## Attribution and license

The upstream project is MIT-licensed. Copyright and license notices from the upstream project are retained in the built mod. Original project: [SioGabx/ReEntityOutliner](https://github.com/SioGabx/ReEntityOutliner), a continuation of adamviola's Entity Outliner.
