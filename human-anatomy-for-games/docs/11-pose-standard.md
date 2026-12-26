# The pose standard

One neutral way to describe a pose, with reference cycles built from human measurements. Projects adapt to this. It does not adapt to them.

## The figure

A side-view body facing right. Lengths are fractions of standing height, from joint centre to joint centre.

| Segment | Length | Basis |
|---|---|---|
| Upper arm | 0.160 | [S2], female and male averaged |
| Forearm | 0.153 | [S2] |
| Thigh | 0.227 | [S2] |
| Shank | 0.249 | [S2] |
| Trunk, hip to top of the sternum | 0.305 | [S2] |
| Ankle above the sole | 0.039 | [T] |
| Head height | 0.130, about 7.7 heads | [T] |

To stylise, change the lengths and keep the angles. Then check the feet again, because the stride changes with the leg.

## The angles

| Name | Zero | Positive |
|---|---|---|
| lean | Trunk vertical | Forward |
| thigh | Hanging straight down | Forward |
| knee | Straight | Bends |
| ankle | Foot at a right angle to the shin | Toes up |
| shoulder | Arm hanging along the trunk | Forward |
| elbow | Straight | Bends |
| head | In line with the trunk | Looking down |

- **Near and far**, never left and right.
- **Hip angle = thigh + lean.** Compare that sum with the hip's range, not the thigh alone.
- **The ankle is not optional.** Without it a foot cannot lie flat, push off or clear the ground.

## Reference walk

![Reference walk](../images/mannequin_walk.png)

The near leg over one full cycle. The far leg does the same half a cycle later.

| Frame | % of cycle | Pose | Thigh | Knee | Ankle |
|---|---|---|---|---|---|
| 1 | 0 | Contact | 22 | 5 | 1 |
| 2 | 12.5 | Loading | 19 | 19 | -3 |
| 3 | 25 | Mid-stance | 2 | 8 | 3 |
| 4 | 37.5 | Heel about to lift | -11 | 5 | 9 |
| 5 | 50 | Other foot lands | -18 | 12 | 5 |
| 6 | 62.5 | Just lifted | -8 | 48 | -15 |
| 7 | 75 | Swinging through | 12 | 58 | -3 |
| 8 | 87.5 | Reaching | 23 | 24 | 1 |

Trunk lean 2. The cycle lasts about 1.1 s, so 8 drawings play at about 7 fps.

## Reference run

![Reference run](../images/mannequin_run.png)

An easy run of about 3.2 m/s, the speed studied in [S3].

| Frame | % of cycle | Pose | Thigh | Knee | Ankle |
|---|---|---|---|---|---|
| 1 | 6 | Just landed | 25 | 26 | 4 |
| 2 | 19 | Support, body lowest | 11 | 39 | 28 |
| 3 | 31 | Push-off | -11 | 25 | -9 |
| 4 | 44 | Flight, body highest | -18 | 32 | -18 |
| 5 | 56 | Heel rising | -2 | 75 | -10 |
| 6 | 69 | Knee most bent | 25 | 90 | 0 |
| 7 | 81 | Knee driving forward | 40 | 62 | 2 |
| 8 | 94 | Reaching | 36 | 24 | 2 |

Trunk lean 6. The cycle lasts about 0.72 s, so 8 drawings play at about 11 fps.

**Choose the frames with care.** In this run each flight lasts only about a tenth of the cycle. Eight frames that begin exactly at landing miss it completely, and the run looks like a fast walk. These are shifted by 6% so one drawing lands in each flight.

## How they were made, and how far to trust them

1. Joint curves came from published gait data where a figure was available [S3] [S5] [S30]. The points in between are textbook curve shapes [T].
2. The angles were adjusted so a planted foot moves back evenly at the studied speed, the swinging foot clears the ground, and the body rises and falls at the right moments.
3. How much they moved: the walk by at most 2 degrees. The run by 3 on average and 11 at most.

- **The walk is well supported.** Independent data on angles, lengths and speed agree with one another.
- **The run is plausible, less certain.** Its supporting ankle bends a little past the range measured at rest. Body weight does push it further [T], but the exact value is not confirmed here.
- **Arm swing** is a simple opposite swing, chosen by eye [H]. The side angles do not show it, but in a run the forearm must also fold in toward the chest: see "Arms" in chapter 07.
- These are natural movements, not game movements. Exaggerate from here.

## From natural to game

| To make it | Change | Keep |
|---|---|---|
| Faster | Longer stride first, then a shorter cycle | Even foot travel |
| Heavier | More knee bend in loading, longer support | Head and trunk calm |
| Lighter | Less time on the ground, higher flight | Lowest point at support |
| More heroic | Stronger lean, higher front knee, bigger arms | Foot under the body at support |
| Cartoon | Stretch in flight, squash at support | Limb volume |
| Tired | Smaller stride, low feet, trunk forward | Weight shift |

## Other movements

No reference poses with measurements exist here yet for these. The order of events is sound [T]; the angles are yours to design.

| Movement | Order | What usually goes wrong |
|---|---|---|
| Idle | Breath in: ribs, shoulders. Breath out | Moving arms instead of the chest |
| Jump | Dip, hips, knees, ankles, toes, tuck, reach, absorb | No dip; landing with straight knees |
| Punch | Rear foot, hips, chest, shoulder, elbow, fist | Arm moving alone |
| Overhead strike | Weight back, arm up, hips forward, arm down, follow through | Even spacing, so no force |
| Being hit | Struck part, trunk, head last | Whole body moving at once |
| Falling | Balance lost, knees, hips, trunk, arms, head | Falling like a board |

## How a project uses this

1. Write a small **adapter** in the project that converts these angles to its own units, signs and rest pose.
2. If the project cannot express something, such as the ankle, that is a gap in the project. Record it there. Do not bend the standard to fit.
3. Compare the project's movements with the references, never the reverse.
4. Bring back only new evidence: a measurement, a source, or a tested result on a real character.

## Checking

```
python tools/pose_check.py data/reference_cycles.json --height 128
```

It reports joint ranges, hip height, which foot carries the body, foot sliding and the matching ground speed. At 128 px tall the reference walk matches about 91 px/s, and the run about 236 px/s.
