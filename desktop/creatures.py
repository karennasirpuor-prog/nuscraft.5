"""Simple local creature simulation and combat for the desktop build."""
from __future__ import annotations

import math
import random
from ursina import Entity, color, Vec3, time


class Creature:
    def __init__(self, x: int, z: int, hostile: bool, height_at):
        self.hostile = hostile
        self.health = 14 if hostile else 8
        self.speed = 1.55 if hostile else 2.5
        self.attack_clock = random.random()
        self.phase = random.random() * math.tau
        self.direction = Vec3(random.uniform(-1,1),0,random.uniform(-1,1)).normalized()
        tint = color.rgb(75,195,130) if hostile else color.rgb(181,125,78)
        self.body = Entity(
            model="cube",
            name="mob-hostile" if hostile else "mob-passive",
            position=(x,height_at(x,z)+0.8,z),
            scale=(0.9,1.1,1.1),
            color=tint,
            collider="box",
        )
        self.body.creature = self

    def update(self, player, height_at, survival) -> None:
        if not self.body.enabled:
            return
        dx, dz = player.x-self.body.x, player.z-self.body.z
        distance = math.hypot(dx,dz)
        self.phase += time.dt
        if distance < 15 and distance > 0.01:
            if self.hostile and distance < 12:
                self.direction = Vec3(dx,0,dz).normalized()
            elif not self.hostile:
                self.direction = Vec3(-dx,0,-dz).normalized()
        elif random.random() < time.dt * 0.4:
            self.direction = Vec3(math.sin(self.phase),0,math.cos(self.phase)).normalized()
        speed = self.speed * (1.45 if self.hostile and distance < 12 else 1)
        self.body.x += self.direction.x * speed * time.dt
        self.body.z += self.direction.z * speed * time.dt
        self.body.y = height_at(round(self.body.x),round(self.body.z)) + 0.8
        self.body.rotation_y = math.degrees(math.atan2(self.direction.x,self.direction.z))
        self.attack_clock -= time.dt
        if self.hostile and distance < 1.8 and self.attack_clock <= 0:
            survival.damage(2)
            self.attack_clock = 1.25

    def hurt(self, damage: float) -> bool:
        self.health -= damage
        if self.health <= 0:
            self.body.disable()
            return True
        self.body.color = color.rgb(255,100,100)
        return False


class CreatureSystem:
    def __init__(self, height_at):
        self.height_at = height_at
        self.creatures = []
        for _ in range(5):
            x,z = random.randint(-14,14),random.randint(-14,14)
            if math.hypot(x,z) < 7:
                x += 10
            self.creatures.append(Creature(x,z,False,height_at))
        for _ in range(4):
            x,z = random.randint(-14,14),random.randint(-14,14)
            if math.hypot(x,z) < 7:
                z -= 10
            self.creatures.append(Creature(x,z,True,height_at))

    def update(self, player, survival):
        for creature in self.creatures:
            creature.update(player,self.height_at,survival)

    def close(self):
        for creature in self.creatures:
            creature.body.disable()

    def attack_nearby(self, player, survival, hostile_only: bool = False) -> str:
        candidates = [
            c for c in self.creatures
            if c.body.enabled and (not hostile_only or c.hostile)
            and (c.body.position-player.position).length() < 3.2
        ]
        if not candidates:
            return "موجودی در محدوده حمله نیست"
        target = min(candidates,key=lambda c:(c.body.position-player.position).length())
        dead = target.hurt(survival.attack_power())
        if dead:
            survival.give("raw_meat" if target.hostile else "apple",1)
            if not target.hostile:
                survival.give("leather",1)
            return "موجود شکست خورد و آیتم انداخت"
        return "به موجود ضربه زدی"
