# Motion

## Balance

- Standing still, the centre of mass sits inside the pelvis, a little above half the standing height [T].
- **Static balance:** its vertical line falls inside the area covered by the feet.
- **Locomotion is controlled falling.** The line leaves the feet and the next step catches it. A run with the body stacked over the feet looks like jogging on the spot.
- Lifting something moves the *combined* centre of mass, so the body leans away from the load.

## Walk

One cycle runs from one foot's contact to the same foot's next contact. Stance is about 60% and swing about 40% [S5] [S29].

| % of cycle | Event | Hip | Knee | Ankle |
|---|---|---|---|---|
| 0 | Heel contact | about 30 flexed | near straight | neutral |
| 0 to 10 | Weight accepted, both feet down | flexed | 20 flexed | 10 toes down |
| 10 to 30 | Passing, one foot down | moving through neutral | 0 | 10 toes up |
| 30 to 60 | Heel lifts, push-off | about 10 extended | up to 40 flexed | 20 toes down |
| 60 to 70 | Early swing | flexing | 60 flexed | 10 toes down |
| 70 to 100 | Reach for contact | about 30 flexed | 0 | 0 |

Knee and ankle values from [S5]; hip values and contact pose from [S29] [S30].

What sells the walk:

- The body is **highest when passing** and lowest just after contact, when both feet are down.
- Pelvis and shoulders rotate opposite ways. Each arm swings with the opposite leg.
- The pelvis drops slightly toward the lifted leg.
- Hips shift over the standing foot.

[T]

## Run and sprint

| | Walk | Run | Sprint | Elite sprint |
|---|---|---|---|---|
| Speed studied, m/s [S3] | 1.2 | 3.2 | 3.9 | 9.0 |
| Stance, % of cycle [S3] | 62 | 39 | 36 to 37 | 22 |
| Peak knee flexion in swing [S3] | 60 | 90 | 105 | up to 130 |
| Both feet in the air | never | twice per cycle | twice | twice |

An older study gives 62%, 31% and 22% for walk, run and sprint [S4]. The direction is the same; "run" and "sprint" were different speeds.

**Watch for this error:** some shoe-brand articles state that running has 60% stance. That is the walking figure. Below 50% stance is what makes flight possible.

- In a run the body is **lowest at mid-stance and highest in the air** [S3]. This is the reverse of a walk and the most common mistake in game cycles.
- The landing knee absorbs to about 45 degrees, then extends to about 25 at push-off [S3].
- About 80% of distance runners land on the heel; elite sprinters land on the forefoot [S3].

### Arms: a fold across the chest, not a pendulum

![How the arm travels, and the line of the body at push-off](../images/plate_hero_arms_and_lean.png)

An arm that only goes forward and back in one flat plane looks like a robot. Three things happen together:

1. **Coming forward, the upper arm also turns inward.** The forearm folds across and the fist arrives close to the breastbone, a little ahead of the chest. Running coaches agree the hand should not go far past the middle of the body; some want it to stay clear of the middle altogether [S51].
2. **Going back, it unrolls.** The elbow opens away from the ribs and the hand passes beside the hip.
3. **The forearm follows the upper arm slightly late** [H], so the fist draws a narrow loop. The shoulder goes along, forward and back.

The harder the effort, the larger the swing.

### Lean: the weight stays ahead of the pushing foot

- A runner who is speeding up tilts the trunk forward to aim the push along the ground, and comes upright at top speed [S50]. In students, more lean went with more forward push [S49]. In sprinters, a foot landing less far ahead of the body's weight went with a better-aimed push [S48].
- **For drawing:** at push-off, the foot, the centre of the body weight and the head fall close to one slanted line [H]. If the head stays behind that line, the legs seem to run away from the body.
- The head goes forward with the chest, while the eyes stay on the target.
- A long chase in life would be more upright than this. In a game or film, keep the lean: it is what shows urgency.

## Matching clips to movement speed

Feet slide when clip speed and capsule speed disagree.

```
distance per cycle = clip speed × cycle duration
playback rate      = actual speed ÷ clip speed
```

Example: 1.3 m/s with a 1.1 s cycle covers 1.43 m. Moving at 1.6 m/s needs a playback rate of 1.23.

