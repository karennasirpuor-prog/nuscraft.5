"""Semantic action planner and persistent experience-based skill selector."""
from __future__ import annotations
import json, random
from pathlib import Path

SKILLS=("follow","run","sit","sleep","stand","wave","grab","build","jump","attack","wait")
MOTION={"follow":"walk","run":"run","sit":"sit","sleep":"sleep","stand":"idle",
        "wave":"wave","grab":"grab","build":"build","jump":"jump","attack":"attack","wait":"idle"}

class SkillController:
    """Maps goals to body actions and learns which skills work in each coarse context."""
    def __init__(self,path:Path,rng=None):
        self.path=Path(path); self.rng=rng or random.Random(); self.q={}; self.steps=0
        self.previous=None; self.load()
    def load(self):
        try:
            data=json.loads(self.path.read_text(encoding="utf-8"))
            if data.get("format")==1 and isinstance(data.get("q"),dict):
                self.q={str(k):{a:float(v) for a,v in row.items() if a in SKILLS}
                        for k,row in data["q"].items() if isinstance(row,dict)}
                self.steps=max(0,int(data.get("steps",0)))
        except (OSError,ValueError,TypeError): self.q={}; self.steps=0
    def save(self):
        self.path.parent.mkdir(parents=True,exist_ok=True)
        tmp=self.path.with_suffix(self.path.suffix+".tmp")
        tmp.write_text(json.dumps({"format":1,"steps":self.steps,"q":self.q}),encoding="utf-8")
        tmp.replace(self.path)
    def context(self,goal,near,has_block):
        return f"{goal}:{int(near)}:{int(has_block)}"
    def choose(self,context,goal):
        candidates={"rest":("sit","sleep","stand"),"social":("wave","wait"),
          "manipulate":("grab","build","stand"),"travel":("follow","run","jump"),
          "combat":("attack","jump","run")}.get(goal,("follow","wait"))
        row=self.q.setdefault(context,{})
        if self.rng.random()<.12: return self.rng.choice(candidates)
        best=max(row.get(a,0.0) for a in candidates)
        return self.rng.choice([a for a in candidates if row.get(a,0.0)==best])
    def begin(self,context,skill): self.previous=(context,skill)
    def learn(self,reward,next_context):
        if self.previous is None:return
        context,skill=self.previous; row=self.q.setdefault(context,{})
        future=max(self.q.setdefault(next_context,{}).values(),default=0.0)
        old=row.get(skill,0.0)
        row[skill]=old+.2*(max(-2,min(2,reward))+.82*future-old)
        self.steps+=1; self.previous=None
        if self.steps%10==0:self.save()
    @staticmethod
    def motion(skill): return MOTION.get(skill,"idle")
