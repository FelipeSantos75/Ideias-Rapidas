# Sprite sheets

What the anatomy demands of a sheet, whatever tool makes it.

## How many frames

Start from the real duration, then decide how many drawings describe it.

```
fps = drawings ÷ duration in seconds
```

| Movement | Natural duration | Drawings | Resulting fps |
|---|---|---|---|
| Walk cycle | about 1.1 s | 8 | 7 |
| Run cycle, easy | about 0.72 s | 8 | 11 |
| Breath at rest | 3 to 5 s [T] | 6 to 8 | 2, or hold drawings |

Games often play faster than life to feel responsive. Speed up on purpose, and correct the ground speed to match.

**Use a different duration for each drawing** where the format allows it. Real movement is uneven: slow at the ends, fast in the middle.

## Which drawings matter

| Movement | The drawings it cannot lose |
|---|---|
| Walk | Contact, loading, mid-stance, heel lift; then the same with the other leg |
| Run | Landing, support, push-off, **flight**; then the other leg |
| Jump | Dip, launch, rise, top, fall, landing |
| Attack | Wind-up, contact, follow-through |
| Hurt | The most extreme pose, first |

With only four drawings for a run, keep support and flight of each leg.

## Timing an attack

An attack has three parts: startup, active and recovery [S36]. Starting values at 60 fps [H]:

| | Startup | Active | Recovery |
|---|---|---|---|
| Light, player | 4 to 6 | 2 to 4 | 8 to 12 |
| Heavy, player | 12 to 18 | 3 to 6 | 20 to 30 |
| Enemy | 25 to 45 | 3 to 6 | 30 or more |

- Hold the wind-up and the finish. Cross the middle in one or two drawings.
- Freeze both characters for 3 to 8 frames on a hit [H].

## Consistency between cells

Check in this order, because each hides the next:

1. **Anchor.** One ground line for ground cycles. One fixed crop for jumps, so the height survives.
2. **Scale.** Compare **head size**, not total height. Total height changes with the pose.
3. **Limb length.** A shorter limb is right only when it points at the viewer.
4. **Near and far.** Follow one leg through the whole cycle. The second half must swap the legs.
5. **Count.** Arms, legs, fingers.
6. **Identity.** Belt, scar, weapon hand.

## Describing a pose in words

For an artist or an image model. Say what touches the ground, then legs, trunk, arms, head. One pose per cell. Use near and far.

Run, support:

> the near foot flat on the ground under the hips, the near knee bent about 40 degrees, the far knee beside it with the heel lifted behind, the trunk leaning slightly forward, both elbows bent, the near arm back and the far arm forward

Run, flight:

> both feet off the ground, the near leg trailing behind with the knee slightly bent, the far leg reaching forward, the trunk leaning slightly forward

| Weak | Better |
|---|---|
| "dynamic running pose" | Which foot is down, where the other knee is |
| "left leg forward" | "near leg forward" |
| "attack" | "arm straight ahead at shoulder height, weight on the bent near leg" |

## Hands and feet

They cover few pixels and move the fastest, so they break first.

- Draw larger than the final size and reduce afterward.
- Prefer a clear closed shape to separate fingers at small sizes.
- Keep a small set of hand drawings: relaxed, fist, open, grip.

## Smears

For one frame, stretch the moving part along its arc or draw a trail. Use one when a limb turns more than about 100 degrees between drawings [H]. Keep the tip at its true position so the hit still lines up.

## Worked example: the mannequin running

![Eight drawings of the run](../images/run_sheet_preview.png)

![The same run in motion](../images/run_animation.gif)

Files in `sprites/`: 8 and 16 drawings, side and three-quarter view, plus a side view with muscles. Transparent PNG, 512 px cells, 4 columns. Each has a `.json` with cells, durations, anchor and matching ground speed.

| Rule | What was done | Result |
|---|---|---|
| Stride, contact time and speed (07) | 3.2 m/s, foot down 39% of the cycle | 21 to 22% of the cycle in the air |
| Angles in the air (11) | The reference angles, with a little more knee and a lifted foot as it passes forward | Knee reaches about 92; swinging foot clears by 2% of height |
| Angles on the ground (07) | Foot fixed to the floor, leg solved from it | Knee 49 in support and 17 at push-off. The source gives about 45 and 25 |
| No sliding (07) | Same | 0.01% of height |
| Lowest in support, highest in flight (07) | Two bounces per cycle | Yes |
| Joint ranges (02) | Every phase tested | None exceeded |
| Side view turned slightly (09) | Camera at 74 degrees, not 90 | Both arms readable |
| Far limbs one step darker (09) | Two tones | Legs stay separate |
| One drawing in each flight (11) | Frames start 6% into the cycle | Drawings 4 and 8 |
| One anchor (this chapter) | Ground at row 494 of every cell | Contact drawings all end on the same row |

The cycle lasts 0.68 s here, against about 0.72 in chapter 11. Both are textbook-level values [T]; the shorter one lets this leg length cover the stride without over-stretching. Arm swing, trunk lean and the turn of hips and chest are drawing choices [H].

`tools/run_cycle.py` makes the movement, `tools/check_run.py` tests it, `tools/draw_run.py` draws it.
