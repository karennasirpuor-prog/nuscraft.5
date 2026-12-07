"""Independent humanoid AI companion for the NusCraft desktop world."""
from __future__ import annotations

import math
from pathlib import Path

from ursina import Entity, Vec3, color, raycast
from ai_agent import LearningAgent
from body_rig import HumanoidRig
from survival import Survival


class AICompanion:
    """A second in-world actor with its own body, survival state and learned policy."""

    def __init__(self, position, height_at, save_path: Path):
        self.height_at = height_at
        self.body = Entity(
            model="cube", name="nuscraft-ai-companion",
            position=position, scale=(1, 1, 1),
            color=color.rgba(0, 0, 0, 0), collider="box", visible=False,
        )
        self.body.survival_actor = True
        self.rig = HumanoidRig(self.body)
        self.survival = Survival()
        self.agent = LearningAgent(save_path, epsilon=0.12)
        self.clock = 0.0
        self.last_distance = None
        self.enabled = True
        self.speed = 4.2
        self.vertical_velocity = 0.0
        self.on_ground = True
        self.last_action = "wait"

    def update(self, human, creatures, dt: float) -> None:
        if not self.enabled or not self.body.enabled:
            return
        dt = max(0.0, min(float(dt), 0.1))
        self.clock += dt
        if self.clock < 0.28:
            self._apply_vertical_motion(dt)
            self.rig.update(dt, moving=False, action=self.last_action,
                            vertical_velocity=self.vertical_velocity)
            return
        step = min(self.clock, 0.5)
        self.clock = 0.0

        hostile = [c for c in creatures.creatures if c.hostile and c.body.enabled]
        target = min(hostile, key=lambda c: (c.body.position-self.body.position).length(),
                     default=None)
        distance = ((target.body.position-self.body.position).length()
                    if target else None)
        if target is not None:
            dx, dz = target.body.x-self.body.x, target.body.z-self.body.z
            desired = math.degrees(math.atan2(dx, dz))
            relative = (desired-self.body.rotation_y+180) % 360-180
        else:
            relative = 0.0

        state = self.agent.make_state(distance, relative,
                                      self.survival.health, self.survival.hunger)
        reward = 0.01
        if self.last_distance is not None and distance is not None:
            reward += max(-1.0, min(1.0, self.last_distance-distance)) * 0.1
        self.agent.observe_transition(state, reward)
        action = self.agent.decide(state)
        self.last_action = action
        was_moving = False

        follow = Vec3(human.x-self.body.x, 0, human.z-self.body.z)
        follow_distance = follow.length()
        if target is None or distance is None or distance > 10:
            if follow_distance > 3:
                direction = follow.normalized()
                self.body.rotation_y = math.degrees(math.atan2(direction.x, direction.z))
                obstacle = raycast(self.body.position + Vec3(0,0.65,0), direction,
                                   distance=0.7, ignore=(self.body, human))
                if not obstacle.hit:
                    self.body.position += direction * self.speed * step
                    was_moving = True
        elif action in ("turn_left", "turn_right"):
            self.body.rotation_y += -30 if action == "turn_left" else 30
        elif action == "forward":
            direction = Vec3(self.body.forward.x, 0, self.body.forward.z).normalized()
            obstacle = raycast(self.body.position + Vec3(0,0.65,0), direction,
                               distance=0.7, ignore=(self.body, human))
            if not obstacle.hit:
                self.body.position += direction * self.speed * step
                was_moving = True
        elif action == "attack" and distance < 3.2:
            creatures.attack_nearby(self.body, self.survival, hostile_only=True)
        elif action == "jump" and self.on_ground:
            self.vertical_velocity = 5.2
            self.on_ground = False

        self._apply_vertical_motion(step)
        self.rig.update(step, moving=was_moving, action=action,
                        vertical_velocity=self.vertical_velocity)
        self.survival.tick(step)
        self.last_distance = distance
        if self.agent.steps and self.agent.steps % 25 == 0:
            self.agent.save()

    def _apply_vertical_motion(self, dt: float) -> None:
        ground_y = self.height_at(round(self.body.x), round(self.body.z)) + 0.08
        if self.body.y > ground_y or self.vertical_velocity > 0:
            self.vertical_velocity -= 16.0 * dt
            self.body.y += self.vertical_velocity * dt
        if self.body.y <= ground_y:
            self.body.y = ground_y
            self.vertical_velocity = 0.0
            self.on_ground = True

    def close(self) -> None:
        self.agent.save()
        self.body.disable()
