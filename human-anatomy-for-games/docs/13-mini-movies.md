# Mini movies

Short scenes with the same characters: openings, cutscenes, trailers, small stories.

## From idea to film

1. **One sentence.** Who wants what, and what is in the way.
2. **Beats.** Three to six for 30 seconds [H].
3. **Shot list.** One job per shot: where, who, what, or how it feels.
4. **Animatic.** Still drawings at their real duration, with rough sound. Fix the timing here, where it is cheap.
5. **Key poses**, then movement, then face, then effects.
6. **Final sound**, then small timing corrections.

## Shots and how much body to draw

| Shot | Shows | Anatomy that matters |
|---|---|---|
| Wide | The place, whole body | Silhouette and line of action. No fingers, no face |
| Medium | Waist up [S37] | Shoulders, hands, head tilt |
| Medium close-up | Chest up [S38] | Neck, shoulders, eyebrows |
| Close-up | Mostly the face [S37] | Lids, brows, mouth, small head moves |

- Get a wide, a medium and a close view of each scene [S39].
- **A game sprite does not survive a close-up.** Draw a separate, larger head with eyes, lids, brows and mouth as parts.
- Stay on one side of the line between two characters. Crossing it swaps left and right and disorients viewers [S40]. Side-view art makes this easy: do not flip a character between shots.
- Change the shot size clearly at a cut. A tiny change looks like an error [T].

## Time

| Rate | Drawings per second at 24 fps | Use |
|---|---|---|
| On ones | 24 | Fast action, camera moves |
| On twos | 12 | Ordinary acting |
| On threes | 8 | Calm, limited style |

[S41]

- Computer interpolation gives a new position on every frame, which can look weightless. For a drawn feel, hold the body on twos and keep effects and camera on ones.
- Hold a key pose for at least a third of a second so it can be read. Hold an emotional reaction for about a second [H].
- A held character still needs life: a blink, a breath, hair settling.

## Acting with the body

The body tells the emotion before the face does. All values are directions, not measurements [H].

| Emotion | Spine and chest | Head | Arms | Timing |
|---|---|---|---|---|
| Joy | Lifted, open | Up | Away from the body | Quick, bouncing |
| Sadness | Collapsed forward | Down | Hanging, inward | Slow, long stops |
| Fear | Pulled back, shoulders up | Back, eyes on the threat | Close, protecting | Freeze, then very fast |
| Anger | Forward, wide | Low, thrust forward | Tense, fists | Held, then sudden |
| Pride | Chest forward | Chin up | On hips or behind | Slow, few moves |
| Tiredness | Weight on one hip | Heavy, late | Loose | Slow to start, heavy to stop |

**Weight shift comes before a step.** To lift one foot, the hips first move over the other. Skipping this is why cutout characters look like puppets.

**Order of a reaction:** eyes, blink, head, chest, then the step or gesture.

## Speech

Rhubarb Lip Sync is a free command-line tool that turns a voice recording into timed mouth shapes. It uses nine positions and needs at least the first six [S42]. The similar set below is the one Toon Boom documents for English sounds [S43]. The letters are names, not sounds.

| Shape | Sounds | Drawing |
|---|---|---|
| X | silence | Relaxed, closed |
| A | m, b, p | Lips pressed together |
| B | s, d, t, k, i | Slightly open, teeth close |
| C | e, a | Open |
| D | A, E | Wide open |
| E | o | Rounded, medium |
| F | u, oo | Small, pushed forward |
| G | f | Lower lip under the upper teeth |

The drawing column is standard practice [T]. **Rhubarb's own letters differ in places**, so follow the chart of the tool that makes the timing.

For Portuguese [T]:

- The closed shape on M, B and P matters most. If it is missing, the sync looks wrong whatever else is right.
- **ão** goes from open to rounded. **V** uses the same shape as F.
- Final nasal vowels, as in *bem* or *sim*, do **not** close the lips, though they are written with M.
- Do not animate every letter. Follow the stressed syllables and hold shapes for at least two frames.

In a cutout rig, draw each mouth shape as its own image and swap it in time with the sound.

## If a video model makes the shot

- One action per clip, two to four seconds [H].
- Start from an approved drawing of the character.
- Say that the camera is locked if it should be.
- Check the first and last frames against the original for size, colours and which hand holds the weapon.
- Check knees, elbows and contact with the floor frame by frame. Those are where generated movement breaks first [H].
