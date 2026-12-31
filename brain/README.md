# The project brain

Everything needed to make the next part of the film with the same characters and the same world. Start here.

![Gold fighter, D21 and the red world](overview.webp)

## What is where

| File | What it tells you |
| --- | --- |
| [story.md](story.md) | What happens in the film, every shot with its frames, who says what, and which shots are done |
| [characters/README.md](characters/README.md) | How the gold fighter and D21 look, move and talk, with colours, poses and mouths |
| [world/README.md](world/README.md) | The places, the light, the colours and the power effects |
| [tools/README.md](tools/README.md) | The programs that put it all together, in the order they are used |
| [part-1/README.md](part-1/README.md) | **The Promise, Part 1**, the new beginning of the movie: story, 41 shots, lines, music, and all programs and drawings to make it again or to go on |
| `scenes/talking/` | The saved data of the finished talking scene: clean backgrounds, camera moves, head positions |

## The film in one minute

The film is a 91 second fight between two friends, one of them taken over by a dark power. It was drawn by the owner's brother and is used with his permission. The owner then designed two new characters to take the places of the old blue ones:

| Old character | New character | Voice |
| --- | --- | --- |
| Light blue fighter | **Gold fighter** | "Blue fighter" |
| Dark blue one, called Finneous in the film | **D21, dark form** | "Dark Phineas" |

## Rules for these characters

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

**B. A new part with new drawings**

Part 1 was made this way and is finished. Start from its programs in `part-1/`, they already know how to move both characters, the world, the light and the sound. The older way with the studio follows here.

1. Write the shot list first: place, character, pose, line, length.
2. Take a place from `world/` and a pose from `characters/*/poses/`. For a pose that does not exist, draw the body in the studio and add the head parts with `characters/parts.js`. `characters/example.html` is a complete small example.
3. The film runs at 30 pictures a second. Moving drawings are held for 2 to 5 frames, calm ones much longer. Hair, ears, fins, lights and the mouth keep moving.
4. Make the voices with `tools/voice.mjs`. Ask for the private `Family voices.voice` file.
5. Put drawings, sound and voices on the timeline of the studio, so the owner can change them himself.

## What only the owner has

These are not here, because this repository is public. Ask for them at the start of a new chat:

- the finished films, `The Promise part 1.mp4` among them, and the spoken lines
- the original film (91 seconds, 1920 x 860, 30 pictures a second, 2745 frames)
- `Family voices.voice`, the two cloned voices. Both people agreed to the use in this animation only.

## Where the work stands

- **Done:** the talking scene, frames 1287 to 1947 (0:43 to 1:05).
- **Done:** The Promise, Part 1, 1:52, a new beginning that plays before the fight (31 December 2026).
- **Not done:** all other shots of the brother's film still show the old blue characters.
- **Open question for the owner:** the voice and the subtitles still say "Finneous". Should they say "D21"?
- **Small differences from the new sheets** in the talking scene:
  - The gold fighter has one long tail with a leaf end on his sheet. In shot `a` two tails of the old character still show beside his right arm, and the tiny fighter in shot `c` has the old small tails.
  - His sheet also has marks on the lower arms and legs. Only the upper arm marks are drawn.
  - D21 has more branching lines on his sheet. The scene keeps the lines of the original film and adds the round stomach mark.
