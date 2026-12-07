import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from body_rig import gait_swing


class HumanoidRigMathTests(unittest.TestCase):
    def test_gait_swing_is_bounded(self):
        for index in range(100):
            value = gait_swing(index / 100)
            self.assertGreaterEqual(value, -32.0)
            self.assertLessEqual(value, 32.0)

    def test_gait_swing_is_periodic(self):
        self.assertAlmostEqual(gait_swing(0.125), gait_swing(1.125), places=7)

    def test_gait_swing_has_zero_crossing_at_half_cycle(self):
        self.assertAlmostEqual(gait_swing(0.5), 0.0, places=7)


if __name__ == "__main__":
    unittest.main()
