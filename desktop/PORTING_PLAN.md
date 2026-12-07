# NusCraft 5 migration checklist

The original browser implementation remains in the repository as a separate edition and feature reference. Do not remove it until the corresponding desktop behavior is implemented and tested.

## Implemented in the Python desktop code (runtime validation still pending)

- [x] Nominal 1,000,000 x 1,000,000 coordinate range and 64-block world height
- [x] Streamed 16x16 chunks around the player; distant chunks unload
- [x] Bedrock, procedural terrain, caves, coal/iron/gold/diamond ore generation
- [x] Procedural trees, distant mountain silhouettes, moving clouds, water visuals, block edits and SQLite persistence
- [x] Three local world slots with separate player and survival saves
- [x] First-person keyboard/mouse movement and block placement/mining
- [x] Survival health, hunger, armor, inventory, food and equipment rules
- [x] Tool recipes, mining tier checks and mining-speed timing
- [x] Basic passive/hostile creatures, chasing, combat and drops
- [x] Procedurally generated offline sound effects and ambient music
- [x] Experimental direct TCP LAN player and block synchronization
- [x] PySide6 launcher, QSS styling, local AI-folder selection
- [x] Windows build workflow and Inno Setup installer recipe

## Still needs parity work or manual testing

- [ ] Verify chunk mesh rendering/collision and performance on Windows 10/11
- [ ] Verify world edits, chunk-boundary edits and all three save slots in a real session
- [ ] Complete furnace fuel/smelting interface and torch lighting
- [ ] Expand creature types, animations, health feedback and drops
- [ ] Polish inventory, hotbar, armor slots, crafting and death/respawn UI
- [ ] Test LAN host/client on two Windows devices; document firewall permission and IP steps
- [ ] Implement and test the NusCraft 5 player-learning bridge described in [AI_INTEGRATION.md](AI_INTEGRATION.md)
- [ ] Build and test the installer on clean Windows 10 and Windows 11 systems
- [ ] Verify offline operation after installation with network disabled

## Important boundaries

NusCraft 5 is intended to control **this NusCraft game's own Python/Ursina desktop runtime**, not Minecraft Java Edition. The AI folder option currently only records a folder path; it does not load a model or control the player. The existing `ai/train_brain.py` trains a small behavior classifier for in-game creatures; it is not the player-learning agent. The browser edition is a separate JavaScript/Three.js implementation and will need its own adapter if AI control is added there.

The AI bridge is planned work. Begin with read-only observations, then movement-only control in a local test world. Keep the existing NUS AI model/checkpoints and training process separate and untouched. LAN multiplayer is direct local-network connectivity for one peer; it is not an online public server or matchmaking service.
