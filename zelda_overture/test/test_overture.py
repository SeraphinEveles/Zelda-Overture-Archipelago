from test.bases import WorldTestBase


class OvertureBase(WorldTestBase):
    game = "Zelda: Overture"


class TestDefault(OvertureBase):
    def test_counts(self) -> None:
        self.assertEqual(len(list(self.multiworld.get_unfilled_locations(1))), 198)

    def test_sword_opens_things(self) -> None:
        self.assertFalse(self.can_reach_location("Level 1 - Boomerang (2:74)"))
        self.collect_by_name("Wooden Sword")
        self.assertTrue(self.can_reach_location("Level 1 - Boomerang (2:74)"))

    def test_master_sword_needs_every_heart(self) -> None:
        name = next(l.name for l in self.multiworld.get_locations(1) if l.name.endswith("Master Sword"))
        self.collect_all_but(["Heart Container", "Victory"])
        hearts = self.get_items_by_name("Heart Container")
        self.assertEqual(len(hearts), 13)
        self.collect(hearts[:-1])
        self.assertFalse(self.can_reach_location(name))
        self.collect(hearts[-1])
        self.assertTrue(self.can_reach_location(name))


    def test_later_levels_need_strength(self) -> None:
        name = "Level 9 - Map (3:2F)"
        self.collect_all_but(["Heart Container", "Red Ring", "Black Ring", "Victory"])
        hearts = self.get_items_by_name("Heart Container")
        self.collect(hearts[:10])
        self.assertFalse(self.can_reach_location(name))
        self.collect_by_name("Red Ring")
        self.assertTrue(self.can_reach_location(name))
        self.remove(hearts[0])
        self.assertFalse(self.can_reach_location(name))

    def test_bombing_around_locked_doors(self) -> None:
        """Whichever three doors are opened in level 4, bomb walls and open doorways lead on to the map."""
        name = "Level 4 - Map (2:21)"
        self.collect_all_but(["Small Key (Level 4)", "Magic Key", "Victory"])
        keys = self.get_items_by_name("Small Key (Level 4)")
        self.collect(keys[:2])
        self.assertFalse(self.can_reach_location(name))
        self.collect(keys[2])
        self.assertTrue(self.can_reach_location(name))

    def test_no_any_level_keys(self) -> None:
        self.assertNotIn("Key (Any Level)", self.world.item_name_to_id)
        self.assertNotIn("Shop - Key (Any Level)", self.world.location_name_to_id)


class TestOwnDungeon(OvertureBase):
    options = {"dungeon_keys": "own_dungeon", "maps_and_compasses": "own_dungeon"}


class TestNoTriforce(OvertureBase):
    options = {"triforce_pieces_required": 0, "early_local_sword": False, "master_sword_progression": True}


class TestNoShops(OvertureBase):
    options = {"shop_checks": False}

    def test_shops_are_not_checks(self) -> None:
        self.assertEqual(len(list(self.multiworld.get_unfilled_locations(1))), 180)
        self.assertFalse(any(loc.name.startswith("Shop - ") for loc in self.multiworld.get_locations(1)))

    def test_shop_gear_stays_in_the_pool(self) -> None:
        for name in ("Bait", "Red Ring", "Silver Arrow", "Whisp Ring", "Magic Shield"):
            self.assertEqual(len(self.get_items_by_name(name)), 1, name)


class TestFiller(OvertureBase):
    def test_mostly_100_rupees(self) -> None:
        names = [item.name for item in self.multiworld.itempool]
        self.assertGreater(names.count("100 Rupees"), names.count("5 Rupees") + names.count("30 Rupees"))


class TestCheapShops(OvertureBase):
    options = {"expensive_shop_checks": False}

    def test_only_cheap(self) -> None:
        shops = {loc.name for loc in self.multiworld.get_locations(1) if loc.name.startswith("Shop - ")}
        self.assertEqual(len(shops), 11)
        self.assertIn("Shop - Blue Ring", shops)
        self.assertEqual(len(self.get_items_by_name("Red Ring")), 1)


class TestExpensiveShops(OvertureBase):
    options = {"cheap_shop_checks": False}

    def test_only_expensive(self) -> None:
        shops = {loc.name for loc in self.multiworld.get_locations(1) if loc.name.startswith("Shop - ")}
        self.assertEqual(len(shops), 7)
        self.assertIn("Shop - Silver Arrow", shops)
        self.assertEqual(len(self.get_items_by_name("Blue Candle")), 1)


class TestMoneyCaves(OvertureBase):
    options = {"money_caves": True}

    def test_counts(self) -> None:
        self.assertEqual(len(list(self.multiworld.get_unfilled_locations(1))), 211)
