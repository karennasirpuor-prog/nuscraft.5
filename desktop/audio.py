"""Procedurally generated, fully offline NusCraft audio."""
from __future__ import annotations

import math
import struct
import wave
from pathlib import Path
import os

from ursina import Audio

RATE = 22050
CACHE = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming")) / "NusCraft5" / "audio"
CACHE.mkdir(parents=True, exist_ok=True)


def _write_tone(path: Path, notes: list[tuple[float,float]], duration: float,
                volume: float = 0.22, noise: float = 0.0) -> None:
    count = int(RATE*duration)
    samples = bytearray()
    for i in range(count):
        t = i/RATE
        frequency = notes[0][0]
        for start, freq in notes:
            if t >= start:
                frequency = freq
        envelope = min(1.0,t*35) * min(1.0,(duration-t)*12)
        value = math.sin(2*math.pi*frequency*t)
        value += 0.22*math.sin(2*math.pi*frequency*2*t)
        if noise:
            # Deterministic pseudo-noise avoids external assets and random seeds.
            n = math.sin(i*12.9898)*43758.5453
            value += noise*((n-math.floor(n))*2-1)
        sample = max(-1,min(1,value*volume*envelope))
        samples.extend(struct.pack("<h",int(sample*32767)))
    with wave.open(str(path),"wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(samples)


def prepare_audio() -> dict[str,Path]:
    files = {
        "break": CACHE/"break.wav",
        "hit": CACHE/"hit.wav",
        "music": CACHE/"ambient.wav",
    }
    if not files["break"].exists():
        _write_tone(files["break"],[(0,180),(0.035,120)],0.12,0.28,0.7)
    if not files["hit"].exists():
        _write_tone(files["hit"],[(0,110),(0.06,75)],0.18,0.32,0.15)
    if not files["music"].exists():
        scale = [220.0,261.63,293.66,329.63,392.0,329.63,293.66,261.63]
        notes = [(i*0.7,n) for i,n in enumerate(scale)]
        _write_tone(files["music"],notes,5.6,0.09)
    return files


class GameAudio:
    def __init__(self):
        self.enabled = True
        self.files = prepare_audio()
        self.music = None
        try:
            self.music = Audio(str(self.files["music"]), autoplay=True, loop=True, volume=0.35)
        except Exception:
            self.enabled = False

    def toggle(self) -> bool:
        self.enabled = not self.enabled
        try:
            if self.music:
                self.music.volume = 0.35 if self.enabled else 0
        except Exception:
            pass
        return self.enabled

    def play(self, name: str) -> None:
        if not self.enabled or name not in self.files or name == "music":
            return
        try:
            Audio(str(self.files[name]), autoplay=True, loop=False, auto_destroy=True, volume=0.7)
        except Exception:
            pass

    def close(self) -> None:
        try:
            if self.music:
                self.music.stop()
        except Exception:
            pass
