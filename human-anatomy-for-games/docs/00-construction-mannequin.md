# The construction mannequin

The base for every figure in this study. A pose is built from the inside out, and each step can be judged before the next one begins.

![Four steps](../images/mannequin_steps.png)

## The four steps

1. **Gesture and tilts.** Head with its centre and eye lines, the curve of the spine, then the shoulder, chest, waist and hip lines. If the pose does not read here, detail will not save it.
2. **Chest and pelvis.** Two separate masses joined by a flexible waist. Their difference in tilt and turn gives the pose its life.
3. **Joints and limbs.** Shoulders, elbows, wrists, hips, knees and ankles as circles, at the measured bone lengths. Hands and feet are blocks with a direction.
4. **Volumes.** Tapered forms around the bones, with cross-sections that show which way each one points.

## What each line controls

| Line | Decides |
|---|---|
| Spine curve | Energy and direction of the pose |
| Shoulder line against hip line | Weight. On one standing leg, the hip usually rises on that side and the shoulder drops |
| Centre line of chest and pelvis | How far each is turned; where the two disagree, the body twists |
| Cross-sections | Whether a limb comes toward the viewer or goes away |
| Sole of the foot | Contact with the ground |

## One body, any angle

![Three views of one pose](../images/mannequin_angles.png)

These are one 3D pose seen by three cameras, not three separate drawings. That keeps proportions identical between frames and views, which sprites need.

## With measured movement

![Run](../images/mannequin_run.png)

![Walk](../images/mannequin_walk.png)

Leg angles come from the reference cycles in chapter 11. In the run the forearms fold in toward the chest (07). How far the arms swing, and the opposite turn of hips and shoulders, are drawing choices for now [H].

## What each chapter puts on the figure

| Chapter | On the mannequin | Where to see it |
|---|---|---|
| 01 Proportions | Bone lengths, 7.5 heads, landmark heights | `plate_proportions.png` |
| 02 Joints | Limits, and a collarbone that rises once the arm passes 30 degrees | `plate_joints.png` |
| 03 Muscles | Surface muscles, kneecap, shin, elbow, ankle bones, collarbone | `plate_muscles.png` |
| 06 Face | Eyes at half the head; hairline, brow, nose and chin in thirds; ear from brow to nose | every plate |
| 07 Motion | Centre of mass over the feet; hips, then chest, then arm | `plate_punch.png` |
| 11 Pose standard | Leg and arm angles of walk and run | `mannequin_walk.png`, `mannequin_run.png` |
| 12 Sprite sheets | Anchor, timing, near and far tones | `run_sheet_preview.png`, `run_animation.gif`, `hero_run_side.gif` |

Fists and one expression, determination, are on the figure since the hero run (06, 12). Not yet: other expressions and hand poses, hitboxes (08) and shots (13).

## Limits today

- Biceps, hamstrings and calf thicken a little as they shorten. The other muscles do not react yet, and none stretch.
- Twist is shared along the trunk, little at the waist and most in the chest. Forward bend still happens at one place.
- Widths of the volumes and the shapes of the muscles are drawing choices [H]. Bone lengths are measured [S2].
- Hands are blocks unless a pose asks for fingers; only the fist has been checked. One adult body type.

## Drawing your own

`tools/poses.py` holds the poses, `tools/check3d.py` tests them, and `tools/draw_sheets.py` and `tools/draw_plates.py` draw everything. Needs `numpy`, `shapely` and `cairocffi`.
