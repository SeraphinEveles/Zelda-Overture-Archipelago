import json
import pkgutil

GAME = "Zelda: Overture"
DATA = json.loads(pkgutil.get_data(__name__, "data.json").decode("utf-8"))

ITEM_IDS: dict[str, int] = DATA["items"]
LOCATIONS: list[dict] = DATA["locations"]
LOCATION_IDS: dict[str, int] = {loc["name"]: loc["id"] for loc in LOCATIONS}

SWORDS = ("Wooden Sword", "White Sword", "Magic Sword", "Master Sword")
BOWS = ("Bow", "Long Bow")
ARROWS = ("Wooden Arrow", "Silver Arrow", "Golden Arrow")
MAGIC_RINGS = ("Apprentice Ring", "Mage Ring", "Wizard Ring", "Sage Ring")
TRIFORCE = tuple(f"Triforce Piece {i}" for i in range(1, 9))

PROGRESSION = {
    *SWORDS, *BOWS, *ARROWS, *MAGIC_RINGS, *TRIFORCE, "Blue Candle", "Red Candle", "Flippers", "Raft", "Stepladder",
    "Ocarina", "Power Bracelet", "Spike Boots", "Mirror Shield", "Mushroom", "Bait", "Small Wallet", "Giant Wallet",
    "Magic Wallet", "Magic Key", "Hammer", "Blue Ring", "Red Ring", "Black Ring",
}
FILLER = {"5 Rupees", "10 Rupees", "30 Rupees", "100 Rupees", "Bomb", "Super Bomb", "Heart", "Blue Potion", "Red Potion"}
