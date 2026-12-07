from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
DESKTOP = ROOT / "desktop"
LAUNCHER = DESKTOP / "launcher.py"
REQUIREMENTS = ROOT / "requirements.txt"
MIN_PYTHON = (3, 11)


def pause() -> None:
    try:
        input("\nPress Enter to close...")
    except EOFError:
        pass


def fail(message: str, code: int = 1) -> int:
    print("\nNusCraft 7 - startup error")
    print(message)
    pause()
    return code


def relaunch_with_python_311() -> int:
    py_launcher = shutil.which("py")
    if not py_launcher:
        return fail(
            "NusCraft 7 desktop requires Python 3.11 or newer.\n"
            "Python 3.7.2 is too old. Install Python 3.11 (64-bit), "
            "then run this file again.\n"
            "You can also start it with: py -3.11 run_nuscraft.py"
        )

    print("Current Python is too old. Trying the Windows Python launcher (Python 3.11)...")
    result = subprocess.run([py_launcher, "-3.11", str(Path(__file__).resolve())], cwd=str(ROOT))
    return result.returncode


def ensure_runtime_packages() -> bool:
    missing = []
    for module in ("ursina", "PySide6", "numpy"):
        if importlib.util.find_spec(module) is None:
            missing.append(module)

    if not missing:
        return True

    print("Installing missing NusCraft 7 runtime packages:", ", ".join(missing))
    command = [
        sys.executable, "-m", "pip", "install",
        "ursina>=7.0.0", "PySide6>=6.7.0", "numpy>=1.26.4,<3"
    ]
    result = subprocess.run(command, cwd=str(ROOT))
    return result.returncode == 0


def main() -> int:
    if sys.version_info[:2] < MIN_PYTHON:
        return relaunch_with_python_311()

    if not LAUNCHER.is_file():
        return fail("desktop/launcher.py was not found. Extract the complete NusCraft 7 folder first.")

    if not ensure_runtime_packages():
        return fail(
            "Could not install the required packages. Check your internet connection, "
            "then run: py -3.11 -m pip install ursina PySide6"
        )

    print("Starting NusCraft 7 desktop launcher...")
    return subprocess.run(
        [sys.executable, str(LAUNCHER)],
        cwd=str(DESKTOP)
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
