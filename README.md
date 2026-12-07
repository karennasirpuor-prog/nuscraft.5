# NusCraft

NusCraft is an original 3D voxel sandbox game for browsers, built with JavaScript and Three.js.

## Install and offline play
NusCraft is a Progressive Web App (PWA). Open its GitHub Pages URL once while online and wait for the game to finish loading. The service worker caches the game bundle and assets; after that, use your browser's **Install app / Add to Home Screen** option. The installed app can launch offline. A first online visit is required to download it. Browser storage can be cleared by the device/browser, so keep backups of important worlds.

## Publish
GitHub Actions builds Three.js into a local bundle and deploys the static game to GitHub Pages. Enable Pages with **GitHub Actions** as the source in repository Settings → Pages.

## Controls
WASD move · Space jump · mouse look · left click break · right click place · 1–6 select block · C save · Esc pause.

## Current features
Procedural voxel terrain, trees, mountains, clouds, lighting, shadows, first-person movement, block placement/removal, local world edits and player-position saves, PWA installation and offline cache.

## Limitations
This is an evolving prototype, not an official Minecraft product or a complete Minecraft-equivalent game. Crafting recipes, inventory/health systems, creatures, audio, mobile touch controls and multiplayer are not yet implemented. Offline availability begins only after the first successful online load and installation.

## Python-powered creature AI
The build pipeline runs `ai/train_brain.py` with Python's standard library to train a small creature-behavior classifier and export `ai/brain.json`. The browser bundles that model into the game, so creature decisions run locally in JavaScript and remain available offline; no Python server or internet connection is needed while playing. Timid creatures flee from nearby players, while hostile slimes approach when close.
