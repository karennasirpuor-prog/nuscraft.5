"""NusCraft 5 native desktop game entry point."""
from __future__ import annotations

import json
import os
from pathlib import Path

from ursina import (
    Ursina, Entity, Sky, color, Vec3, camera, window, application,
    Text, raycast, time
)
from ursina.prefabs.first_person_controller import FirstPersonController

from world import VoxelWorld, terrain_height, CHUNK_SIZE
from survival import Survival, ITEMS
from creatures import CreatureSystem
from audio import GameAudio
from network import LanSession

APP_DIR = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / "NusCraft5"
APP_DIR.mkdir(parents=True, exist_ok=True)
WORLD_DB = APP_DIR / "worlds.sqlite3"
PLAYER_FILE = APP_DIR / "player.json"
SURVIVAL_FILE = APP_DIR / "survival.json"
BLOCKS = ["grass", "dirt", "stone", "wood", "leaves", "brick"]
BLOCK_LABELS = ["چمن", "خاک", "سنگ", "چوب", "برگ", "آجر"]


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


app = Ursina(title="NusCraft 5", borderless=False)
window.color = color.rgb(125, 180, 205)
Sky()

world = VoxelWorld(WORLD_DB)
survival = Survival(read_json(SURVIVAL_FILE))
saved = read_json(PLAYER_FILE)
spawn_x, spawn_z = float(saved.get("x", 0)), float(saved.get("z", 0))
spawn_y = float(saved.get("y", terrain_height(int(spawn_x), int(spawn_z)) + 3))
player = FirstPersonController(position=Vec3(spawn_x, spawn_y, spawn_z), speed=5)
player.cursor.visible = False
player.gravity = 0.8

creatures = CreatureSystem(terrain_height)
game_audio = GameAudio()
network = LanSession()
remote_player = None
network_clock = 0.0
settings = read_json(APP_DIR / "settings.json")

Entity(parent=camera.ui, model="quad", color=color.rgba(255,255,255,220),
       scale=(0.008,0.008), position=(0,0))
Text("NUSCRAFT 5", position=(-0.86,0.46), scale=1.2, color=color.rgb(125,235,199))
Text("WASD حرکت | Space پرش | کلیک چپ کندن | کلیک راست گذاشتن | V حمله | F9 میزبانی LAN | F10 اتصال LAN | E کوله‌پشتی",
     position=(-0.86,-0.46), scale=0.62, color=color.white)
stats_text = Text("", position=(0.45,0.46), scale=0.8, color=color.white)
inventory_text = Text("", position=(-0.55,0.30), scale=0.72, color=color.white, background=True)
inventory_text.enabled = False

selected_index = 0
inventory_open = False
last_chunk = None
save_clock = 0.0
status_clock = 0.0


def notify(message: str) -> None:
    stats_text.text = f"❤️ {survival.health:.0f}/20   🍗 {survival.hunger:.0f}/20   🛡️ {survival.armor}   |   {message}"


def targeted_block():
    hit = raycast(camera.world_position, camera.forward, distance=6, ignore=(player,))
    if not hit.hit or not getattr(hit.entity, "name", "").startswith("chunk-"):
        return None
    point = hit.world_point - hit.world_normal * 0.01
    return (int(round(point.x)), int(round(point.y)), int(round(point.z))), hit


