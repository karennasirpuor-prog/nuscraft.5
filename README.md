# NusCraft

A browser-based 3D voxel sandbox game. This repository is now dedicated to NusCraft; the previous Nus Chat application files have been removed from the current branch.

## Play locally
Open `index.html` through a static web server (ES modules require HTTP):
- `npx serve .`
- Open the local URL in a modern desktop browser.

## Publish with GitHub Pages
In repository Settings → Pages, select **Deploy from a branch**, choose `main` and folder `/(root)`.

## Controls
- WASD: move
- Mouse: look around
- Space: jump
- Left click: break a block
- Right click: place selected block
- 1–6: select block
- Esc: pause / release mouse

## Technology
HTML, CSS, JavaScript and Three.js loaded as an ES module from jsDelivr. No backend or Python is required.

## Current prototype scope
This is an original voxel sandbox prototype, not an official Minecraft product or a complete feature-equivalent clone. It currently includes a generated block terrain, trees, distant mountains, clouds, lighting, shadows, first-person movement, jumping, block breaking and block placement. Multiplayer, crafting, inventory persistence, mobs, audio, saving worlds and mobile touch controls are not implemented yet.
