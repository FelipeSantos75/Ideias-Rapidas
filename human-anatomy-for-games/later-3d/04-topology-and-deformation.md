# Topology and deformation

Good topology puts edges where the surface folds and stretches. It serves the animation, not the wireframe render.

## Principles

- **Loops follow deformation.** Rings around limbs at the joints; loops around the eyes and mouth [S22].
- **Keep poles out of folds.** A pole is a vertex where the number of edges is not four. Put them in flat, quiet areas, away from elbows, lips and eyelids [S22] [S23].
- **Quads while modelling, triangles where they help.** Every engine renders triangles. In low-poly work, deliberate triangles are normal and useful [S24].
- **Fix the diagonal yourself** on quads near joints before export, so the engine does not choose the wrong one [T].
- **Spend density by movement and screen size.** Face, hands and shoulders first; shins, skull and forearms last.

## Joint recipes

Ring counts are starting points [H].

| Joint | Low-poly | Standard | Notes |
|---|---|---|---|
| Elbow, knee | 3 rings | 5 to 7 | One ring on the pivot, others each side. Spread rings on the outside of the bend, pack them on the inside |
| Shoulder | 3 | 6 to 8 | Loop around the deltoid; let edges flow into chest and back |
| Hip | 3 | 5 to 7 | Loops run diagonally, following the groin crease and under the buttock |
| Wrist, ankle | 2 | 3 to 4 | Add rings along the forearm if it twists |
| Finger joint | 2 | 3 | Extra edge on the knuckle side |
| Neck | 2 | 4 to 5 | Slopes down at the front; not a horizontal cylinder |
| Waist | 2 | 4 to 6 | Even spacing, because the bend is spread out |

One published guide gives similar advice: two or three tight rings on the crease side of elbows and knees, and circular loops around the deltoid [S21].

## Rest pose

| Pose | Good for | Cost |
|---|---|---|
| T-pose, arms level | Easy symmetry and retargeting; Unity's humanoid setup expects it as reference [S15] | Shoulder starts far from its usual position |
| A-pose, arms about 45 degrees down | Better shoulders in ordinary poses | Must be corrected when mapping to a T-pose reference |

For characters whose arms spend most of the time low, model in an A-pose with slightly bent elbows, knees and fingers.

## Diagnosing bad deformation

| Symptom | Usual cause | Fix, in this order |
|---|---|---|
| Elbow or knee flattens like a hose | Linear skinning volume loss, too few rings | Check pivot, add a ring, then helper bone or corrective |
| Wrist pinches like a sweet wrapper | All twist on one bone | Twist bones along the forearm |
| Shoulder caves in overhead | Clavicle not moving, pivot too far out | Drive the clavicle, move the pivot, then corrective |
| Armpit web stretches | Arm weights too far into the torso | Tighten weights, add a loop at the armpit |
| Buttock collapses when sitting | Weights split evenly between pelvis and thigh | Bias to pelvis, add helper or corrective |
| Joint bulges outward | Dual quaternion skinning | Blend with linear, or corrective |
| Belly folds sharply | Too few spine bones carrying weight | Spread the bend over 2 or 3 bones |

**Order matters.** Pivot, then topology, then weights, then helper bones, then corrective shapes. A corrective built on a wrong pivot has to be redone.

## Test poses

Build one clip with these and scrub it after every change:

1. Arm overhead, forward, across the chest, behind the back
2. Elbow and knee at 90 degrees and at maximum
3. Forearm palm up to palm down
4. Deep squat, seated, high kick, lunge
5. Spine forward, back, side, twist
6. Fist, spread hand, thumb across palm
7. Head at each extreme
