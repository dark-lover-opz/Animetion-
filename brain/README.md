# The project brain

Everything needed to make the next part of the film with the same characters and the same world. Start here.

**The most important rule (owner, 31 December 2026): use the exact characters of the brother's film, the light blue fighter and the dark blue one. Do not remake them, do not redraw them, do not turn them into 3D.** Cut his own drawings out and tell a new story with them. The picture has to look and move like his film.

![Gold fighter, D21 and the red world](overview.webp)

## What is where

| File | What it tells you |
| --- | --- |
| [style/README.md](style/README.md) | **How his film looks and moves**: colours, lines, places, movement, faces, hits, smoke, camera, sound, and in which frames to find every movement |
| [story.md](story.md) | What happens in the film, every shot with its frames, who says what, and which shots are done |
| [characters/README.md](characters/README.md) | How the gold fighter and D21 look, move and talk, with colours, poses and mouths |
| [world/README.md](world/README.md) | The places, the light, the colours and the power effects |
| [tools/README.md](tools/README.md) | The programs that put it all together, in the order they are used |
| [part-1/README.md](part-1/README.md) | **The Promise, Part 1**, the new beginning of the movie, made with his own characters: story, 41 shots, lines, music, and all programs to make it again or to go on |
| `scenes/talking/` | The saved data of the finished talking scene: clean backgrounds, camera moves, head positions |

## The film in one minute

The film is a 91 second fight between two friends, one of them taken over by a dark power. It was drawn by the owner's brother and is used with his permission. Earlier the owner designed two new characters to take the places of the blue ones. They are used in the finished talking scene. **For new videos use the blue ones**, unless the owner asks for gold and D21:

| Character of the film | Gold version | Voice |
| --- | --- | --- |
| Light blue fighter | **Gold fighter** | "Blue fighter" |
| Dark blue one, called Finneous in the film | **D21, dark form** | "Dark Phineas" |

## Rules for the gold version

1. The mouth, lips and teeth always come from the original film, never from the new model sheets. The owner asked for this.
2. Everything else follows the new sheets: `characters/gold-fighter/sheet.webp` and `characters/d21/sheet.webp`.
3. Shadows, light edges and lines must look as clean as in the original film. Work from the original frames, never from a repainted copy: that gave blotchy shadows and rough edges once already.
4. Check every shot beside the original before showing it.

## How to make a next part

**A. The rest of the existing film (same drawings, new characters)**

1. Ask for the original video. It is not in this repository.
2. Pick the shots in `story.md` and write them into `tools/shots.py`.
3. Follow `tools/README.md` from step 1 to step 7.
4. Mark the shots as done in `story.md`, and save new poses, mouths and backgrounds here.

**B. A new part, like The Promise, Part 1**

1. Read [style/README.md](style/README.md) and [part-1/README.md](part-1/README.md). Ask for the original video, the voices and the finished Part 1.
2. Write the story and the shot list first: place, drawing (frame numbers), movement, line, length. Use movements and faces that were not used in Part 1.
3. Set up the programs with `part-1/tools/setup.py`. Write the new shots like the ones in `story.py`.
4. Make the voices with `tools/voice.mjs`. Real music, recorded sounds, every hit on its picture.
5. Look at every shot, then beside his film, then render, then show it to the owner.

## What only the owner has

These are not here, because this repository is public. Ask for them at the start of a new chat:

- the finished films, `The Promise part 1.mp4` among them, and the spoken lines
- the original film (91 seconds, 1920 x 860, 30 pictures a second, 2745 frames)
- `Family voices.voice`, the two cloned voices. Both people agreed to the use in this animation only.

## Where the work stands

- **Done:** the talking scene, frames 1287 to 1947 (0:43 to 1:05).
- **Done:** The Promise, Part 1, 1:52, a new beginning that plays before the fight (31 December 2026), made again with the brother's own characters.
- **Not done:** the gold version of all other shots of the brother's film. The owner decided for the blue characters, so do this only when he asks.
- **Small differences from the new sheets** in the talking scene:
  - The gold fighter has one long tail with a leaf end on his sheet. In shot `a` two tails of the old character still show beside his right arm, and the tiny fighter in shot `c` has the old small tails.
  - His sheet also has marks on the lower arms and legs. Only the upper arm marks are drawn.
  - D21 has more branching lines on his sheet. The scene keeps the lines of the original film and adds the round stomach mark.
