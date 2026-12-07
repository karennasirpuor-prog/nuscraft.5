"""Persistent Q-learning starter controller for the NusCraft 5 desktop player."""
from __future__ import annotations
import json
import random
from pathlib import Path

ACTIONS = ("forward", "turn_left", "turn_right", "attack", "jump", "wait")

class LearningAgent:
    def __init__(self, save_path: Path, alpha=0.18, gamma=0.88, epsilon=0.18, rng=None):
        self.save_path = Path(save_path)
        self.alpha, self.gamma, self.epsilon = alpha, gamma, epsilon
        self.rng = rng or random.Random()
        self.q = {}
        self.previous = None
        self.last_distance = None
        self.last_health = None
        self.steps = 0
        self.load()

    def load(self):
        try:
            data = json.loads(self.save_path.read_text(encoding="utf-8"))
            if data.get("format") != 1 or not isinstance(data.get("q"), dict):
                return
            self.q = {str(s): {a: float(v) for a, v in values.items()
                      if a in ACTIONS and isinstance(v, (int, float))}
                      for s, values in data["q"].items() if isinstance(values, dict)}
            self.steps = max(0, int(data.get("steps", 0)))
        except (OSError, ValueError, TypeError):
            self.q, self.steps = {}, 0

    def save(self):
        self.save_path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.save_path.with_suffix(self.save_path.suffix + ".tmp")
        temp.write_text(json.dumps({"format": 1, "steps": self.steps, "q": self.q},
                                   ensure_ascii=False), encoding="utf-8")
        temp.replace(self.save_path)

    def choose(self, state):
        values = self.q.setdefault(state, {})
        if self.rng.random() < self.epsilon:
            return self.rng.choice(ACTIONS)
        best = max((values.get(a, 0.0) for a in ACTIONS), default=0.0)
        return self.rng.choice([a for a in ACTIONS if values.get(a, 0.0) == best])

    def learn(self, state, action, reward, next_state):
        if action not in ACTIONS:
            raise ValueError("unknown agent action")
        old = self.q.setdefault(state, {}).get(action, 0.0)
        future = max((self.q.setdefault(next_state, {}).get(a, 0.0) for a in ACTIONS),
                     default=0.0)
        value = old + self.alpha * (reward + self.gamma * future - old)
        self.q[state][action] = max(-100.0, min(100.0, value))
        self.steps += 1

    def observe_transition(self, next_state, reward):
        if self.previous is not None:
            state, action = self.previous
            self.learn(state, action, max(-5.0, min(5.0, reward)), next_state)
        self.previous = None

    @staticmethod
    def make_state(distance, angle, health, hunger):
        if distance is None: d = 4
        elif distance < 2.5: d = 0
        elif distance < 6: d = 1
        elif distance < 12: d = 2
        else: d = 3
        a = int((angle + 180) // 45) % 8
        h = 0 if health < 6 else (1 if health < 13 else 2)
        f = 0 if hunger < 5 else (1 if hunger < 12 else 2)
        return f"{d}:{a}:{h}:{f}"

    def decide(self, state):
        action = self.choose(state)
        self.previous = (state, action)
        return action
