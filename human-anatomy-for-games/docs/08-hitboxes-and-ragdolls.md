# Hitboxes and ragdolls

## Terms

- **Hitbox:** the volume that deals damage, such as a fist or blade.
- **Hurtbox:** the volume that receives it [S31]. Shooters often call both "hitboxes".
- **Movement collider:** the single capsule that walks around the level. Keep it separate from both.

## Choosing a layout

| Layout | Volumes | Suits |
|---|---|---|
| Single capsule | 1 | Swarms, simple platformers |
| Head and body | 2 | Arcade shooters |
| Six parts | 6 | Most action games |
| Per segment | 12 to 16 | Tactical shooters, dismemberment |

## Per-segment layout

Parent each volume to the bone named. Radii are fractions of standing height and are starting values [H]. Fit them to your mesh.

| Zone | Shape | Bone | Radius |
|---|---|---|---|
| Head | Sphere or short capsule | Head | 0.060 |
| Neck | Capsule | Neck | 0.035 |
| Chest | Capsule lying sideways, or box | Chest | 0.090 |
| Abdomen | Capsule lying sideways, or box | Spine | 0.080 |
| Pelvis | Capsule lying sideways | Hips | 0.085 |
| Upper arm | Capsule | Upper arm | 0.030 |
| Forearm and hand | Capsule | Forearm | 0.024 |
| Thigh | Capsule | Thigh | 0.048 |
| Shin | Capsule | Calf | 0.032 |
| Foot | Box | Foot | |

Capsule length is the bone length. For measured proportions see `01-proportions.md`.

## Design rules

- **Fairness beats accuracy.** A hitbox is a promise about what the player saw. Shrink hurtboxes on the player and enlarge them slightly on enemies [H].
- **Leave out** hair, capes, loose cloth and held weapons.
- **Different silhouettes change balance.** Respawn had to revise the robot Pathfinder's hitbox in Apex Legends, as it swung between very easy and very hard to hit [S32].
- **Overlap neighbours slightly** so shots do not pass through a bent joint. Resolve ties by a fixed priority such as head, chest, limbs.
- **Damage multipliers are game design**, not medicine. A common starting set [H]: head 2.0, chest 1.0, abdomen 1.0, arms 0.75, legs 0.75.
- Test on animated poses. Crouch, reload and roll are where volumes drift off the mesh.

## Ragdoll masses

Share of body mass by segment [S2] [S33]:

| Segment | Female % | Male % |
|---|---|---|
| Head | 6.68 | 6.94 |
| Upper trunk | 15.45 | 15.96 |
| Middle trunk | 14.65 | 16.33 |
| Lower trunk | 12.47 | 11.17 |
| Upper arm, each | 2.55 | 2.71 |
| Forearm, each | 1.38 | 1.62 |
| Hand, each | 0.56 | 0.61 |
| Thigh, each | 14.78 | 14.16 |
| Shank, each | 4.81 | 4.33 |
| Foot, each | 1.29 | 1.37 |

### From real masses to a stable simulation

Solvers dislike a heavy body hanging from a light one. The real chest-to-hand ratio is above 25 to 1.

1. Merge hand into forearm and foot into shin.
2. Keep connected bodies within about 10 to 1 [H]. Raise the light one if needed.
3. Check the total still equals body mass.

### Joint setup

| Joint | Constraint |
|---|---|
| Knee, elbow | Hinge, with a hard stop at straight |
| Hip, shoulder | Swing cone plus twist |
| Spine | Small limits on each of 2 or 3 joints |
| Neck | Moderate limits; damp it well |

- Set limits about 10% **tighter** than the anatomical range [H]. Bodies thrown by physics reach every limit, and extremes look broken.
- Disable collision between directly connected bodies.
- Add damping. Muscles and flesh absorb energy; an undamped ragdoll jitters.
- Copy bone velocities from the animation at the moment of switching. Starting at rest looks like a cut string.
- For better falls, keep driving joints toward a protective pose for about half a second before going fully limp [H].

### Limits of the data

Later research found individual errors of up to 30% or more in these predictions, and the source data does not cover older or heavier bodies [S20]. For a game this is acceptable. For unusual body types, adjust by eye.
