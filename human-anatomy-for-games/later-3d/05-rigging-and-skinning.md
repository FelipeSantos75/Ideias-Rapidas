# Rigging and skinning

## A practical hierarchy

```
root                     on the ground, moves with the character
└─ hips / pelvis
   ├─ spine 1 → spine 2 → chest
   │  ├─ neck → head     (jaw, eyes optional)
   │  ├─ clavicle L → upper arm → forearm → hand → fingers
   │  └─ clavicle R → …
   ├─ thigh L → calf → foot → toes
   └─ thigh R → …
```

Keep the **root separate from the hips**. The root carries gameplay movement; the hips carry the body's bob and sway.

## How many bones

| Budget | Bones | Contents [H] |
|---|---|---|
| Crowd, mobile | 20 to 25 | 2 spine, no fingers |
| Standard | 45 to 65 | 3 spine, full fingers, toes, forearm twist |
| Hero | 80 to 150+ | Twist on all limbs, helpers, facial joints |

## Unity

- The humanoid Avatar maps your skeleton to Unity's own simplified human. The minimum set is 15 bones: hips, spine, head, and on each side upper arm, lower arm, hand, upper leg, lower leg, foot [T].
- Chest, upper chest, neck, shoulders, toes, fingers, eyes and jaw are optional [T].
- Do not rely on that list from memory. Ask the engine: `HumanTrait.RequiredBone(i)` tells you if a bone is required, using the same order as `HumanTrait.BoneName` [S14].

```csharp
for (int i = 0; i < HumanTrait.BoneCount; i++)
    if (HumanTrait.RequiredBone(i))
        Debug.Log(HumanTrait.BoneName[i]);
```

- Joint limits live in the Avatar's **Muscles & Settings** tab. Head nod and tilt default to -40 to 40 degrees [S13].
- **Translate DoF** allows bones to move as well as rotate, for the chest, upper chest, neck, upper legs and shoulders only. It can cost performance, so enable it only if the clips need it [S13].
- Use a **Generic** rig if the character is not humanoid or never shares animation.

## Unreal

- The UE5 mannequins use two twist bones per limb segment. Both are **direct children of the limb bone**, not a chain [S25]. Exporters often get this wrong, so compare against the mannequin.
- Usual names [T]: `pelvis`, `spine_01` to `spine_05`, `neck_01`, `neck_02`, `head`, `clavicle_l`, `upperarm_l`, `lowerarm_l`, `hand_l`, `thigh_l`, `calf_l`, `foot_l`, `ball_l`.
- Your skeleton does not have to match exactly, because animation can be retargeted between skeletons [T].
- Unreal normalises the skin weights at each vertex so they add up to 1 [S26].

## Twist bones

The hand rolls roughly 160 to 175 degrees in total from palm up to palm down [S1]. On one bone, that pinches the wrist.

| Position along the forearm | Share of the hand's twist [H] |
|---|---|
| Elbow | 0% |
| One third | 33% |
| Two thirds | 67% |
| Wrist | 100% |

The upper arm and thigh work the **other way round**: the shoulder end must stay still while the elbow end follows the limb. Counter-rotate the twist near the shoulder or hip.

Extract twist with a swing-twist split about the bone's long axis. Reading one Euler angle breaks near 90 degrees.

## Skinning methods

| Method | Strength | Weakness |
|---|---|---|
| Linear blend (LBS) | Fast, universal | Elbows collapse and twisted joints pinch [S19] |
| Dual quaternion (DQS) | Removes the collapse; uses the same model files [S6] | Bulges at bent joints [S19] |
| LBS plus twist and helper bones | Works everywhere, predictable | More setup |
| Corrective shapes | Exact control of the final form | Memory and authoring time |

DQS cost was reported by its authors as seven extra vertex shader instructions in their implementation [S6]. **Default for games:** LBS with twist bones, helpers at elbow, knee, shoulder and hip, and correctives only on hero characters [H].

## Weighting

- Limit to 4 influences per vertex for most characters [H]. Check the engine's quality setting: it may silently use fewer.
- Block in at 100% per segment, then smooth only the joint rings.
- Skull 100% head. Ribcage nearly rigid. Pelvis nearly rigid.
- Kneecap mostly follows the thigh in light bends; a helper rotated by half the knee angle holds its shape well.
- Mirror weights, then test both sides anyway.

## Helper bones worth adding first

1. Forearm twist
2. Clavicle driven by arm elevation
3. Knee and elbow half-angle
4. Upper arm and thigh twist
5. Buttock and hip crease
