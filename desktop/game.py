"""NusCraft 7 native desktop game entry point."""
from __future__ import annotations

import json
import math
import os
from pathlib import Path

from ursina import (
    Ursina, Entity, Sky, color, Vec3, camera, window, application,
    Text, raycast, time
)
from ursina.prefabs.first_person_controller import FirstPersonController
from ursina.lights import DirectionalLight, AmbientLight
from ursina.shaders import lit_with_shadows_shader

from world import VoxelWorld, terrain_height, CHUNK_SIZE
from survival import Survival, ITEMS, RECIPES
from creatures import CreatureSystem
from audio import GameAudio
from network import LanSession
from environment import Environment
from ai_agent import LearningAgent
from companion import AICompanion

APP_DIR = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / "NusCraft7"
APP_DIR.mkdir(parents=True, exist_ok=True)
WORLD_DB = APP_DIR / "worlds.sqlite3"
SETTINGS_FILE = APP_DIR / "settings.json"
BLOCKS = ["grass", "dirt", "stone", "wood", "leaves", "brick", "furnace", "torch"]
BLOCK_LABELS = ["چمن", "خاک", "سنگ", "چوب", "برگ", "آجر", "کوره", "مشعل"]
active_slot = "world-1"


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def player_file(slot: str) -> Path:
    return APP_DIR / f"player-{slot}.json"


def survival_file(slot: str) -> Path:
    return APP_DIR / f"survival-{slot}.json"


app = Ursina(title="NusCraft 7", borderless=False)
window.color = color.rgb(125, 180, 205)
Entity.default_shader = lit_with_shadows_shader
AmbientLight(color=color.rgba(125,135,145,255))
sun = DirectionalLight(shadows=False)
sun.look_at(Vec3(-1,-1,-1))
Sky()
environment = Environment()

world = VoxelWorld(WORLD_DB, active_slot)
survival = Survival(read_json(survival_file(active_slot)))
saved = read_json(player_file(active_slot))
spawn_x, spawn_z = float(saved.get("x", 0)), float(saved.get("z", 0))
surface_y = terrain_height(int(spawn_x), int(spawn_z)) + 2.5
spawn_y = max(float(saved.get("y", surface_y)), surface_y)
player = FirstPersonController(position=Vec3(spawn_x, spawn_y, spawn_z), speed=5)
player.cursor.visible = False
player.gravity = 0.8

creatures = CreatureSystem(terrain_height)
game_audio = GameAudio()
network = LanSession()
agent = LearningAgent(APP_DIR / "nuscraft7_agent_q.json")
agent_enabled = False
agent_clock = 0.0
companion = None
remote_player = None
network_clock = 0.0
settings = read_json(SETTINGS_FILE)

Entity(parent=camera.ui, model="quad", color=color.rgba(255,255,255,220),
       scale=(0.008,0.008), position=(0,0))
Text("NUSCRAFT 7", position=(-0.86,0.46), scale=1.2, color=color.rgb(125,235,199))
Text("WASD حرکت | Space پرش | کلیک چپ کندن | راست‌کلیک گذاشتن | Q انتخاب وسیله | M صدا | V حمله | E کوله‌پشتی | B همراه هوشمند | N کنترل آزمایشی",
     position=(-0.86,-0.46), scale=0.62, color=color.white)
stats_text = Text("", position=(0.35,0.46), scale=0.72, color=color.white)
inventory_text = Text("", position=(-0.55,0.30), scale=0.68, color=color.white, background=True)
inventory_text.enabled = False

selected_index = 0
inventory_open = False
recipe_index = 0
last_chunk = None
save_clock = 0.0
ground_check_clock = 0.0
status_clock = 0.0
pending_mine = None


def notify(message: str) -> None:
    stats_text.text = f"❤️ {survival.health:.0f}/20   🍗 {survival.hunger:.0f}/20   🛡️ {survival.armor} | {message}"


def save_current() -> None:
    player_file(active_slot).write_text(
        json.dumps({"x":player.x,"y":player.y,"z":player.z}, indent=2), encoding="utf-8"
    )
    survival_file(active_slot).write_text(
        json.dumps(survival.to_dict(), ensure_ascii=False, indent=2), encoding="utf-8"
    )


