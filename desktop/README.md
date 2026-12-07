# NusCraft humanoid companion — expanded prototype

The companion now has a semantic body/action layer in addition to the procedural rig:
- Explicit body-part inventory (head, torso, upper arms, forearms, hands, thighs, shins and feet).
- Five independently articulated fingers on each hand, with open/close grip controls.
- Semantic poses for idle/stand, walk/run, sit, sleep, wave, grab/carry, build, jump and attack.
- A skill selector maps coarse goals (travel, rest, social, manipulate, combat) to actions.
- A persistent experience table updates action values from success/failure feedback.
- The companion can collect a nearby loose-world block only through its explicit build task, then place an inventory block adjacent to itself. It does not modify bedrock or overwrite occupied cells.

## Important limits
This remains a procedural prototype made of Ursina primitive entities, not a scanned anatomical model, full physics-based hand, or learned neural motor controller. "Recognizing" its body means an internal named-part map, not computer vision or self-awareness. Finger movement is articulated animation; object contact/grasp is approximated by a nearby-block interaction. The learning policy is tabular reinforcement learning over coarse goals, not general intelligence. Verify visually in the Windows Ursina runtime before treating it as production-ready.
