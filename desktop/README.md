# NusCraft 5 — Windows desktop migration

This folder is the beginning of the native Windows desktop version. The current browser implementation remains untouched as the feature reference while the game is ported to Python.

## Requirements

- Windows 10 or Windows 11, 64-bit
- Python 3.11+
- Packages from the repository root `requirements.txt`

## Run from source

```powershell
py -m pip install -r requirements.txt
py desktop/launcher.py
```

The launcher uses PySide6 and QSS for its desktop settings UI. The game prototype uses Ursina/Panda3D and does not open a browser.

## Local AI folder

Use **Select AI folder** in the launcher to register the path to the complete local AI folder. The launcher stores only the folder path in the user's AppData settings file. It does not create, train, download, or pretend to load an AI model. The real model adapter will be connected when the separate AI project provides its final runtime interface.

## Current migration status

The native Python scene is only an engine bootstrap. The previous JavaScript project contains the existing chunked world, survival, crafting, creatures, sound and LAN prototype. Those systems are not yet all ported to Python. Keep the existing root files intact until each corresponding desktop system has been implemented and tested.

## Build a Windows executable

After installing dependencies:

```powershell
py -m PyInstaller --noconfirm --clean --windowed --name NusCraft5 desktop/launcher.py
```

The distributable build is produced under `dist/NusCraft5/`. A final installer and offline dependency bundling still need a separate packaging pass.
