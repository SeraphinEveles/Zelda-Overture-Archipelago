"""What the logic asks for before sending you into a level: total hearts, then one item from each group.
Levels that are not listed only need a sword."""
WHITE_SWORD = ("White Sword", "Magic Sword", "Master Sword")
MAGIC_SWORD = ("Magic Sword", "Master Sword")
BLUE_RING = ("Blue Ring", "Red Ring", "Black Ring")
RED_RING = ("Red Ring", "Black Ring")

LEVEL_NEEDS: dict[int, tuple] = {
    3: (4,),
    4: (5,),
    5: (7, WHITE_SWORD),
    6: (8, WHITE_SWORD, BLUE_RING),
    7: (8, WHITE_SWORD),
    8: (10, MAGIC_SWORD, BLUE_RING),
    9: (13, MAGIC_SWORD, RED_RING),
}
