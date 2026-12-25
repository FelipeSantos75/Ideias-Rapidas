# 2D characters

Anatomy matters as much in 2D. You choose fewer facts and state them more strongly. Advice here is production practice [H] unless tagged.

## Frame-by-frame or cutout

| | Frame-by-frame | Cutout with bones |
|---|---|---|
| Strength | Snappy, full control of silhouette | Smooth, cheap to add clips, easy costume swaps |
| Weakness | Every clip costs drawing time | Can look like paper joints |
| Suits | Pixel art, tight platformers | High-resolution art, many enemies |

A mix is common: bones for idle and run, drawn frames for attacks and turns.

## Pixel art by sprite height

| Height | What survives |
|---|---|
| 16 px | Head, body, two legs. 2 to 3 heads tall. Pose is everything |
| 24 to 32 px | Separate arms, hands as blocks, a clear hip line. 3 to 4 heads |
| 48 to 64 px | Elbows, knees, chest and pelvis as two masses. 4 to 6 heads |
| 96 px and up | Muscle groups, calf offset, fingers |

- Keep one consistent bone length, in pixels, across all frames. Limbs that grow and shrink are the most frequent error.
- Foreshortening is the exception. Shorten on purpose and overlap clearly.
- Darken the far arm and leg by one step so the legs do not merge in a run.
- Move the torso by whole pixels, and let head and hair follow one frame later.

## Side-view rules

- Draw a slight three-quarter turn. A pure profile hides one arm and flattens the chest.
- The spine is an S. The neck leans forward from the shoulders.
- Knees point where the toes point.
- Flipping the sprite swaps handedness. Decide if a gun arm or a scar may switch sides.

## Run cycles for platformers

| Frames | Use |
|---|---|
| 4 | Tiny sprites |
| 6 | Snappy, retro |
| 8 | Standard |
| 10 to 12 | Smooth |

An 8-frame run is two mirrored sets of four: **contact, down, passing, up**. In a run the body is lowest at "down" and highest in the air [S3].

Jump poses to draw: launch, rise, peak, fall, land. Choose the pose from vertical speed, not from a timer, so it fits any jump height.

If the character shoots while running, split at the waist: legs keep the run cycle and the torso holds the aim. Keep both halves' pivots at the same waist pixel, and copy the run's vertical bob to the torso.

## Cutout rigs

**Parts:** head, torso, pelvis, two each of upper arm, forearm, hand, thigh, shin, foot. That is 15.

1. Draw limb ends as **full circles** centred on the pivot. When the joint bends, the circles overlap and no gap opens.
2. Place pivots at joint centres (`02-skeleton-and-joints.md`), not at the edge of the art.
3. Paint hidden areas: the thigh under the pelvis, the arm under the shoulder.
4. Order from back to front: far arm, far leg, pelvis, near leg, torso, head, near arm.
5. Mesh deformation helps on the torso, cape and hair. Rigid pieces are fine for shins and forearms.

### Unity

- The **2D Animation** package adds a Skinning Editor to the Sprite Editor. There you create bones, generate meshes and edit weights [S34].
- 2D IK is part of the same package [S35].
- Automatic weights are a starting point. Remove influences that cross from one leg to the other.
- **Sprite Swap** handles hands, mouths and equipment on one skeleton.

## Colliders

- Use one simple shape for movement. Its size must not change with the animation, or the character catches on edges.
- Make the player's hurtbox smaller than the sprite: about the torso and head, 60 to 80% of the width.
- Attack hitboxes may exceed the drawn weapon slightly, for the active frames only.
- Give crouch and slide their own hurtbox, and check there is space before standing.