def switch_world(slot: str) -> None:
    global active_slot, world, survival, creatures, last_chunk, pending_mine
    save_current()
    pending_mine = None
    creatures.close()
    world.close()
    active_slot = slot
    world = VoxelWorld(WORLD_DB, active_slot)
    survival = Survival(read_json(survival_file(active_slot)))
    saved_player = read_json(player_file(active_slot))
    x,z = float(saved_player.get("x",0)),float(saved_player.get("z",0))
    surface_y = terrain_height(int(x), int(z)) + 2.5
    y = max(float(saved_player.get("y", surface_y)), surface_y)
    player.position = Vec3(x,y,z)
    player.velocity = Vec3(0,0,0)
    creatures = CreatureSystem(terrain_height)
    world.update_around(x,z)
    last_chunk = (int(x // CHUNK_SIZE),int(z // CHUNK_SIZE))
    notify("جهان بارگذاری شد: " + slot)


def targeted_block():
    hit = raycast(camera.world_position, camera.forward, distance=6, ignore=(player,))
    if not hit.hit or not getattr(hit.entity, "name", "").startswith("chunk-"):
        return None
    point = hit.world_point - hit.world_normal * 0.01
    return (int(math.floor(point.x)), int(math.floor(point.y)), int(math.floor(point.z))), hit


def input(key):
    global selected_index, inventory_open, recipe_index, pending_mine, companion, agent_enabled
    if key in ("f2","f3","f4") and not inventory_open:
        switch_world("world-" + str(int(key[1:])-1))
        return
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
    if key == "b":
        if companion is None:
            companion_x, companion_z = player.x + 2, player.z + 2
            companion_y = terrain_height(round(companion_x), round(companion_z)) + 0.85
            companion = AICompanion(
                Vec3(companion_x, companion_y, companion_z), terrain_height,
                APP_DIR / "nuscraft7_companion_q.json"
            )
            notify("همراه هوشمند مستقل وارد جهان شد")
        else:
            companion.enabled = not companion.enabled
            companion.body.enabled = companion.enabled
            notify("همراه هوشمند فعال شد" if companion.enabled else "همراه هوشمند متوقف شد")
        return
    if key == "n":
        agent_enabled = not agent_enabled
        agent.previous = None
        notify("کنترل آزمایشی بازیکن روشن شد" if agent_enabled else "کنترل آزمایشی بازیکن خاموش شد")
        return
    if key == "m":
        notify("صدا روشن شد" if game_audio.toggle() else "صدا خاموش شد")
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
    if inventory_open and key in ("[","]"):
        recipe_index = (recipe_index + (1 if key == "]" else -1)) % len(RECIPES)
        return
    if inventory_open and key == "enter":
        item, _count, _cost = RECIPES[recipe_index]
        notify(survival.craft(recipe_index))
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
    if key == "q":
        available = [item for item,count in survival.inventory.items() if count > 0]
        if available:
            try:
                current = available.index(survival.selected)
            except ValueError:
                current = -1
            survival.selected = available[(current+1) % len(available)]
            notify("وسیله انتخاب‌شده: " + ITEMS[survival.selected]["name"])
        return
    if key in tuple(str(n) for n in range(1,9)) and not inventory_open:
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
        duration = max(0.08, 0.65 / survival.mining_speed(block))
        pending_mine = {"pos":(x,y,z),"block":block,"remaining":duration}
        notify("در حال کندن: " + block)
    elif key == "right mouse down":
        target = targeted_block()
        if not target:
            return
        (_x,_y,_z), hit = target
        point = hit.world_point + hit.world_normal * 0.51
        x,y,z = int(math.floor(point.x)),int(math.floor(point.y)),int(math.floor(point.z))
        if abs(x-player.x) <= 1 and abs(z-player.z) <= 1 and abs(y-player.y) <= 2:
            return
        chosen = BLOCKS[selected_index]
        if world.block_at(x,y,z) is None and survival.inventory.get(chosen,0) > 0:
            world.set_block(x,y,z,chosen)
            network.send({"type":"block","x":x,"y":y,"z":z,"block":chosen})
            survival.give(chosen,-1)
            notify("بلوک گذاشته شد: " + BLOCK_LABELS[selected_index])
        elif survival.inventory.get(chosen,0) <= 0:
            notify("از این بلوک در کوله‌پشتی نداری")
    elif key == "escape":
        application.quit()


def update():
    global last_chunk, save_clock, ground_check_clock, status_clock, network_clock, remote_player, pending_mine, agent_clock
    chunk = (int(player.x // CHUNK_SIZE), int(player.z // CHUNK_SIZE))
    if chunk != last_chunk:
        world.update_around(player.x, player.z)
        last_chunk = chunk

    if pending_mine:
        pending_mine["remaining"] -= time.dt
        if pending_mine["remaining"] <= 0:
            x,y,z = pending_mine["pos"]
            block = pending_mine["block"]
            if world.block_at(x,y,z) == block:
                world.set_block(x,y,z,None)
                network.send({"type":"block","x":x,"y":y,"z":z,"block":None})
                game_audio.play("break")
                drop = "coal" if block == "coal_ore" else ("dirt" if block == "grass" else block)
                survival.give(drop,1)
                notify("بلوک شکسته شد: " + block)
            pending_mine = None
    ground_check_clock += time.dt
    if ground_check_clock >= 0.10:
        ground_check_clock = 0.0
        if world.recover_player_if_embedded(player):
            notify("جای بازیکن ایمن‌سازی شد")
    survival.tick(time.dt)
    creatures.update(player,survival)
    if companion is not None:
        companion.update(player, creatures, time.dt)
    environment.update(time.dt)

    if agent_enabled:
        agent_clock += time.dt
        if agent_clock >= 0.28:
            agent_clock = 0.0
            hostile = [c for c in creatures.creatures if c.hostile and c.body.enabled]
            target = min(hostile, key=lambda c: (c.body.position-player.position).length(),
                         default=None)
            distance_to_target = ((target.body.position-player.position).length()
                                  if target else None)
            if target is not None:
                dx, dz = target.body.x-player.x, target.body.z-player.z
                desired = math.degrees(math.atan2(dx, dz))
                relative = (desired-player.rotation_y+180) % 360-180
            else:
                relative = 0.0
            state = agent.make_state(distance_to_target, relative,
                                     survival.health, survival.hunger)
            reward = 0.015
            if agent.last_distance is not None and distance_to_target is not None:
                reward += max(-1.0, min(1.0, agent.last_distance-distance_to_target)) * 0.12
            if agent.last_health is not None:
                reward += (survival.health-agent.last_health) * 0.5
            reward += getattr(agent, "reward_bonus", 0.0)
            agent.reward_bonus = 0.0
            agent.observe_transition(state, reward)
            action = agent.decide(state)
            if action == "turn_left":
                player.rotation_y -= 25
            elif action == "turn_right":
                player.rotation_y += 25
            elif action == "forward":
                direction = Vec3(player.forward.x, 0, player.forward.z).normalized()
                obstacle = raycast(player.position+Vec3(0,0.8,0), direction,
                                   distance=0.65, ignore=(player,))
                if not obstacle.hit:
                    player.position += direction * (player.speed * 0.28)
                else:
                    agent.reward_bonus = -0.15
            elif action == "jump":
                player.jump()
            elif action == "attack" and distance_to_target is not None and distance_to_target < 3.2:
                before = target.health
                creatures.attack_nearby(player,survival)
                if target.health < before:
                    agent.reward_bonus = 0.8
            agent.last_distance = distance_to_target
            agent.last_health = survival.health
            if agent.steps and agent.steps % 25 == 0:
                agent.save()

    for packet in network.poll():
        if packet.get("type") == "player":
            if remote_player is None:
                remote_player = Entity(model="cube", color=color.azure,
                                       scale=(0.7,1.8,0.7), collider=None)
            remote_player.position = Vec3(
                float(packet.get("x",0)), float(packet.get("y",0)), float(packet.get("z",0))
            )
        elif packet.get("type") == "block":
            try:
                world.set_block(int(packet["x"]),int(packet["y"]),int(packet["z"]),packet.get("block"))
            except (KeyError,TypeError,ValueError):
                pass

    network_clock += time.dt
    if network_clock >= 0.08:
        network_clock = 0
        network.send({"type":"player","x":player.x,"y":player.y,"z":player.z})

    status_clock += time.dt
    if status_clock >= 1:
        status_clock = 0
        stats_text.text = (
            f"❤️ {survival.health:.0f}/20   🍗 {survival.hunger:.0f}/20   "
            f"🛡️ {survival.armor}   {active_slot}   {network.status}"
        )
        if inventory_open:
            rows = [f"{ITEMS[k]['name']}: {v}" for k,v in survival.inventory.items() if v > 0]
            recipe_item, recipe_count, recipe_cost = RECIPES[recipe_index]
            costs = "، ".join(f"{ITEMS.get(k,{'name':k})['name']}×{v}" for k,v in recipe_cost.items())
            inventory_text.text = (
                "کوله‌پشتی / Inventory\n" + "\n".join(rows) +
                f"\n\nوسیله فعال: {ITEMS[survival.selected]['name']}" +
                f"\nدستور {recipe_index+1}: {ITEMS[recipe_item]['name']} ×{recipe_count} ({costs})" +
                "\n[ و ] تغییر دستور، Enter ساخت، Q انتخاب وسیله، F خوردن، G پوشیدن زره"
            )

    save_clock += time.dt
    if save_clock >= 10:
        save_clock = 0
        save_current()


def on_exit():
    try:
        save_current()
        world.close()
        game_audio.close()
        network.close()
        agent.save()
        if companion is not None:
            companion.close()
        environment.close()
    except Exception:
        pass


world.update_around(spawn_x,spawn_z)
# Spawn the independent learning companion automatically in every new session.
companion = AICompanion(
    Vec3(spawn_x + 2, terrain_height(round(spawn_x + 2), round(spawn_z + 2)) + 0.85, spawn_z + 2),
    terrain_height, APP_DIR / "nuscraft7_companion_q.json"
)
last_chunk = (int(spawn_x // CHUNK_SIZE),int(spawn_z // CHUNK_SIZE))
app.run()
