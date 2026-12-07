# NusCraft

NusCraft is an original offline-first voxel sandbox prototype built with Three.js.

## World generation
- Deterministic procedural world with a nominal footprint of **1,000,000 × 1,000,000 blocks** (coordinates ±500,000).
- World height is **64 blocks**; Y=0 is an unbreakable Bedrock layer.
- Terrain is generated in 16×16 chunks around the player and distant chunks are unloaded.
- Procedural underground caves and coal, iron, gold and diamond ore.
- Chunk streaming keeps the entire million-block map from being loaded into memory at once.

## Survival systems currently included
- Local inventory, block placement and collection.
- Crafting recipes for planks, sticks, tools, weapons, selected armor, furnace, torches and food/equipment.
- Tool speed and pickaxe tier requirements for mining ores.
- Health, hunger, armor values, eating and basic hostile-creature attacks.
- Basic creature drops, sound effects and synthesized ambient music.
- Touch movement, jump, mine/place/attack controls and touch camera look.
- Three local world slots using IndexedDB.

## Multiplayer
The current multiplayer experiment is **peer-to-peer on a shared local network (LAN)** using WebRTC data channels. Players exchange an offer/answer text code manually in the multiplayer panel. It synchronizes player position and block edits. It is not a public internet matchmaking service; reliable internet multiplayer would require a hosted signaling service and STUN/TURN infrastructure.

## Offline installation
NusCraft is a PWA. Open the GitHub Pages URL once while online and let the bundled game download and cache. After that, the installed app can launch offline. A first online visit is required. Browser storage can be cleared by the device/browser, so export/backup support is still recommended for valuable worlds.

## Publish and build
GitHub Actions runs the Python creature-model training step, bundles all browser modules with esbuild, and deploys the static PWA to GitHub Pages. Enable Pages with **GitHub Actions** as the source in repository Settings → Pages.

## Controls
Desktop: WASD, Space, mouse look, left click mine/attack, right click place, E inventory, 1–6 hotbar, C quick-save, Esc release pointer.
Mobile: on-screen movement/jump/mine/place/attack controls; drag on the game view to look around.

## Important limitations
This is an evolving prototype, not an official Minecraft product or a complete Minecraft-equivalent game. The world is generated procedurally and streamed, but the current chunk renderer, survival catalogue, combat, crafting and LAN networking are early implementations. Not every Minecraft block, item, enchantment, mob, recipe, dimension or survival mechanic is implemented. Public internet multiplayer, server hosting, account systems, advanced pathfinding, full furnace progression, complete armor/tool durability and robust world backup/export remain future work.
