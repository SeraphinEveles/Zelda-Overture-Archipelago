# Zelda: Overture Setup Guide

## What you need

- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8
- [ZQuest Classic 3.0 Prerelease 248](https://zquestclassic.com/releases/3.0.0-prerelease.248+2026-12-25/). The quest does **not** work in the stable 2.55 releases.
- From the [releases page](https://github.com/SeraphinEveles/Zelda-Overture-Archipelago/releases): `zelda_overture.apworld`, `Zelda.Overture.AP.qst` and `Zelda.Overture.yaml`

You do not need the original quest. `Zelda.Overture.AP.qst` is complete.

## Installing

1. Download ZQuest Classic from the link above and unzip it into a folder of its own.
2. Put `Zelda.Overture.AP.qst` in the `quests` folder inside it.
3. Double-click `zelda_overture.apworld` to install it, or copy it to Archipelago's `custom_worlds` folder. Restart the
   Archipelago Launcher if it was open.
4. Edit `Zelda.Overture.yaml`: set your name and options. Then copy it to Archipelago's `Players` folder.

## Playing

1. Generate and host your multiworld as usual.
2. Open **Zelda: Overture Client** from the Archipelago Launcher and connect to your room.
3. Run `zlauncher.exe` in the ZQuest Classic folder and start the player. Make a **new save file** and choose
   `Zelda.Overture.AP.qst`.
4. The client says "Quest connected" when the two have found each other.

Use a new save file for every seed. The quest reconnects by itself if either side is closed, and checks you make while
disconnected are sent the next time you connect. Type `/quest` in the client to see if the quest is connected.

## Credits

[ZQuest Classic](https://zquestclassic.com) is the free, open source engine that runs this quest. Thanks to its developers
Emily and Connor Clark, its original creators Phantom Menance and War Lord, and everyone who has worked on it.
