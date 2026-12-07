import tempfile
import unittest
from pathlib import Path

from semantic_actions import SkillController


class SemanticActionTests(unittest.TestCase):
    def test_goal_selects_only_compatible_skill(self):
        controller = SkillController(Path(tempfile.gettempdir()) / "nuscraft-skills-test.json")
        allowed = {"rest": {"sit", "sleep", "stand"},
                   "social": {"wave", "wait"},
                   "manipulate": {"grab", "build", "stand"},
                   "travel": {"follow", "run", "jump"},
                   "combat": {"attack", "jump", "run"}}
        for goal, candidates in allowed.items():
            context = controller.context(goal, False, True)
            self.assertIn(controller.choose(context, goal), candidates)

    def test_learning_updates_and_persists(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "skills.json"
            controller = SkillController(path)
            context = controller.context("travel", False, False)
            controller.begin(context, "run")
            controller.learn(1.0, context)
            self.assertGreater(controller.q[context]["run"], 0)
            controller.save()
            restored = SkillController(path)
            self.assertEqual(restored.steps, 1)
            self.assertEqual(restored.q[context]["run"], controller.q[context]["run"])

    def test_semantic_motion_mapping(self):
        self.assertEqual(SkillController.motion("sleep"), "sleep")
        self.assertEqual(SkillController.motion("build"), "build")
        self.assertEqual(SkillController.motion("run"), "run")


if __name__ == "__main__":
    unittest.main()
