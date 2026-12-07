"""NusCraft 5 native desktop game entry point."""
from __future__ import annotations

import json
import os
from pathlib import Path

from ursina import (
    Ursina, Entity, Sky, color, Vec3, camera, window, application,
    Text, raycast, mouse, time
)
from ursina.prefabs.first_person_controller import FirstPersonController
from world import VoxelWorld, terrain_height, CHUNK_SIZE

APP_DIR = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / "NusCraft5"
APP_DIR.mkdir(parents=True, exist_ok=True)
WORLD_DB = APP_DIR / "worlds.sqlite3"
PLAYER_FILE = APP_DIR / "player.json"
BLOCKS = ["grass", "dirt", "stone", "wood", "leaves", "brick"]
BLOCK_LABELS = ["چمن", "خاک", "سنگ", "چوب", "برگ", "آجر"]


def load_player() -> dict:
    try:
        return json.loads(PLAYER_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


app = Ursina(title="NusCraft 5", borderless=False)
window.color = color.rgb(125, 180, 205)
window.title = "NusCraft 5"
Sky()

world = VoxelWorld(WORLD_DB)
world.update_around(0, 0)
saved = load_player()
spawn_x, spawn_z = float(saved.get("x", 0)), float(saved.get("z", 0))
spawn_y = float(saved.get("y", terrain_height(int(spawn_x), int(spawn_z)) + 3))

player = FirstPersonController(position=Vec3(spawn_x, spawn_y, spawn_z), speed=5)
player.cursor.visible = False
player.gravity = 0.8

Entity(parent=camera.ui, model="quad", color=color.rgba(255,255,255,220),
       scale=(0.008,0.008), position=(0,0))
title = Text("NUSCRAFT 5", position=(-0.86,0.46), scale=1.2, color=color.rgb(125,235,199))
help_text = Text("WASD حرکت  |  Space پرش  |  کلیک چپ کندن  |  کلیک راست گذاشتن  |  1 تا 6 انتخاب بلوک",
                 position=(-0.86,-0.46), scale=0.75, color=color.white)
status = Text("", position=(-0.86,0.40), scale=0.8, color=color.white)
selected_index = 0
last_chunk = None
save_clock = 0.0


def notify(message: str) -> None:
    status.text = message


def targeted_block():
    hit = raycast(camera.world_position, camera.forward, distance=6,
                  ignore=(player,), traverse_target=None)
    if not hit.hit or not getattr(hit.entity, "name", "").startswith("chunk-"):
        return None
    point = hit.world_point - hit.world_normal * 0.01
    return (int(round(point.x)), int(round(point.y)), int(round(point.z))), hit


def input(key):
    global selected_index
    if key in ("1","2","3","4","5","6"):
        selected_index = int(key)-1
        notify("بلوک انتخاب‌شده: " + BLOCK_LABELS[selected_index])
    elif key == "left mouse down":
        target = targeted_block()
        if not target:
            return
        (x,y,z), _hit = target
        block = world.block_at(x,y,z)
        if block == "bedrock" or block is None:
            return
        world.set_block(x,y,z,None)
        notify("بلوک شکسته شد: " + block)
    elif key == "right mouse down":
        target = targeted_block()
        if not target:
            return
        (_x,_y,_z), hit = target
        point = hit.world_point + hit.world_normal * 0.51
        x,y,z = int(round(point.x)),int(round(point.y)),int(round(point.z))
        if abs(x-player.x) <= 1 and abs(z-player.z) <= 1 and abs(y-player.y) <= 2:
            return
        if world.block_at(x,y,z) is None:
            world.set_block(x,y,z,BLOCKS[selected_index])
            notify("بلوک گذاشته شد: " + BLOCK_LABELS[selected_index])
    elif key == "escape":
        application.quit()


def update():
    global last_chunk, save_clock
    chunk = (int(player.x // CHUNK_SIZE), int(player.z // CHUNK_SIZE))
    if chunk != last_chunk:
        world.update_around(player.x, player.z)
        last_chunk = chunk
    save_clock += time.dt
    if save_clock >= 10:
        save_clock = 0
        PLAYER_FILE.write_text(json.dumps(
            {"x":player.x,"y":player.y,"z":player.z}, indent=2
        ), encoding="utf-8")


def on_exit():
    try:
        PLAYER_FILE.write_text(json.dumps(
            {"x":player.x,"y":player.y,"z":player.z}, indent=2
        ), encoding="utf-8")
        world.close()
    except Exception:
        pass


app.run()
