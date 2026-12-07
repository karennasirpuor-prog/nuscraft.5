import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from survival import Survival


class SurvivalTests(unittest.TestCase):
    def test_initial_inventory_and_mining_tiers(self):
        game = Survival()
        self.assertEqual(game.inventory["wood"], 4)
        game.selected = "wooden_pickaxe"
        self.assertTrue(game.can_mine("coal_ore"))
        self.assertFalse(game.can_mine("iron_ore"))

    def test_crafting_consumes_materials(self):
        game = Survival()
        self.assertEqual(game.craft(0), "ساخته شد: تخته چوب")
        self.assertEqual(game.inventory["planks"], 4)
        self.assertEqual(game.inventory["wood"], 3)

    def test_hunger_and_armor(self):
        game = Survival()
        game.give("leather_chest", 1)
        game.selected = "leather_chest"
        self.assertEqual(game.equip_selected(), "زره پوشیده شد")
        self.assertEqual(game.armor, 3)
        game.damage(5)
        self.assertAlmostEqual(game.health, 15.12)

    def test_save_restore(self):
        game = Survival()
        game.give("apple", 2)
        restored = Survival(game.to_dict())
        self.assertEqual(restored.inventory["apple"], 2)
        self.assertEqual(restored.health, 20)


if __name__ == "__main__":
    unittest.main()
