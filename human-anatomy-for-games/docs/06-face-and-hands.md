# Face and hands

Players look at faces first and notice bad hands immediately. Both need more care than their size suggests.

## Face proportions

Front view, adult [T]:

- Eyes sit at the **vertical middle** of the head. Beginners place them too high.
- The face is about five eye-widths across, with one eye-width between the eyes.
- Hairline to brow, brow to nose base, and nose base to chin are roughly equal thirds.
- Ears run from brow to nose base.
- Mouth corners fall near the inner edge of the iris at rest.

In side view the ear sits behind the midpoint, and the skull is nearly as deep as it is tall. A flat back of the head is a common error.

**Younger:** larger eyes relative to the face, features lower on the head, smaller jaw and nose, rounder cheeks.
**Older:** longer ears and nose, thinner lips, deeper folds, less volume in temples and cheeks.

## How expression works

The Facial Action Coding System (FACS) describes expressions as numbered Action Units, each tied to a muscle action. Games often use the 52-shape set popularised by Apple's ARKit; one 2026 paper calls it a de facto standard for games [S28]. Epic's older sample documentation counts 51 [S27], so check the count your tools expect.

The two systems do not match one to one. For 2D, read the table as a list of drawings worth having. Mouth shapes for speech are in `13-mini-movies.md`.

| Muscle | Action Unit | ARKit shape | Reads as [T] |
|---|---|---|---|
| Frontalis, inner | 1 | `browInnerUp` | Worry, sadness |
| Frontalis, outer | 2 | `browOuterUp` | Surprise, doubt |
| Corrugator | 4 | `browDown` | Anger, focus |
| Upper lid lifter | 5 | `eyeWide` | Fear, alarm |
| Orbicularis oculi, outer | 6 | `cheekSquint` | Real smile |
| Orbicularis oculi, inner | 7 | `eyeSquint` | Tension, suspicion |
| Nose wrinkler | 9 | `noseSneer` | Disgust |
| Zygomaticus major | 12 | `mouthSmile` | Smile |
| Corner depressor | 15 | `mouthFrown` | Sadness |
| Chin raiser | 17 | `mouthShrugLower` | Doubt, holding back tears |
| Risorius | 20 | `mouthStretch` | Fear, strain |

### Combinations

| Expression | Action Units |
|---|---|
| Happy | 6 + 12 |
| Sad | 1 + 4 + 15 |
| Surprised | 1 + 2 + 5 + 26 |
| Afraid | 1 + 2 + 4 + 5 + 20 + 26 |
| Angry | 4 + 5 + 7 + 23 |
| Disgusted | 9 + 15 |

A mouth smile without the cheeks (12 without 6) looks polite or false. That is useful when it is intended.

### Making it feel alive

- Left and right should differ slightly in strength and timing.
- Eyes lead, then head, then body. A look that starts with the head seems robotic.
- Upper lids follow the eye up and down. Without this, characters stare.
- People blink roughly 15 to 20 times a minute at rest [T]. Tie blinks to head turns and changes of thought.

### Minimum shape sets

| Budget | Shapes [H] |
|---|---|
| Tiny on screen | Blink, jaw open, brow up, brow down |
| Dialogue | Add smile, frown, pucker, funnel, lips closed, eye wide, squint |
| Performance capture | Full 52 |

## Face topology

Loops around each eye and the mouth; a loop from the nose wing around the mouth to the chin for the smile fold; horizontal edges on the forehead. Model lids and lips with thickness, and rest the mouth closed but relaxed.

## Hands

**Structure [T]:** three bones per finger, two in the thumb, five in the palm.

- The middle finger is about as long as the palm is, seen from the back. From the palm side fingers look shorter, because the webbing starts higher.
- Knuckles lie on an **arc**, never a straight line. Fingertips form a second arc.
- The thumb sits at about a right angle to the fingers and flexes across the palm.
- Relaxed fingers curl more toward the little finger.
- Curling fingers converge toward the base of the thumb. Parallel curls look mechanical.
- The end joint rarely bends alone. Drive it at about two thirds of the middle joint [H].

### Poses to ship

Relaxed, fist, open spread, point, pinch, and one grip per weapon family. Blending between these covers most gameplay.

A grip works when the palm touches the handle, the thumb opposes the fingers, and the wrist is extended slightly backward. A bent-forward wrist reads as weak.

## Feet

- Three contact points: heel, ball below the big toe, ball below the little toe. The inner side arches; the outer side touches the ground.
- Toes spread and press when weight arrives.
- Shoes bend at the ball only. Give the sole a loop there.
