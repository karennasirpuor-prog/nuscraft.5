import random
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from ai_agent import ACTIONS, LearningAgent

class LearningAgentTests(unittest.TestCase):
    def test_action_set_is_bounded(self):
        agent = LearningAgent(Path(tempfile.gettempdir()) / "nuscraft-agent-test.json",
                              rng=random.Random(1))
        self.assertIn(agent.choose("state"), ACTIONS)
        with self.assertRaises(ValueError):
            agent.learn("s", "run_shell", 1, "s2")

    def test_learning_and_persistence(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "q.json"
            agent = LearningAgent(path, alpha=1, gamma=0, epsilon=0)
            agent.learn("near", "attack", 2, "safe")
            agent.save()
            restored = LearningAgent(path)
            self.assertEqual(restored.q["near"]["attack"], 2)

    def test_state_binning(self):
        self.assertEqual(LearningAgent.make_state(None, 0, 20, 20), "4:4:2:2")

if __name__ == "__main__":
    unittest.main()
