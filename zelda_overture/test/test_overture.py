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

    def test_no_any_level_keys(self) -> None:
        self.assertNotIn("Key (Any Level)", self.world.item_name_to_id)
        self.assertNotIn("Shop - Key (Any Level)", self.world.location_name_to_id)


class TestOwnDungeon(OvertureBase):
    options = {"dungeon_keys": "own_dungeon", "maps_and_compasses": "own_dungeon"}


class TestNoTriforce(OvertureBase):
    options = {"triforce_pieces_required": 0, "early_local_sword": False, "master_sword_progression": True}


class TestMoneyCaves(OvertureBase):
    options = {"money_caves": True}

    def test_counts(self) -> None:
        self.assertEqual(len(list(self.multiworld.get_unfilled_locations(1))), 211)
