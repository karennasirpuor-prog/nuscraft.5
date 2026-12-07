"""Procedural humanoid rig and lightweight locomotion animation for the AI companion."""
from __future__ import annotations

import math

from ursina import Entity, color


def gait_swing(phase: float, amplitude: float = 0.55) -> float:
    """Return a smooth, repeatable limb swing angle for a normalized gait phase."""
    return math.sin(phase * math.tau) * amplitude


class HumanoidRig:
    """A small articulated voxel-style humanoid built from child entities.

    The invisible root remains the actor's world/collision anchor. All visible
    limbs are local children, so existing navigation and combat code can keep
    using the root position and rotation.
    """

    def __init__(self, root: Entity):
        self.root = root
        self.phase = 0.0
        self.torso = self._part(root, "cube", (0, 1.05, 0), (0.48, 0.66, 0.28),
                                color.rgb(55, 145, 205))
        self.head_pivot = Entity(parent=root, position=(0, 1.48, 0))
        self.head = self._part(self.head_pivot, "sphere", (0, 0.22, 0),
                               (0.34, 0.38, 0.32), color.rgb(235, 190, 150))
        self.hair = self._part(self.head_pivot, "cube", (0, 0.39, -0.025),
                               (0.35, 0.12, 0.34), color.rgb(65, 45, 35))
        self.left_arm = self._make_arm(root, -1)
        self.right_arm = self._make_arm(root, 1)
        self.left_leg = self._make_leg(root, -1)
        self.right_leg = self._make_leg(root, 1)

    @staticmethod
    def _part(parent, model, position, scale, tint):
        return Entity(parent=parent, model=model, position=position,
                      scale=scale, color=tint)

    def _make_arm(self, root, side):
        pivot = Entity(parent=root, position=(0.34 * side, 1.32, 0))
        self._part(pivot, "cube", (0, -0.22, 0), (0.19, 0.48, 0.20),
                   color.rgb(55, 145, 205))
        elbow = Entity(parent=pivot, position=(0, -0.43, 0))
        self._part(elbow, "cube", (0, -0.19, 0), (0.16, 0.40, 0.17),
                   color.rgb(225, 175, 135))
        self._part(elbow, "sphere", (0, -0.40, 0), (0.17, 0.16, 0.17),
                   color.rgb(235, 190, 150))
        return pivot

    def _make_leg(self, root, side):
        pivot = Entity(parent=root, position=(0.15 * side, 0.76, 0))
        self._part(pivot, "cube", (0, -0.22, 0), (0.22, 0.48, 0.23),
                   color.rgb(45, 65, 105))
        knee = Entity(parent=pivot, position=(0, -0.43, 0))
        self._part(knee, "cube", (0, -0.18, 0), (0.20, 0.38, 0.21),
                   color.rgb(45, 65, 105))
        self._part(knee, "cube", (0, -0.39, 0.07), (0.22, 0.12, 0.34),
                   color.rgb(35, 35, 42))
        return pivot

    def update(self, dt: float, moving: bool = False, action: str = "wait",
               vertical_velocity: float = 0.0) -> None:
        self.phase = (self.phase + max(0.0, dt) * (2.4 if moving else 0.7)) % 1.0
        swing = gait_swing(self.phase) if moving else 0.035 * math.sin(self.phase * math.tau)
        self.left_leg.rotation_x = swing
        self.right_leg.rotation_x = -swing
        self.left_arm.rotation_x = -swing * 0.85
        self.right_arm.rotation_x = swing * 0.85
        self.head_pivot.rotation_y = math.sin(self.phase * math.tau) * (3 if moving else 1.5)
        self.torso.scale_y = 0.66 + (0.012 * math.sin(self.phase * math.tau))

        if vertical_velocity > 0.5:
            self.left_arm.rotation_x = -0.9
            self.right_arm.rotation_x = -0.9
            self.left_leg.rotation_x = 0.25
            self.right_leg.rotation_x = 0.25
        if action == "attack":
            self.right_arm.rotation_x = -1.15
            self.right_arm.rotation_z = -0.18
        else:
            self.right_arm.rotation_z = 0
