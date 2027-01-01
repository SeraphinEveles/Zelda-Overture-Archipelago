# Zelda: Overture - Archipelago world

An [Archipelago](https://archipelago.gg) multiworld implementation for **Zelda: Overture**, a ZQuest Classic custom quest by
Seraphin Eveles, based on the original Legend of Zelda.

**Version 1.0.** If something goes wrong, please report it as an issue.

## What is randomized

- **Checks:** 198 in total, or 211 with money caves. They are the items lying in rooms (keys, maps, bombs and rupees too),
  special item caves, heart container caves, and the first purchase of each different shop item. Shop checks can be turned
  off, all of them or only the cheap or expensive ones.
- **Items:** swords, shields, rings, tools, heart containers, Triforce pieces, keys, maps and compasses, and everything else
  those places held.
- **Goal:** collect the Triforce pieces you need, defeat Ganon and touch Zelda.

The slash room in Level 1 is optional and works as in the normal quest.

## Setup

### What you need

- [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.8
- [ZQuest Classic 3.0 Prerelease 248](https://zquestclassic.com/releases/3.0.0-prerelease.248+2026-12-25/). The quest does **not** work in the stable 2.55 releases.
- From the [releases page](https://github.com/SeraphinEveles/Zelda-Overture-Archipelago/releases): `zelda_overture.apworld`, `Zelda.Overture.AP.qst` and `Zelda.Overture.yaml`

You do not need the original quest. `Zelda.Overture.AP.qst` is complete.

### Installing

1. Download ZQuest Classic from the link above and unzip it into a folder of its own.
2. Put `Zelda.Overture.AP.qst` in the `quests` folder inside it.
3. Double-click `zelda_overture.apworld` to install it, or copy it to Archipelago's `custom_worlds` folder. Restart the
   Archipelago Launcher if it was open.
4. Edit `Zelda.Overture.yaml`: set your name and options. Then copy it to Archipelago's `Players` folder.

### Playing

1. Generate and host your multiworld as usual.
2. Open **Zelda: Overture Client** from the Archipelago Launcher and connect to your room.
3. Run `zlauncher.exe` in the ZQuest Classic folder and start the player. Make a **new save file** and choose
   `Zelda.Overture.AP.qst`.
4. The client says "Quest connected" when the two have found each other.

Use a new save file for every seed. The quest reconnects by itself if either side is closed, and checks you make while
disconnected are sent the next time you connect. Type `/quest` in the client to see if the quest is connected.

## Options

| Option | What it does |
| --- | --- |
| Triforce Pieces Required | How many pieces open the way to Ganon, from 0 to 8 (default 8). |
| Dungeon Keys | Small keys and boss keys can be anywhere (default), or only in their own level. |
| Maps and Compasses | Can be anywhere (default), or only in their own level. |
| Early Local Sword | Puts the Wooden Sword in your own game, within reach from the start. On by default. |
| Shop Checks | Makes the first purchase of each of the 18 shop items a check. On by default. When off, all shops but the potion shop are empty. |
| Cheap Shop Checks | The same for only the 11 items that cost up to 255 rupees. On by default. |
| Expensive Shop Checks | The same for only the 7 items that cost more than 255 rupees. On by default. |
| Money Caves | Makes the 13 "It's a secret to everybody" caves checks. Off by default. |
| Master Sword Cave Can Hold Progression | That cave needs all 16 hearts, so it only holds filler unless you turn this on. |

Shops sell only checks, and an item leaves every shop once it is bought. The potion shop is the exception: it sells ordinary
potions once its checks are bought. Gear from shops that are not checks goes into the item pool instead.

## Logic

Later levels are in logic once you are strong enough for them. You can still go in early.

| Level | Hearts | Sword | Ring |
| --- | --- | --- | --- |
| 1, 2 | 3 | Any | - |
| 3 | 4 | Any | - |
| 4 | 5 | Any | - |
| 5 | 7 | White or better | - |
| 6 | 8 | White or better | Blue or better |
| 7 | 8 | White or better | - |
| 8 | 10 | Magic or better | Blue or better |
| 9 | 13 | Magic or better | Red or better |

- Bomb walls and bombable caves need any sword, because enemies drop bombs.
- Bombing around locked doors is in logic. Keys count as enough for a room when you can get there whichever doors you spent
  them on.
- Sword caves and medal caves keep their heart requirements, and the old man now says how many hearts you need.
- Candles use magic, so they also need one of the magic rings.
- Level 9 has no small keys. You need the Magic Key.
- You start able to carry 99 rupees, so shop items that cost more than that need a bigger wallet.

## Changes to the quest

`Zelda.Overture.AP.qst` is a copy of Zelda: Overture 1.7.4 made for Archipelago. Checks show the Archipelago icon, and Link
holds up what he receives. For normal play, use the original quest: in this version checks only give their items through
Archipelago.

The script that connects the quest to the client is in `quest/archipelago.zs`.

## Tracker

There is a map tracker for [PopTracker](https://poptracker.github.io) (0.26.2 or newer) with automatic tracking. The dungeon
maps show bomb walls blown open, a white square on walls you can walk through (only on the side that works), and matching
letters on staircases that lead to each other. The map changes as you enter and leave dungeons.

1. Download `zelda-overture-tracker.zip` from the newest Poptracker release on the [releases page](https://github.com/SeraphinEveles/Zelda-Overture-Archipelago/releases) and put it in
   PopTracker's `packs` folder.
2. Load the pack, click "AP" at the top and connect with your slot name.

PopTracker offers new versions of the pack when you load it.

## Build the .apworld

The `.apworld` is a zip of the `zelda_overture` folder with the folder itself at the top level of the zip. You can also use
the Archipelago Launcher's "Build APWorlds" tool with this folder in `worlds/`.

## Changelog

See the `changelog/` folder.

## Credits

Zelda: Overture, and this project, are by **Seraphin Eveles**. Thanks to:

- **[ZQuest Classic](https://zquestclassic.com)** ([source](https://github.com/ZQuestClassic/ZQuestClassic)), formerly Zelda
  Classic, is the free, open source engine that runs this quest. Thanks to its main developers Emily and Connor Clark, its
  original creators Phantom Menace and War Lord, and everyone who has worked on it. It is licensed under the GNU GPL v3 and is
  not included here; please download it from its own site.
- **warlock** made the mod that Zelda: Overture started from.
- **[Archipelago](https://github.com/ArchipelagoMW/Archipelago)** and **[PopTracker](https://poptracker.github.io)** make the
  multiworld and the tracker possible.
- The Archipelago logo, shown in the quest and the tracker, is (c) 2022 by Krista Corkos and Christopher Wilson, licensed under
  [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). It is scaled down to fit.
- **Nintendo** made The Legend of Zelda.

The people and projects in this list are not involved in this one, so please report problems here and not to them.

## License

The code and documentation in this repository are released under the [MIT License](LICENSE). The license does not cover the
quest file, the Archipelago logo, or the maps and pictures in the tracker pack. The Legend of Zelda belongs to Nintendo.

## AI disclosure

This project was made with the help of AI. The Claude AI assistant by Anthropic helped write the world, the client, the
quest's Archipelago script, the tracker and the documentation. The work was directed by the project owner, who made the
original quest.

## Notes

This is a free fan project. It is not made by, affiliated with or endorsed by Nintendo, ZQuest Classic or the Archipelago
project.
