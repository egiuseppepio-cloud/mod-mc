# HeroBot — Minecraft 26.1 (Fabric)

Questo repository contiene la ricetta di compilazione per creare il JAR Fabric di HeroBot destinato **esattamente a Minecraft Java 26.1**.

- Sorgente originale: https://github.com/HerobaneNair/HeRoBot
- La sorgente viene scaricata dal branch upstream `master` durante la build.
- Le modifiche di compatibilità 26.1 vengono applicate solo nella cartella temporanea del runner GitHub Actions.
- Il JAR completo (con le dipendenze incluse dal progetto tramite Shadow) viene pubblicato come artifact della workflow.

## Scaricare il JAR

Apri **Actions → Build HeroBot for Minecraft 26.1 → ultima esecuzione completata → Artifacts** e scarica `herobot-fabric-26.1`.

## Requisiti runtime

Minecraft Java **26.1**, Fabric Loader e Fabric API della stessa versione. Carpet è opzionale sul server; il suo API viene usato solo per compilare l'integrazione opzionale.

## Licenza e attribuzione

HeroBot resta opera di HerobaneNair ed è distribuito con licenza **CC BY-NC-SA 4.0**. Questa build conserva la licenza e l'attribuzione dell'autore originale. Le opere derivate devono mantenere la stessa licenza e non possono essere usate a fini commerciali.

https://creativecommons.org/licenses/by-nc-sa/4.0/
