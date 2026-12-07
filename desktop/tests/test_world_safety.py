import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from world import VoxelWorld


class FakeWorld:
    def block_at(self, x, y, z):
        return "stone" if y == 4 else None


class WorldSafetyTests(unittest.TestCase):
    def test_embedded_player_is_lifted_above_solid_block(self):
        player = SimpleNamespace(x=0.2, y=4.5, z=0.2, velocity=SimpleNamespace(y=-3))
        changed = VoxelWorld.recover_player_if_embedded(FakeWorld(), player)
        self.assertTrue(changed)
        self.assertAlmostEqual(player.y, 5.06)
        self.assertEqual(player.velocity.y, 0)

    def test_player_inside_solid_column_is_lifted_above_column(self):
        class ColumnWorld:
            def block_at(self, x, y, z):
                return "stone" if 4 <= y <= 6 else None

        player = SimpleNamespace(x=0.2, y=4.5, z=0.2, velocity=SimpleNamespace(y=-4))
        changed = VoxelWorld.recover_player_if_embedded(ColumnWorld(), player)
        self.assertTrue(changed)
        self.assertAlmostEqual(player.y, 7.06)
        self.assertEqual(player.velocity.y, 0)

    def test_player_above_block_is_not_teleported(self):
        player = SimpleNamespace(x=0.2, y=5.5, z=0.2, velocity=SimpleNamespace(y=0))
        changed = VoxelWorld.recover_player_if_embedded(FakeWorld(), player)
        self.assertFalse(changed)
        self.assertEqual(player.y, 5.5)

    def test_void_fall_recovers_to_surface(self):
        player = SimpleNamespace(x=0.2, y=-3.0, z=0.2, velocity=SimpleNamespace(y=-8))
        changed = VoxelWorld.recover_player_if_embedded(FakeWorld(), player)
        self.assertTrue(changed)
        self.assertGreater(player.y, 0)
        self.assertEqual(player.velocity.y, 0)


if __name__ == "__main__":
    unittest.main()
