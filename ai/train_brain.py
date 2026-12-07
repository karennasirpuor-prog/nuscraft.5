#!/usr/bin/env python3
"""Train a tiny behavior classifier for NusCraft creatures.
Uses only Python's standard library and exports weights consumed by ai.js.
"""
import json, math, random
from pathlib import Path

random.seed(41)
# Features: bias, normalized distance, player approaching, creature is timid.
samples=[]
for _ in range(1600):
    distance=random.random()
    player_approaching=random.random()
    timid=random.choice([0.0,1.0])
    # Label 1 = flee, 0 = approach. Timid creatures flee nearby;
    # hostile creatures approach when the player is close.
    flee = (timid and distance < .72) or (not timid and distance < .22 and player_approaching < .35)
    samples.append(([1.0, distance, player_approaching, timid], 1 if flee else 0))
weights=[0.0,0.0,0.0,0.0]
for epoch in range(24):
    random.shuffle(samples)
    for x,y in samples:
        score=sum(a*b for a,b in zip(weights,x))
        pred=1 if score>=0 else 0
        rate=.12
        for i in range(len(weights)):
            weights[i]+=rate*(y-pred)*x[i]
model={
 "version":1,
 "description":"Perceptron behavior model trained in Python for NusCraft offline creature AI.",
 "features":["bias","distance","player_approaching","timid"],
 "weights":[round(v,6) for v in weights],
 "threshold":0.0
}
out=Path(__file__).with_name("brain.json")
out.write_text(json.dumps(model,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print(f"Exported trained creature brain to {out}")
