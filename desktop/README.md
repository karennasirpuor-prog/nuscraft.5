# NusCraft 7 — Windows desktop edition

This repository now contains the beginning of a native Python desktop edition alongside the original browser implementation. The browser files are retained as the compatibility reference; they have not been deleted.

## Target platform

- Windows 10 and Windows 11, 64-bit
- Python 3.11 for source development
- PySide6 desktop launcher with QSS styling
- Ursina/Panda3D 3D game runtime
- Local SQLite world-edit storage and JSON player/survival saves
- No browser window and no internet dependency during gameplay

## Run from source

From the repository root in PowerShell:

```powershell
py -m pip install -r requirements.txt
py desktop/launcher.py
```

The first launch creates local settings and save files under the current Windows user's AppData\Roaming\NusCraft7 folder.

## Controls

- WASD: move; mouse: look; Space: jump
- Left click: mine the targeted block (tool speed affects mining time)
- Right click: place the selected hotbar block
- 1–8: choose grass, dirt, stone, wood, leaves, brick, furnace, or torch
- Q: cycle through owned inventory items, including tools and food
- E: show/hide inventory
- F1–F12: craft one of the first twelve recipes while inventory is open
- [ and ] then Enter: browse and craft recipes
- F: eat selected food while inventory is open
- G: equip selected armor while inventory is open
- M: mute/unmute generated music and sound effects
- V: attack a nearby creature
- B: pause/resume the humanoid AI companion (spawned automatically when the world starts)
- N: toggle the experimental player-control agent (temporarily takes over your character)
- F2/F3/F4: switch between three local world slots
- F9: host a direct LAN session on TCP port 47825
- F10: connect to the LAN IP saved in the launcher

## In-game learning agent

A humanoid learning companion spawns automatically beside the human player. Its articulated head, torso, arms, forearms, hands, legs and feet are animated procedurally; it swings its arms and legs while walking, raises its arms while jumping, and performs a simple punch pose when attacking. The actor root remains separate from the visible rig so navigation and combat can continue to use the existing position API. Jumping now uses vertical velocity and gravity rather than a one-frame position nudge. Press **B** to pause/resume it. Its experience is saved separately to `%APPDATA%\\NusCraft7\\nuscraft7_companion_q.json`. The companion learns using its own saved Q-learning table; it is not the separate Persian NUS language model. Press **N** for the older experimental mode that takes over the human player's controls. The companion is still an early prototype: it does not yet mine/build/craft autonomously, and hostile creatures still primarily target the human player. The humanoid animation is procedural placeholder geometry, not a skinned character model or a learned motion-capture policy.

## Local AI folder

The launcher can register a complete local AI folder. At this stage it stores the selected folder path only. It does not create, train, download, or claim to load an AI model. The real loader must be connected to the separate AI project's agreed runtime format later.

## Current implementation status

The desktop branch now contains streamed 16x16 voxel chunks, the legacy world's nominal coordinate bounds and 64-block height, procedural terrain/caves/ores/trees, distant mountain silhouettes, moving clouds, water visuals, bedrock, editable blocks saved in SQLite, three local save slots, survival statistics, inventory, crafting, tools and mining tiers, armor, food, basic creatures/combat/drops, generated offline audio, and experimental direct TCP LAN player/block synchronization.

This is an active migration, not a feature-complete release. The Python game has not yet been manually tested interactively on Windows in this development environment; the automated Windows build and unit-test workflow is the current validation gate. The old browser version includes additional details that still need parity work, such as a complete furnace smelting interface, richer creature behavior, and a polished inventory/equipment UI. LAN mode is an experimental one-peer local-network feature, not public internet matchmaking.

## Windows build

A GitHub Actions workflow is configured at `.github/workflows/nuscraft5-windows.yml`. It checks Python syntax, runs the survival unit tests, packages the game and launcher separately, assembles an offline application folder, and attempts to create an Inno Setup installer. A downloadable installer should only be considered ready after that workflow succeeds and the resulting build is tested on a clean Windows 10/11 machine.
