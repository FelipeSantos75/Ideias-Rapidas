# Human anatomy for games

An independent reference on the human body for 2D animation, sprite sheets, mini movies and game characters. It is the source material for a skill, and the aim is to give the right knowledge for each task. Start from the table and open only what it names.

**Knowledge flows one way: from this study to the projects.** Nothing here is taken from an existing project's poses, settings or habits. A project is measured against the study, not the other way round.

## Where to look

| Request | Read | Also useful |
|---|---|---|
| Construct any pose or figure | `docs/00-construction-mannequin.md` | 01, 11 |
| Design a character, choose proportions or ages | `docs/01-proportions.md` | 03 |
| Assemble a cutout, place joints, draw bones | `docs/09-2d-characters.md`, `docs/02-skeleton-and-joints.md` | 11 |
| Set turn limits on joints | `docs/02-skeleton-and-joints.md` | 11 |
| Idle, walk, run, jump | `docs/07-motion.md`, `docs/11-pose-standard.md` | `tools/pose_check.py` |
| Attack, hurt, death | `docs/12-spritesheets.md`, `docs/11-pose-standard.md` | 08 |
| Movement described in words, turned into poses | `docs/11-pose-standard.md` | 07, `tools/pose_check.py` |
| Sprite sheet, or a prompt for one | `docs/12-spritesheets.md` | 11 |
| Mini movie, cutscene, dialogue | `docs/13-mini-movies.md` | 06, 07 |
| Face or hands | `docs/06-face-and-hands.md` | 13 |
| Muscles and surface form | `docs/03-muscles-and-surface-form.md` | 01 |
| Collision boxes | `docs/08-hitboxes-and-ragdolls.md` | 09 |
| Review finished work | `docs/10-checklists.md` | |

`sprites/` holds finished sheets with their data files.

`later-3d/` holds topology and 3D skinning. The focus is 2D, so these are kept out of the way.

## How far to trust each claim

- **[S1], [S2]…** came from a source. `docs/sources.md` lists them and says whether the page was read or only an extract.
- **[T]** is textbook or common practice, written without looking up a source here.
- **[H]** is a starting value to tune. It is not a measurement.

**Nothing is delivered before it passes the first list in `docs/10-checklists.md`.**

## Two rules above the rest

1. **Correct first, then exaggerate.** Know which rule is being broken, and why.
2. **If the correct pose reads worse, choose the readable one.** Side view hides depth, so a clear cheat often beats a hidden truth.

## Known limits

- Joint ranges are averages for healthy adults.
- Only the walk and the run have measured reference poses so far. They were checked on the construction mannequin, not on finished characters.
- This is for making characters. It is not medical guidance.
