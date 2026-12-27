# Company of Heroes · Hedgefire

Hedgefire is a free mod for **Company of Heroes: Tales of Valor**. Defend a headquarters together in Stonewall, build a commander tree for your army or play a skirmish against the computer. The launcher installs the mod and keeps friends on the same release.

[**Get the latest release**](https://github.com/AlynGo-Org/Hedgefire/releases/latest) · [What's changed](CHANGELOG.md) · [Report a problem](https://github.com/AlynGo-Org/Hedgefire/issues/new/choose)

![The Hedgefire launcher with the highlights of 1.1.0 and the Play button](docs/images/launcher.png)

## Install and play

You need 64-bit Windows 10 or 11 and an installed copy of **Tales of Valor 2.602.0.199**. The Steam edition uses a different build. The setup includes the mod's maps and other files. You can start with the original game alone.

1. Close the game and run **Hedgefire-Setup.exe** from the [release page](https://github.com/AlynGo-Org/Hedgefire/releases/latest). Earlier releases called it **Setup.exe**.
2. The launcher looks for the game. If asked, choose the folder containing `RelicCOH.exe`. Windows may ask for permission to write there.
3. When you see **Ready to play**, select **Play**.

## In the field

The 1.1.0 update brings five Stonewall maps, 66 units per side in that mode, new commander trees for all four armies, and 86 additional skirmish maps.

| Gazala RR · six places | Autry · four places |
| --- | --- |
| ![A base on the edge of the desert in Gazala](docs/images/gazala.png) | ![An American base in the rain at Autry](docs/images/autry.png) |

**Where is my friend's match?** Compare the version in the bottom left of both launchers. Update both copies and check that everyone is playing Hedgefire. For internet play the Friends page offers the optional RustDesk installation. Keep your connection details private.

**Can I postpone an update?** Select **Not now** to play the installed version. Open the launcher again when you are ready to update.

**How do I go back to the original game?** Close the game, then remove Hedgefire from Windows Settings → Apps. Version 1.1.0 restores the original executable and removes the mod files from a launcher-managed folder. If a file is locked, close the game and retry. Keep `RelicCOH.exe.original` until the original is restored.

## Credits and source

Hedgefire is made by AlynGame, the games branch of [AlynGo Ltd.](https://alyngo.com). Thanks to Relic Entertainment, the Blitzkrieg team, the map makers and the authors of the tools and libraries. Read the [credits](mod/Hedgefire/Credits.txt) and [terms of use](LICENSE.md).

For development, start with the [project guide](docs/development.md). The [documentation index](docs/README.md) covers game rules, the launcher, tests and [how a release is built](docs/release.md). Binary game files are supplied by the player's installation. This repository holds the two patches and a manifest for separately stored map files.
