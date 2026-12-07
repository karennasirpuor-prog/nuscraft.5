# NusCraft 5 porting checklist

The following feature inventory is the compatibility target. Do not remove the legacy implementation until its desktop replacement is verified.

- [ ] 1,000,000 x 1,000,000 nominal world, 64-block height, streamed 16x16 chunks
- [ ] Bedrock, caves, coal/iron/gold/diamond veins, procedural forests
- [ ] Chunk unload and persistent block edits
- [ ] Survival health, hunger, armor, food and inventory
- [ ] Crafting recipes, tools, mining tiers, furnace and torches
- [ ] Hostile/passive creatures, health, combat and drops
- [ ] Keyboard/mouse first-person movement and camera
- [ ] Sound effects and generated ambient music
- [ ] Save/load multiple local worlds
- [ ] Experimental LAN peer-to-peer multiplayer
- [ ] Settings screen and complete local AI folder selection
- [ ] Offline Windows packaging and clean-machine test

The first commit provides the Python desktop launcher, QSS styling, AI-folder path setting, and a minimal Ursina engine smoke-test scene. It is not yet a complete port of the legacy game.