Keep the rate between about 0.8 and 1.25 [H]. Beyond that, blend to another clip: people change speed by changing step length as well as step rate.

## Order of movement

Force travels from the ground up: feet, hips, torso, shoulder, elbow, wrist. Each part starts slightly after the one before.

| Action | Sequence |
|---|---|
| Punch | Rear foot pushes, hips turn, chest follows, shoulder, elbow, fist |
| Throw | As above, with the forearm lagging far behind the elbow |
| Jump | Dip, hips extend, knees, ankles, toes last |
| Landing | Toes, ankles, knees, hips; torso folds after the feet stop |
| Turning to look | Eyes, head, chest, hips, feet |

### The rule applied: a rear straight punch

![Punch in four drawings](../images/plate_punch.png)

| Drawing | Hips | Chest | Elbow | What it applies |
|---|---|---|---|---|
| 1. Load | -34 | -62 | 113 | Chest turned further than the hips; weight over the rear leg |
| 2. Hips turn | +12 | -30 | 125 | **Hips move first.** The arm has not started. This is the greatest twist, 42 degrees |
| 3. Contact | +32 | +52 | 5 | Chest passes the hips, then the arm extends; rear heel up |
| 4. Recover | -8 | -24 | 90 | Everything returns together; guard restored |

Degrees; plus means turned toward the target side. The red line drops from the centre of mass to the floor.

Every drawing passed `tools/check3d.py`: each joint it measures stays inside the ranges of chapter 02, and the centre of mass stays over the feet. **The angles were designed for this study within those limits [H].** They were not recorded from a boxer.

### Two weapons: a combo that is not arms going up and down

![Twelve key drawings of the two-weapon combo](../images/plate_dual_attack.png)

![The combo in motion](../images/dual_attack.gif)

Read from four fighting-game characters who attack with both arms [S52 to S55], then drawn as new poses. What the references share:

| Rule | Seen in | In the combo |
|---|---|---|
| The trunk swings the arm: chest to the viewer, then back to the viewer | S52, S55 | 120 to 152 degrees of chest turn in every cut |
| The hands stay near the chest and the wrists throw the blade | S54 | Hand path short, blade path long |
| The two weapons never share a phase | S52, S54 | One cuts, the other is already loaded behind |
| Small and held before big | S53 | Coil 140 ms before the rush, 150 ms before the spin |
| One drawing held while the body travels | S54 | Shoulder-first rush, two near-equal drawings |
| Height changes with each cut | S52 | Pelvis between .27 and .46 of body height on the ground |
| Both weapons together only at the end, at opposite ends of one line | S53, S55 | Rising spin, then a double chop with the whole weight |
| The mark of the blade outlives the movement | S52, S54 | Marks stay 60 to 90 ms after the blade has passed [H] |

Timing, 1.75 s in 22 drawings [H]: guard 200, coil 200, rush 170, four cuts of 100 to 120 each, deep coil 150, spin 120, hit held 180, fall 60, landing held 170, rise 80 (ms). Fast drawings last 40 ms and held ones about four times longer; without that contrast the combo turns even and soft.

Other weapons: short swords use the same drawings with a longer blade. Nunchaku do not: the free half swings on a chain and arrives after the hand, so it needs its own drawings.

`tools/dual_attack.py` holds the drawings, `tools/check_attack.py` tests them, `tools/draw_attack.py` draws them. Sheet and data: `sprites/dual_attack_side_22`; the character moves by `root_x_px`.

## Realism against response

Real anticipation takes longer than players accept. Common compromises [H]:

- React to input within 1 to 3 frames: move the character at once, then let the body catch up.
- Put the weight into **recovery**, where it can be cancelled, not into the wind-up.
- Give enemies the long anticipation. It becomes the player's warning.
- Overshoot limits for one or two frames at impact, then settle.

## Common faults

| Looks like | Cause |
|---|---|
| Floating | Body height curve flat or reversed, no knee absorption |
| Ice-skating | Clip and movement speeds differ |
| Robot | Every joint starts and stops on the same frame |
| Puppet | Motion starts at the hands instead of the hips |
| Knee pop | IK leg fully straight; keep a few degrees of bend |
| Stiff torso | Chest and pelvis turning together |
