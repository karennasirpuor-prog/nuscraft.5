"""Distant landscape, clouds and water visuals for the voxel world."""
from __future__ import annotations

import math
import random
from ursina import Entity, color


class Environment:
    def __init__(self, center_x: float = 0, center_z: float = 0):
        self.clouds = []
        self.decor = []
        mountain_tint = color.rgb(111,139,145)
        for index in range(18):
            angle = index / 18 * math.tau
            radius = 37 + random.random()*8
            height = 8 + random.random()*10
            mountain = Entity(
                model="cone",
                position=(center_x+math.cos(angle)*radius, height/2-1,
                          center_z+math.sin(angle)*radius),
                scale=(7+random.random()*3,height,7+random.random()*3),
                color=mountain_tint,
                collider=None,
            )
            self.decor.append(mountain)

        cloud_tint = color.rgba(245,250,250,235)
        for _ in range(12):
            cloud = Entity(position=(center_x+random.uniform(-40,40),
                                     17+random.uniform(0,7),
                                     center_z+random.uniform(-40,40)))
            for part in range(5):
                Entity(
                    parent=cloud,
                    model="cube",
                    position=(part*1.5,random.random()*0.5,random.random()*1.5),
                    scale=(2.8,1,2.2),
                    color=cloud_tint,
                    collider=None,
                )
            self.clouds.append(cloud)

        self.water = Entity(
            model="plane",
            position=(center_x,9,center_z),
            scale=(300,300,1),
            rotation_x=90,
            color=color.rgba(55,155,190,105),
            transparent=True,
            collider=None,
        )

    def update(self, dt: float):
        for cloud in self.clouds:
            cloud.x += 0.25 * dt

    def close(self):
        for entity in self.clouds + self.decor + [self.water]:
            entity.disable()
        self.clouds.clear()
        self.decor.clear()