def input(key):
    global selected_index, inventory_open
    if key == "f9":
        try:
            notify(network.host())
        except OSError as exc:
            notify("شروع LAN ناموفق بود: " + str(exc))
        return
    if key == "f10":
        address = settings.get("lan_ip", "").strip()
        if not address:
            notify("ابتدا IP هم‌بازی را در تنظیمات راه‌انداز وارد کن")
        else:
            try:
                notify(network.join(address))
            except OSError as exc:
                notify("اتصال LAN ناموفق بود: " + str(exc))
        return
    if key == "v":
        game_audio.play("hit")
        notify(creatures.attack_nearby(player,survival))
        return
    if key == "e":
        inventory_open = not inventory_open
        inventory_text.enabled = inventory_open
        notify("کوله‌پشتی باز شد" if inventory_open else "کوله‌پشتی بسته شد")
        return
    if key.startswith("f") and key[1:].isdigit() and inventory_open:
        index = int(key[1:]) - 1
        if 0 <= index < 12:
            notify(survival.craft(index))
        return
    if key == "f" and inventory_open:
        notify(survival.eat_selected())
        return
    if key == "g" and inventory_open:
        notify(survival.equip_selected())
        return
    if key in ("1","2","3","4","5","6") and not inventory_open:
        selected_index = int(key)-1
        survival.selected = BLOCKS[selected_index]
        notify("بلوک انتخاب‌شده: " + BLOCK_LABELS[selected_index])
    elif key == "left mouse down":
        target = targeted_block()
        if not target:
            return
        (x,y,z), _hit = target
        block = world.block_at(x,y,z)
        if block == "bedrock" or block is None:
            return
        if not survival.can_mine(block):
            notify("برای استخراج این بلوک کلنگ قوی‌تری لازم است")
            return
        world.set_block(x,y,z,None)
        game_audio.play("break")
        survival.give("dirt" if block == "grass" else block, 1)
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
        chosen = BLOCKS[selected_index]
        if world.block_at(x,y,z) is None and survival.inventory.get(chosen,0) > 0:
            world.set_block(x,y,z,chosen)
            survival.give(chosen,-1)
            notify("بلوک گذاشته شد: " + BLOCK_LABELS[selected_index])
        elif survival.inventory.get(chosen,0) <= 0:
            notify("از این بلوک در کوله‌پشتی نداری")
    elif key == "escape":
        application.quit()


def update():
    global last_chunk, save_clock, status_clock, network_clock, remote_player
    chunk = (int(player.x // CHUNK_SIZE), int(player.z // CHUNK_SIZE))
    if chunk != last_chunk:
        world.update_around(player.x, player.z)
        last_chunk = chunk

    survival.tick(time.dt)
    creatures.update(player,survival)

    for packet in network.poll():
        if packet.get("type") == "player":
            if remote_player is None:
                remote_player = Entity(model="cube", color=color.azure,
                                       scale=(0.7,1.8,0.7), collider=None)
            remote_player.position = Vec3(
                float(packet.get("x",0)), float(packet.get("y",0)), float(packet.get("z",0))
            )

    network_clock += time.dt
    if network_clock >= 0.08:
        network_clock = 0
        network.send({"type":"player","x":player.x,"y":player.y,"z":player.z})

    status_clock += time.dt
    if status_clock >= 1:
        status_clock = 0
        stats_text.text = f"❤️ {survival.health:.0f}/20   🍗 {survival.hunger:.0f}/20   🛡️ {survival.armor}"
        if inventory_open:
            rows = [f"{ITEMS[k]['name']}: {v}" for k,v in survival.inventory.items() if v > 0]
            inventory_text.text = "کوله‌پشتی / Inventory\n" + "\n".join(rows) + "\n\nF1-F12: ساخت | F: خوردن | G: پوشیدن زره"

    save_clock += time.dt
    if save_clock >= 10:
        save_clock = 0
        PLAYER_FILE.write_text(json.dumps({"x":player.x,"y":player.y,"z":player.z}, indent=2), encoding="utf-8")
        SURVIVAL_FILE.write_text(json.dumps(survival.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")


def on_exit():
    try:
        PLAYER_FILE.write_text(json.dumps({"x":player.x,"y":player.y,"z":player.z}, indent=2), encoding="utf-8")
        SURVIVAL_FILE.write_text(json.dumps(survival.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8")
        world.close()
        game_audio.close()
        network.close()
    except Exception:
        pass


app.run()
