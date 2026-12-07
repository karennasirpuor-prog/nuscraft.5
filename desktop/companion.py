"""Independent humanoid AI companion for the NusCraft desktop world."""
from __future__ import annotations

import math
from pathlib import Path

from ursina import Entity, Vec3, color, raycast
from ai_agent import LearningAgent
from body_rig import HumanoidRig
from survival import Survival
from semantic_actions import SkillController


class AICompanion:
    """A second in-world actor with its own body, survival state and learned policy."""

    def __init__(self, position, height_at, save_path: Path, world=None):
        self.height_at = height_at
        self.world = world
        self.skills = SkillController(save_path.with_name('nuscraft7_companion_skills.json'))
        self.skill_clock = 0.0
        self.current_skill = 'follow'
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
        self.task_message = 'ready'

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

        follow_distance = math.hypot(human.x-self.body.x, human.z-self.body.z)
        state = self.agent.make_state(distance, relative,
                                      self.survival.health, self.survival.hunger)
        reward = 0.01
        if self.last_distance is not None and distance is not None:
            reward += max(-1.0, min(1.0, self.last_distance-distance)) * 0.1
        self.agent.observe_transition(state, reward)
        action = self.agent.decide(state)
        self.skill_clock += step
        has_blocks = any(v > 0 for k,v in self.survival.inventory.items() if k in ('dirt','stone','wood','grass','brick'))
        goal = 'combat' if target is not None and distance is not None and distance < 8 else ('rest' if self.survival.health < 8 or self.survival.hunger < 4 else ('travel' if follow_distance > 8 else ('manipulate' if has_blocks and self.world is not None else 'social')))
        context = self.skills.context(goal, bool(distance is not None and distance < 3), has_blocks)
        if self.skill_clock >= 1.8:
            self.skill_clock = 0.0
            self.skills.learn(0.08 if action != 'wait' else 0.01, context)
            self.current_skill = self.skills.choose(context, goal)
            self.skills.begin(context, self.current_skill)
        self.last_action = action
        was_moving = False

        follow = Vec3(human.x-self.body.x, 0, human.z-self.body.z)
        follow_distance = follow.length()
        if target is None or distance is None or distance > 10:
            if follow_distance > 3 and self.current_skill not in ('sit','sleep'):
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
        if self.current_skill in ('sit','sleep','stand','wave'):
            action = self.current_skill
        elif self.current_skill == 'run' and follow_distance > 5:
            direction = follow.normalized()
            self.body.rotation_y = math.degrees(math.atan2(direction.x,direction.z))
            self.body.position += direction * self.speed * 1.45 * step
            was_moving = True
            action = 'run'
        elif self.current_skill in ('grab','build') and self.world is not None:
            action = self._perform_hand_task()
        elif self.current_skill == 'jump' and self.on_ground:
            self.vertical_velocity = 5.2
            self.on_ground = False
            action = 'jump'
        self.rig.set_action(action)
        self.rig.update(step, moving=was_moving, action=action,
                        vertical_velocity=self.vertical_velocity)
        self.survival.tick(step)
        self.last_distance = distance
        if self.agent.steps and self.agent.steps % 25 == 0:
            self.agent.save()

    def _perform_hand_task(self) -> str:
        """Use articulated hand poses while harvesting or placing one adjacent voxel."""
        fx = round(self.body.x + self.body.forward.x)
        fz = round(self.body.z + self.body.forward.z)
        ground = self.height_at(fx, fz)
        if self.current_skill == 'grab':
            for y in (ground, ground - 1):
                block = self.world.block_at(fx, y, fz)
                if block and block != 'bedrock':
                    self.world.set_block(fx, y, fz, None)
                    self.survival.give(block, 1)
                    self.rig.set_fingers('right', 1.0)
                    self.task_message = 'picked:' + block
                    return 'grab'
            return 'idle'
        inventory = self.survival.inventory
        block = next((name for name in ('dirt','stone','wood','brick','grass')
                      if inventory.get(name, 0) > 0), None)
        place_y = ground + 1
        if block and self.world.block_at(fx, place_y, fz) is None:
            self.world.set_block(fx, place_y, fz, block)
            self.survival.give(block, -1)
            self.rig.set_fingers('right', 0.0)
            self.task_message = 'placed:' + block
            return 'build'
        return 'idle'

    def _apply_vertical_motion(self, dt: float) -> None:
        ground_y = self.height_at(round(self.body.x), round(self.body.z))
        if self.body.y > ground_y or self.vertical_velocity > 0:
            self.vertical_velocity -= 16.0 * dt
            self.body.y += self.vertical_velocity * dt
        if self.body.y <= ground_y:
            self.body.y = ground_y
            self.vertical_velocity = 0.0
            self.on_ground = True

    def close(self) -> None:
        self.agent.save()
        self.skills.save()
        self.body.disable()
