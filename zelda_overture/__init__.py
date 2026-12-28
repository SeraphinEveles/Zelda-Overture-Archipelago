from collections import Counter
from typing import Any, Callable

from BaseClasses import CollectionState, Entrance, Item, ItemClassification, Location, LocationProgressType, Region, \
    Tutorial
from Fill import fill_restrictive
from worlds.AutoWorld import WebWorld, World
from worlds.LauncherComponents import Component, Type, components, launch as launch_component

from .data import ARROWS, BOWS, DATA, FILLER, GAME, ITEM_IDS, LOCATION_IDS, LOCATIONS, MAGIC_RINGS, PROGRESSION, \
    SWORDS, TRIFORCE
from .levels import LEVEL_NEEDS
from .options import OvertureOptions


def launch_client(*args: str) -> None:
    from .client import launch
    launch_component(launch, name="Zelda Overture Client", args=args)


components.append(Component("Zelda: Overture Client", func=launch_client, component_type=Type.CLIENT,
                            game_name=GAME, supports_uri=True))


class OvertureItem(Item):
    game = GAME


class OvertureLocation(Location):
    game = GAME


class OvertureWeb(WebWorld):
    theme = "grass"
    tutorials = [Tutorial("Multiworld Setup Guide", "How to set up Zelda: Overture for Archipelago.", "English",
                          "setup_en.md", "setup/en", ["Seraphin Eveles"])]


Rule = Callable[[CollectionState], bool]


