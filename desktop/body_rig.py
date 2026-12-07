"""Procedural articulated humanoid rig with independently animated fingers."""
from __future__ import annotations
import math
from ursina import Entity, color

def gait_swing(phase: float, amplitude: float = 32.0) -> float:
    return math.sin(phase * math.tau) * amplitude

class HumanoidRig:
    PARTS = ("head","torso","left_upper_arm","left_forearm","left_hand",
             "right_upper_arm","right_forearm","right_hand","left_thigh",
             "left_shin","left_foot","right_thigh","right_shin","right_foot")
    def __init__(self, root: Entity):
        self.root=root; self.phase=0.0; self.fingers={"left":[],"right":[]}
        self.torso=self._part(root,"cube",(0,1.35,0),(.48,.66,.28),color.rgb(55,145,205))
        self.head_pivot=Entity(parent=root,position=(0,1.75,0))
        self.head=self._part(self.head_pivot,"sphere",(0,.22,0),(.34,.38,.32),color.rgb(235,190,150))
        self._part(self.head_pivot,"cube",(0,.39,-.025),(.35,.12,.34),color.rgb(65,45,35))
        self.left_arm=self._make_arm(root,-1,"left")
        self.right_arm=self._make_arm(root,1,"right")
        self.left_leg=self._make_leg(root,-1)
        self.right_leg=self._make_leg(root,1)
        self.action="idle"
    @staticmethod
    def _part(parent,model,position,scale,tint):
        return Entity(parent=parent,model=model,position=position,scale=scale,color=tint)
    def _make_arm(self,root,side,label):
        pivot=Entity(parent=root,position=(.34*side,1.62,0))
        self._part(pivot,"cube",(0,-.22,0),(.19,.48,.20),color.rgb(55,145,205))
        elbow=Entity(parent=pivot,position=(0,-.43,0))
        self._part(elbow,"cube",(0,-.19,0),(.16,.40,.17),color.rgb(225,175,135))
        hand=Entity(parent=elbow,position=(0,-.40,0))
        self._part(hand,"sphere",(0,0,0),(.17,.16,.17),color.rgb(235,190,150))
        for i in range(5):
            finger=Entity(parent=hand,position=((i-2)*.055,-.075,.035))
            self._part(finger,"cube",(0,-.055,0),(.035,.12,.035),color.rgb(235,190,150))
            self.fingers[label].append(finger)
        setattr(self,label+"_forearm",elbow); setattr(self,label+"_hand",hand)
        return pivot
    def _make_leg(self,root,side):
        pivot=Entity(parent=root,position=(.15*side,.88,0))
        self._part(pivot,"cube",(0,-.22,0),(.22,.48,.23),color.rgb(45,65,105))
        knee=Entity(parent=pivot,position=(0,-.43,0))
        self._part(knee,"cube",(0,-.19,0),(.20,.38,.21),color.rgb(45,65,105))
        self._part(knee,"cube",(0,-.39,.07),(.22,.12,.34),color.rgb(35,35,42))
        setattr(self,"left_knee" if side<0 else "right_knee",knee)
        return pivot
    def set_fingers(self,hand:str, curl:float):
        """Curl is clamped from 0 (open palm) to 1 (closed grip)."""
        curl=max(0.0,min(1.0,float(curl)))
        for i,finger in enumerate(self.fingers[hand]):
            finger.rotation_x=75.0*curl
            finger.rotation_z=(i-2)*3.0*curl
    def set_action(self,action:str):
        self.action=action
        if action in ("grab","carry"): self.set_fingers("right",.9)
        elif action in ("release","build","wave","idle","run","walk"): self.set_fingers("right",0)
        if action in ("grab","carry"): self.set_fingers("left",.15)
        elif action not in ("grab","carry"): self.set_fingers("left",0)
    def update(self,dt:float,moving:bool=False,action:str="wait",vertical_velocity:float=0.0):
        self.phase=(self.phase+max(0,dt)*(3.6 if action=="run" else 2.4 if moving else .7))%1
        swing=gait_swing(self.phase,42 if action=="run" else 32) if moving else 2*math.sin(self.phase*math.tau)
        self.left_leg.rotation_x=swing; self.right_leg.rotation_x=-swing
        self.left_arm.rotation_x=-swing*.85; self.right_arm.rotation_x=swing*.85
        self.head_pivot.rotation_y=math.sin(self.phase*math.tau)*(3 if moving else 1.5)
        self.torso.scale_y=.66+.012*math.sin(self.phase*math.tau)
        self.left_knee.rotation_x=max(0,swing)*.45
        self.right_knee.rotation_x=max(0,-swing)*.45
        if action=="sit":
            self.left_leg.rotation_x=self.right_leg.rotation_x=-82
            self.left_knee.rotation_x=self.right_knee.rotation_x=95
            self.torso.rotation_x=12
        elif action=="sleep":
            self.torso.rotation_x=82
            self.head_pivot.rotation_x=-10
            self.left_arm.rotation_x=self.right_arm.rotation_x=15
            self.left_leg.rotation_x=self.right_leg.rotation_x=8
        else:
            self.torso.rotation_x=0; self.head_pivot.rotation_x=0
        if action=="wave": self.right_arm.rotation_x=-115; self.right_arm.rotation_z=-18
        elif action in ("grab","carry","build"): self.right_arm.rotation_x=-48; self.right_arm.rotation_z=-8
        elif action=="attack": self.right_arm.rotation_x=-70; self.right_arm.rotation_z=-12
        else: self.right_arm.rotation_z=0
        if vertical_velocity>.5:
            self.left_arm.rotation_x=self.right_arm.rotation_x=-65
            self.left_leg.rotation_x=self.right_leg.rotation_x=18
