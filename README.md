# نوس‌کرفت ۵ | NusCraft 5

NusCraft is an original voxel sandbox game project. It is **not Minecraft Java Edition** and NUSCraft 5's learning agent will connect to this game's own runtime and APIs.

## Game editions in this repository

- **Browser/PWA edition:** JavaScript and Three.js. It runs offline after its first online load and stores local worlds in browser storage.
- **Native Windows desktop edition:** Python 3 with Ursina (Panda3D), with a PySide6 launcher. Its game source is in `desktop/`.

The desktop Python edition currently implements its own player controller, streamed voxel world, survival/inventory rules, creatures, SQLite world edits, and experimental LAN synchronization. The browser edition remains in the repository as a separate implementation/reference. Do not assume the two editions share a runtime or save format.

## NUSCraft 5 learning agent

The goal is to let an AI learn to play **NusCraft itself** through observations, actions, feedback, and stored experience.

The planned connection is a small game-side bridge, not a Minecraft bot protocol:

1. The game exposes a structured observation: player position, health, hunger, nearby blocks, inventory, and nearby creatures.
2. The agent sends a bounded action: move, turn, jump, mine, place, or interact.
3. The game applies the action through its existing controller and game systems.
4. The bridge returns the resulting observation and a reward/event record.
5. Training stores episodes and evaluates progress against a random-action baseline.

The first milestone should be a safe movement-only task in a dedicated test world. Mining, inventory, crafting, combat, and longer survival tasks come later.

### Important current status

- The Python desktop game has an AI-folder picker in its launcher, but that currently only stores the selected folder path. It does **not** load or control an AI model yet.
- The browser game has a small creature-behavior script/model; that is not the NUSCraft 5 player-learning agent.
- The existing NUS AI Persian language model and its checkpoints are a separate project. They must not be modified by this game integration. Reusing that model as a planner is a later experiment, not a prerequisite for movement learning.
- The bridge and learning loop are planned work; do not describe them as implemented until the code and tests exist.

## World and survival features

The game prototype includes a deterministic procedural voxel world, 16×16 chunks, caves and ore, a nominal 1,000,000 × 1,000,000 block coordinate footprint, 64-block world height, mining and block placement, inventory and crafting, health/hunger/armor, creatures, audio, local world slots, and experimental LAN play. Feature parity differs between browser and desktop editions; see the source and desktop migration notes for exact implementation status.

## Build and run

### Browser/PWA
The browser build uses Node.js and esbuild. See `package.json` and the GitHub Actions workflow.

### Python desktop
The Windows desktop runtime uses Python 3.11, Ursina, PySide6, and PyInstaller. Dependencies are listed in `requirements.txt`. The desktop build workflow is `.github/workflows/nuscraft5-windows.yml`.

## Controls

Desktop game controls include WASD movement, Space to jump, mouse look, left click to mine/attack, right click to place, Q to cycle the selected item, E for inventory, and the other shortcuts shown in the in-game help text.

## Limitations

This is an evolving original game prototype, not an official Minecraft product or a complete Minecraft-equivalent game. Browser and desktop editions are separate implementations. Public internet multiplayer, server hosting, complete survival systems, robust world backup/export, and the NUSCraft 5 player-learning bridge remain incomplete.