class OvertureWorld(World):
    """Zelda: Overture is a custom quest for ZQuest Classic, built on the original Legend of Zelda with new caves,
    shops, magic, rings and sword skills."""
    game = GAME
    web = OvertureWeb()
    options_dataclass = OvertureOptions
    options: OvertureOptions
    topology_present = False
    item_name_to_id = ITEM_IDS
    location_name_to_id = LOCATION_IDS
    item_name_groups = {
        "Swords": set(SWORDS), "Bows": set(BOWS), "Arrows": set(ARROWS), "Magic Rings": set(MAGIC_RINGS),
        "Triforce Pieces": set(TRIFORCE),
        "Small Keys": {n for n in ITEM_IDS if n.startswith("Small Key")},
        "Boss Keys": {n for n in ITEM_IDS if n.startswith("Boss Key")},
    }
    location_name_groups = {
        "Money Caves": {loc["name"] for loc in LOCATIONS if loc["kind"] == "money"},
        "Shops": {loc["name"] for loc in LOCATIONS if loc["kind"] == "shop"},
        "Overworld": {loc["name"] for loc in LOCATIONS if not loc["level"] and loc["kind"] != "shop"},
        **{f"Level {lv}": {loc["name"] for loc in LOCATIONS if loc["level"] == lv} for lv in range(1, 10)},
    }

    local_dungeon_items: list[Item]

    @property
    def active_locations(self) -> list[dict]:
        return [loc for loc in LOCATIONS if loc["kind"] != "money" or self.options.money_caves]

    # --- items -------------------------------------------------------------------------------------------------
    def create_item(self, name: str) -> OvertureItem:
        if name in PROGRESSION or name.startswith(("Small Key", "Boss Key")):
            cls = ItemClassification.progression
        elif name == "Heart Container":
            cls = ItemClassification.progression_skip_balancing
        elif name in FILLER or name.startswith(("Map (", "Compass (")):
            cls = ItemClassification.filler
        else:
            cls = ItemClassification.useful
        return OvertureItem(name, cls, ITEM_IDS[name], self.player)

    def get_filler_item_name(self) -> str:
        return self.random.choice(("5 Rupees", "Bomb", "Heart"))

    def _stays_home(self, name: str) -> bool:
        if name.startswith(("Small Key", "Boss Key")):
            return self.options.dungeon_keys == "own_dungeon"
        if name.startswith(("Map (", "Compass (")):
            return self.options.maps_and_compasses == "own_dungeon"
        return False

    def create_items(self) -> None:
        self.local_dungeon_items = []
        for loc in self.active_locations:
            item = self.create_item(loc["item"])
            if self._stays_home(item.name):
                self.local_dungeon_items.append(item)
            else:
                self.multiworld.itempool.append(item)
        if self.options.early_local_sword:
            self.multiworld.local_early_items[self.player]["Wooden Sword"] = 1

    def get_pre_fill_items(self) -> list[Item]:
        return list(self.local_dungeon_items)

    def pre_fill(self) -> None:
        if not self.local_dungeon_items:
            return
        base = CollectionState(self.multiworld)
        for item in self.multiworld.itempool:
            if item.player == self.player:
                base.collect(item, True)
        for level in range(1, 10):
            tag = f"(Level {level})"
            mine = [i for i in self.local_dungeon_items if tag in i.name]
            if not mine:
                continue
            state = base.copy()
            for item in self.local_dungeon_items:
                if tag not in item.name:
                    state.collect(item, True)
            state.sweep_for_advancements()
            spots = [self.get_location(loc["name"]) for loc in LOCATIONS if loc["level"] == level]
            spots = [s for s in spots if s.item is None]
            self.random.shuffle(spots)
            mine.sort(key=lambda i: (i.advancement, i.name.startswith("Boss")))
            fill_restrictive(self.multiworld, state, spots, mine, single_player_placement=True, lock=True,
                             allow_excluded=True, name=f"Overture Level {level}")

    # --- logic -------------------------------------------------------------------------------------------------
    def _token(self, token: str) -> Rule:
        p = self.player
        if token.startswith("Key L"):
            level, count = token[5:].split(":")
            name, count = f"Small Key (Level {level})", int(count)
            if level == "9":  # Level 9 has no small keys of its own
                return lambda s: s.has("Magic Key", p)
            return lambda s: s.has("Magic Key", p) or s.has(name, p, count)
        if token.startswith("Boss Key L"):
            name = f"Boss Key (Level {token[10:]})"
            return lambda s: s.has(name, p)
        if token.startswith("Level "):
            hearts, *gear = LEVEL_NEEDS[int(token[6:])]
            extra = hearts - 3  # Link starts with three hearts
            return lambda s: s.has("Heart Container", p, extra) and all(s.has_any(group, p) for group in gear)
        needed = self.options.triforce_pieces_required.value
        return {
            "Sword": lambda s: s.has_any(SWORDS, p),
            # Enemies and shops supply bombs, so all you need is a way to fight.
            "Bombs": lambda s: s.has_any(SWORDS, p),
            "Bow and Arrow": lambda s: s.has_any(BOWS, p) and s.has_any(ARROWS, p),
            "Silver Arrows": lambda s: s.has_any(BOWS, p) and s.has_any(("Silver Arrow", "Golden Arrow"), p),
            "Fire": lambda s: s.has_any(("Blue Candle", "Red Candle"), p) and s.has_any(MAGIC_RINGS, p),
            "Red Fire": lambda s: s.has("Red Candle", p) and s.has_any(MAGIC_RINGS, p),
            "Ladder": lambda s: s.has("Stepladder", p),
            "TRIFORCE": lambda s: s.count_from_list_unique(TRIFORCE, p) >= needed,
        }.get(token) or (lambda s, n=token: s.has(n, p))

    def _all(self, tokens: list[str]) -> Rule | None:
        rules = [self._token(t) for t in tokens]
        if not rules:
            return None
        if len(rules) == 1:
            return rules[0]
        return lambda s: all(r(s) for r in rules)

    def _wallet(self, price: int) -> Rule | None:
        p = self.player
        if price <= 99:
            return None
        if price <= 500:
            return lambda s: s.has_any(("Small Wallet", "Giant Wallet", "Magic Wallet"), p)
        return lambda s: s.has_any(("Giant Wallet", "Magic Wallet"), p)

    def create_regions(self) -> None:
        mw, p = self.multiworld, self.player
        menu = Region(self.origin_region_name, p, mw)
        regions = [Region(name, p, mw) for name in DATA["regions"]]
        mw.regions += [menu, *regions]
        for start in DATA["start"]:
            menu.connect(regions[start])
        for a, b, options in DATA["edges"]:
            for n, tokens in enumerate(options):
                regions[a].connect(regions[b], f"{regions[a].name} -> {regions[b].name} [{n}]", self._all(tokens))
        for loc in self.active_locations:
            # A check reachable from several places gets a small region of its own.
            spot = Region(f"At {loc['name']}", p, mw)
            mw.regions.append(spot)
            for n, src in enumerate(loc["sources"]):
                rules = [r for r in (self._all(src[1]), self._wallet(src[2]) if len(src) > 2 else None) if r]
                rule = (lambda s, rs=tuple(rules): all(r(s) for r in rs)) if rules else None
                regions[src[0]].connect(spot, f"{spot.name} [{n}]", rule)
            location = OvertureLocation(p, loc["name"], loc["id"], spot)
            if "hearts" in loc:
                extra = loc["hearts"] - 3  # Link starts with three hearts
                location.access_rule = lambda s, n=extra: s.has("Heart Container", p, n)
            if loc["item"] == "Master Sword" and not self.options.master_sword_progression:
                location.progress_type = LocationProgressType.EXCLUDED
            spot.locations.append(location)
        for n, goal in enumerate(DATA["goal"]):
            event = OvertureLocation(p, "Rescue Zelda", None, regions[goal])
            event.place_locked_item(OvertureItem("Victory", ItemClassification.progression, None, p))
            regions[goal].locations.append(event)
        mw.completion_condition[p] = lambda s: s.has("Victory", p)

    def fill_slot_data(self) -> dict[str, Any]:
        return {"triforce_pieces_required": self.options.triforce_pieces_required.value,
                "money_caves": self.options.money_caves.value, "no_any_keys": 1,
                "seed_id": self.random.randrange(1, 200000), "protocol": 1}
