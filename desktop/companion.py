"""Independent AI companion for the NusCraft 5 desktop world."""
from __future__ import annotations

import math
from pathlib import Path

from ursina import Entity, Vec3, color, raycast
from ai_agent import LearningAgent
from survival import Survival


class AICompanion:
    """A second in-world actor with its own position, survival state and learned policy."""

    def __init__(self, position, height_at, save_path: Path):
        self.height_at = height_at
        self.body = Entity(
            model="cube", name="nuscraft-ai-companion",
            position=position, scale=(0.72, 1.65, 0.72),
            color=color.rgb(75, 190, 235), collider="box",
        )
        self.body.survival_actor = True
        self.survival = Survival()
        self.agent = LearningAgent(save_path, epsilon=0.12)
        self.clock = 0.0
        self.last_distance = None
        self.enabled = True
        self.speed = 4.2

    def update(self, human, creatures, dt: float) -> None:
        if not self.enabled or not self.body.enabled:
            return
        self.clock += dt
        if self.clock < 0.28:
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

        # The companion follows the human when no hostile is nearby.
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
        elif action in ("turn_left", "turn_right"):
            self.body.rotation_y += -30 if action == "turn_left" else 30
        elif action == "forward":
            direction = Vec3(self.body.forward.x, 0, self.body.forward.z).normalized()
            obstacle = raycast(self.body.position + Vec3(0,0.65,0), direction,
                               distance=0.7, ignore=(self.body, human))
            if not obstacle.hit:
                self.body.position += direction * self.speed * step
        elif action == "attack" and distance < 3.2:
            creatures.attack_nearby(self.body, self.survival, hostile_only=True)
        elif action == "jump":
            self.body.y += 0.15

        self.body.y = self.height_at(round(self.body.x), round(self.body.z)) + 0.85
        self.survival.tick(step)
        self.last_distance = distance
        if self.agent.steps and self.agent.steps % 25 == 0:
            self.agent.save()

    def close(self) -> None:
        self.agent.save()
        self.body.disable()
