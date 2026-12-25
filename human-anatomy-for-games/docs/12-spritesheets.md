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
