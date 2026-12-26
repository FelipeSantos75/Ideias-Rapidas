# Checklists

## Before anything is delivered

Applies to this study, to the skill, and to any figure, animation, sprite sheet or film made with it. If one line fails, it is not a first version. It is unfinished, and it is either fixed or shown as unfinished, with the gap named at the top.

- [ ] **The knowledge is visible in the result.** For each chapter that applies, point to where it shows. Text that changed nothing in the drawing does not count
- [ ] **Built on the construction mannequin**, never on stick figures
- [ ] **Drawn from the study**, not from an existing project's poses or habits
- [ ] **Looked at, not only measured.** Every image opened at full size, faults listed and fixed. Passing numbers with an ugly pose is a failure
- [ ] **Checked against real references:** at least one source read in full for the main claims
- [ ] **Every pose tested** with `tools/check3d.py`
- [ ] **Judged as the person asking would judge it:** is this what they pictured, or the quickest thing that fits the words?
- [ ] **Scope stated first** when the request can be read in very different ways: one question before the work, not three corrections after it

Use the one that matches the stage. Details are in the file named beside each heading.

## Blockout (01, 02)

- [ ] Head count chosen on purpose and written down
- [ ] Silhouette reads in solid black at in-game size
- [ ] Ribcage and pelvis are two masses, and can tilt against each other
- [ ] Elbow near navel height, wrist near crotch height
- [ ] Neck leans forward; head is as deep as it should be in side view
- [ ] Children built with child proportions, not scaled adults

## Sculpt or drawing (03)

- [ ] Volume mid-segment, narrow joints
- [ ] Inner calf lower than outer; outer ankle lower than inner
- [ ] Bony landmarks present and symmetrical
- [ ] Legs curve in side view
- [ ] Knuckles and fingertips lie on arcs

## Topology, 3D only (later-3d/04)

- [ ] Rings at every bending joint, one on the pivot
- [ ] No poles in creases, lips or eyelids
- [ ] Density follows movement and screen size
- [ ] Diagonals set near joints

## Rig (02, 11)

- [ ] Pivots at joint centres, checked from front and side
- [ ] Root on the ground and separate from hips
- [ ] Knees and elbows slightly bent at rest
- [ ] Forearm twist spread along the forearm
- [ ] Clavicle follows a raised arm
- [ ] Test-pose clip passes with no collapse
- [ ] Engine reports the skeleton as valid

## Animation (07)

- [ ] Walk highest at passing; run lowest at mid-stance
- [ ] No foot sliding at normal speed
- [ ] Hips lead, hands follow
- [ ] Chest and pelvis counter-rotate
- [ ] Bend comes from the waist, twist from the chest
- [ ] Input answered within a few frames
- [ ] Running arms fold in toward the breastbone and open out beside the hip. Checked from the front, not only from the side
- [ ] In an effort run, foot, weight and head fall on one line at push-off

## Face and hands (06)

- [ ] Eyes at half the head height
- [ ] Lids follow the eyes
- [ ] Smile moves the cheeks
- [ ] Fingers converge when curling; none are parallel
- [ ] Grip touches the palm, thumb opposes

## Physics and combat (08)

- [ ] Movement collider separate from hurtboxes
- [ ] Hurtboxes checked in crouch, roll and reload
- [ ] Ragdoll masses add up to body mass
- [ ] Connected mass ratios reasonable
- [ ] Ragdoll inherits velocity

## 2D (09)

- [ ] Limb lengths constant across frames
- [ ] Near and far limbs separable at a glance
- [ ] Cutout joints overlap with full circles
- [ ] Hurtbox smaller than the sprite

## Pose set or sprite sheet (11, 12)

- [ ] Every CHECK from `tools/pose_check.py` is intended
- [ ] Planted foot travels evenly
- [ ] Second half of a cycle swaps near and far
- [ ] Last frame flows into the first
- [ ] Same scale and same anchor in every cell
- [ ] Hands and feet still readable at the final size

## Mini movie (13)

- [ ] Each shot has one job
- [ ] Characters keep their side of the screen
- [ ] Every important pose is held long enough to read
- [ ] Mouth closes on M, B and P
