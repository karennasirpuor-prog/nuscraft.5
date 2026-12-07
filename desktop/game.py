"""NusCraft 5 desktop engine bootstrap.

This is the native Python migration entry point. Existing browser-game systems
are being ported incrementally; this file deliberately does not claim that all
legacy gameplay systems have been migrated yet.
"""
from __future__ import annotations

import json
from pathlib import Path

from ursina import Ursina, Entity, Sky, color, Vec3, camera, window, application
from ursina.prefabs.first_person_controller import FirstPersonController

import os\nAPP_DIR = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / "NusCraft5"
APP_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_FILE = APP_DIR / "settings.json"


def load_settings() -> dict:
    try:
        # The launcher stores settings in the standard Windows AppData location.
        root = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))\n        path = root / "NusCraft5" / "settings.json"
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


app = Ursina(title="NusCraft 5", borderless=False)
window.color = color.rgb(125, 180, 205)
Sky()

# Temporary native-engine test scene. The full chunk generator, survival,
# creatures, crafting, audio and LAN systems are ported in subsequent stages.
for x in range(-16, 17):
    for z in range(-16, 17):
        Entity(
            model="cube",
            position=(x, -0.5, z),
            scale=(1, 1, 1),
            color=color.rgb(85, 145 + ((x * 7 + z * 3) % 25), 75),
            collider="box",
        )

player = FirstPersonController(position=Vec3(0, 2, 0), speed=5)
player.cursor.visible = True
Entity(
    parent=camera.ui,
    model="quad",
    color=color.rgba(255, 255, 255, 180),
    scale=0.008,
    position=(0, 0),
)

app.run()
