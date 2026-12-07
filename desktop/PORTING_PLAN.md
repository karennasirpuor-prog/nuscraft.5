# NusCraft 5 migration checklist

The original browser implementation remains in the repository as the feature reference. Do not remove it until the corresponding desktop behavior is implemented and tested.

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
- [ ] Restore distant mountain silhouettes, clouds and water visuals
- [ ] Complete furnace fuel/smelting interface and torch lighting
- [ ] Expand creature types, animations, health feedback and drops
- [ ] Polish inventory, hotbar, armor slots, crafting and death/respawn UI
- [ ] Test LAN host/client on two Windows devices; document firewall permission and IP steps
- [ ] Connect the AI folder to the separate AI project's real model/runtime interface when available
- [ ] Build and test the installer on clean Windows 10 and Windows 11 systems
- [ ] Verify offline operation after installation with network disabled

## Important boundaries

The AI folder option only records a folder path. No AI model is fabricated, trained, downloaded, or loaded by this game yet. LAN multiplayer is direct local-network connectivity for one peer; it is not an online public server or matchmaking service. The browser implementation is retained until all desktop replacements are verified.
