# Skeleton and joints

An adult has about 206 bones [T]. A game body needs roughly 20 to 70. The work is deciding which real joints to merge, and placing the ones you keep correctly.

## Where the pivots are

Most bad deformation starts with a pivot placed at the skin's visual crease rather than at the real joint centre [T].

| Joint | Place the pivot here | Common mistake |
|---|---|---|
| Hip | Inside the pelvis, near the fold where the thigh meets the torso, well medial of the outer hip bump | On the outer bump (greater trochanter), or too low |
| Knee | Centre of the lower femur, slightly behind the middle of the leg, level with the middle of the kneecap | At the front, or below the kneecap |
| Ankle | Between the two ankle bones | At the heel or the sole |
| Ball of foot | At the toe knuckles | At the toe tips |
| Lumbar spine | Toward the back of the waist | In the centre of the torso volume |
| Neck base | Toward the back, above the shoulder line | Centre of the neck cylinder |
| Head | Just below and between the ears | At the chin line |
| Clavicle | Next to the notch at the base of the throat | At the middle of the shoulder |
| Shoulder | Centre of the ball of the humerus, below the bony tip of the shoulder | On the shoulder's outer surface |
| Elbow | Between the two bony bumps of the lower humerus | At the point of the elbow |
| Wrist | Between the two forearm bumps | In the palm |

## Joint types

| Type | Axes | Examples | In a rig |
|---|---|---|---|
| Ball and socket | 3 | Hip, shoulder | Swing cone plus twist limit |
| Hinge | 1 | Elbow, knee, finger mid and end joints | One rotation axis; lock the others |
| Pivot | 1 | Forearm roll, C1 to C2 in the neck | Twist only |
| Condyloid | 2 | Wrist, finger knuckles | Swing, no twist |
| Saddle | 2 | Thumb base | Swing on a rotated frame |

## Range of motion

![Joint ranges on the mannequin](../images/plate_joints.png)

The ghost limbs mark the limits. The middle row shows the collarbone rising with the arm. In the bottom row the mannequin still turns and bends its trunk as one chest and one pelvis, so it does not yet show how the spine shares the movement.

### Measured limbs, ages 20 to 44

Degrees from neutral. These are **passive** ranges: a therapist moved the joint [S1]. A person moving unaided usually reaches a little less.

| Motion | Female | Male |
|---|---|---|
| Hip flexion | 133.8 | 130.4 |
| Hip extension | 18.1 | 17.4 |
| Knee flexion | 141.9 | 137.7 |
| Knee extension past straight | 1.6 | 1.0 |
| Ankle dorsiflexion (toes up) | 13.8 | 12.7 |
| Ankle plantar flexion (toes down) | 62.1 | 54.6 |
| Shoulder flexion (arm forward and up) | 172.0 | 168.8 |
| Elbow flexion | 150.0 | 144.6 |
| Elbow extension past straight | 4.7 | 0.8 |
| Forearm pronation (palm down) | 82.0 | 76.9 |
| Forearm supination (palm up) | 90.6 | 85.0 |

Children aged 2 to 8 move further: hip extension is about 26 to 28 degrees, and ankle dorsiflexion about 23 to 25 [S1].

### Other limb joints

Usual clinical reference values [T].

| Motion | Degrees |
|---|---|
| Shoulder abduction / extension | 180 / 60 |
| Shoulder internal / external rotation | 70 / 90 |
| Hip abduction / adduction | 45 / 30 |
| Hip internal / external rotation | 45 / 45 |
| Wrist flexion / extension | 80 / 70 |
| Wrist toward thumb / toward little finger | 20 / 30 |
| Finger knuckle / middle joint / end joint flexion | 90 / 100 / 80 |
| Foot inversion / eversion | 35 / 15 |
| Big toe extension | 70 |

### Spine

Each region's own range [S7]. Rotation and side bend are for one side.

| Region | Flexion | Extension | Side bend | Rotation |
|---|---|---|---|---|
| Neck | 64 | 63 | 49 | 85 |
| Thoracic | 26 | 22 | 30 | 47 |
| Lumbar | 65 | 31 | 30 | 15 |

**Bend at the waist, twist at the chest.** This is the most useful spine fact for animation. The lumbar region bends well but twists little. The thoracic region is the reverse: lowest in flexion and extension, highest in rotation [S8]. A separate study found about 24 degrees of total rotation, both sides together, from L2 to S1 [S9], which agrees with the small lumbar figure.

Do not add the regional maxima and expect a normal pose to reach the sum. These are limits, and measurement methods differ.

## Joints that move together

### Shoulder

Raising the arm is not one joint. The shoulder blade rotates too.

- The classic ratio is 2:1 [S12]: about 120 degrees at the ball joint and 60 from the shoulder blade over a full raise [T].
- Measured averages vary around that: 2.34:1 [S10] and 1.7:1 [S11].
- In about the first 30 degrees, the motion is mostly the ball joint [S12].

**In a rig:** drive the clavicle bone from arm elevation, starting at about 30 degrees. A first setting [H]: `clavicleRaise = max(0, elevation - 30) * 0.2`, giving 30 degrees at full raise. The value is lower than the anatomical shoulder-blade figure because one clavicle bone pivots at the throat and moves the whole shoulder.

### Forearm

Palm rotation happens along the forearm, where the radius crosses the ulna. The elbow does not twist. Spread the wrist's twist along the forearm (see `later-3d/05-rigging-and-skinning.md`).

### Hip and lower back

A high kick or deep bend borrows from the pelvis and lumbar spine. Real hip extension is under 20 degrees [S1], so a leg reaching far back needs the pelvis to tip forward.

### Two-joint muscles

- Hamstrings cross hip and knee: a straight-leg kick goes less high than a bent-knee raise.
- One calf muscle crosses knee and ankle: the ankle flexes further upward with a bent knee.
- Finger tendons cross the wrist: a fully flexed wrist weakens and opens a fist.

[T]

## Using limits in an engine

1. Start from the tables above.
2. Pull in the hard limit by 5 to 10% for normal animation and IK [H]. Joints held at their maximum look painful.
3. Let hand-keyed action poses exceed limits for a few frames. Smears and extremes often should.
4. **Never clamp Euler angles on ball joints.** Split the rotation into swing and twist, then limit each.
5. Give knees and elbows a small bend at rest, about 2 to 5 degrees [H], so IK knows which way to fold.
