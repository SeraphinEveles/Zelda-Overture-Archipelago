from dataclasses import dataclass

from Options import Choice, PerGameCommonOptions, Range, Toggle, DefaultOnToggle


class TriforcePiecesRequired(Range):
    """How many Triforce pieces open the way past the old man in Death Mountain (Level 9).
    All eight pieces are always in the item pool. The goal is to defeat Ganon and reach Zelda."""
    display_name = "Triforce Pieces Required"
    range_start = 0
    range_end = 8
    default = 8


class DungeonKeys(Choice):
    """Where each level's small keys and boss key can be.
    Anywhere: mixed into the whole multiworld.
    Own Dungeon: somewhere inside the level they belong to."""
    display_name = "Dungeon Keys"
    option_own_dungeon = 0
    option_anywhere = 1
    default = 1


class MapsAndCompasses(Choice):
    """Where each level's map and compass can be."""
    display_name = "Maps and Compasses"
    option_own_dungeon = 0
    option_anywhere = 1
    default = 1


class EarlyLocalSword(DefaultOnToggle):
    """Forces the Wooden Sword into your own game, somewhere you can reach at the very start.
    When off, your first sword can be anywhere in the multiworld, so you may have to wait for it."""
    display_name = "Early Local Sword"


class MoneyCaves(Toggle):
    """Makes the 13 "It's a secret to everybody" money caves checks. Their rupees move into the item pool."""
    display_name = "Money Caves"


class MasterSwordProgression(Toggle):
    """Allows the Master Sword cave to hold an important item. That cave needs all 16 hearts, so by default it
    only holds filler."""
    display_name = "Master Sword Cave Can Hold Progression"


@dataclass
class OvertureOptions(PerGameCommonOptions):
    triforce_pieces_required: TriforcePiecesRequired
    dungeon_keys: DungeonKeys
    maps_and_compasses: MapsAndCompasses
    early_local_sword: EarlyLocalSword
    money_caves: MoneyCaves
    master_sword_progression: MasterSwordProgression
