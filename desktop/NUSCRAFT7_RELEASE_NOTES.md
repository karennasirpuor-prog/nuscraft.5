# NusCraft 7 — release notes

## What changed

- New desktop identity and isolated saves under `%APPDATA%\\NusCraft7`; existing NusCraft 5/6 saves are not overwritten.
- An independent Q-learning companion starts automatically. Press **B** to pause or resume it.
- Player spawn height is clamped above the generated terrain.
- A low-frequency recovery guard detects a player embedded in a solid voxel and restores the player to the top of the nearest solid block; a void fall is recovered to the terrain surface.
- Source startup checks for Ursina, PySide6, and NumPy and installs missing runtime packages.
- The Windows PyInstaller bundle explicitly collects NumPy to avoid the missing-module error previously seen in the frozen game.

## Run from source (Windows)

Use Python 3.11 (64-bit), then run from the repository root:

```powershell
py -3.11 run_nuscraft.py
```

The startup helper installs missing runtime libraries. A first-time source setup needs an internet connection to install packages; the packaged Windows application is intended to run offline.

## Validation

The Windows workflow compiles the Python sources, runs the unit tests, packages the game and launcher, builds the installer, and uploads a `NusCraft7-Windows-x64` artifact. Automated tests do not replace a real gameplay test on a clean Windows PC.

## AI scope

The built-in companion currently uses persistent tabular Q-learning for simple follow/combat decisions. It does not yet autonomously mine, craft, build, or farm, and the separate Persian NUS GPT checkpoint is not loaded by this version.
