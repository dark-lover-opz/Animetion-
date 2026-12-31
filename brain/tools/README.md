# The tools

They take a frame of the original film, cut the old character out, give him the new colours and draw the new parts on top. Because the original lines, shadows and lights are kept, the result looks as clean as the original.

Needs Python with `opencv-python` and `numpy`, `ffmpeg`, Node with Playwright, and Chrome. Making a new background also needs `torch` and the [LaMa model](https://github.com/enesmsahin/simple-lama-inpainting/releases/download/v0.1.0/big-lama.pt) (206 MB, on GitHub).

## Make the finished talking scene again

```sh
python3 brain/tools/start.py original.mp4 work && cd work
python3 ../brain/tools/prepare.py 0/2 & python3 ../brain/tools/prepare.py 1/2; wait     # about 13 minutes on two processor cores
node ../brain/tools/draw.mjs OUT all                                                    # about 6 minutes
python3 ../brain/tools/join.py original.mp4 OUT 1287 1947 "talking scene.mp4"
```

`work` can be deleted afterwards. Never add it to the repository: it holds frames of the original film.

## New shots, step by step

1. **`shots.py`** Give every shot a short name with its first and last frame. The first letter chooses the character: the code knows `a b e f` as gold and `d g h i j` as D21, and `c` as a shot with both. Look for `'abef'` in `prepare.py`, `cutout.py` and `colors.py` when you add letters. `check.py cuts original.mp4` lists where shots start; it misses cuts between two similar pictures.
2. **`background.py`** One clean, still background for every shot. Look at it. Left-over bits of a character go into `XB` or `XP`.
3. **`poses.py`** Pick the best frame of every different head drawing and find where that drawing sits in all other frames.
4. **`../characters/heads.js`** Add an entry for every head drawing. Measure with `check.py zoom`, which shows a grid. The new lines must lie exactly on the old ones.
5. **`prepare.py`** Makes the three layers of every frame, about 1.2 seconds each.
6. **`draw.mjs`** Draws the finished frames, about 0.5 seconds each.
7. **`check.py`** Then **`join.py`**.

## What went wrong before, and what fixed it

| Problem | Reason | What works |
| --- | --- | --- |
| Blotchy shadows, rough edges | The start was a repainted copy of the film | Always start from the original frames |
| The background flickers | It was cleaned new in every frame | One still background per shot, moved with the camera |
| Blue or pink rim on the light edge | The rim is half character, half sky | `clean()` in `prepare.py` gives the rim the colour of the light, and keeps only its softness |
| Holes in the body beside the red lines | Red lines and red sky look alike | Compare with the clean background, not with the colour |
| Two lines beside each other at jaw or forehead | The new line was 2 or 3 pixels off | Measure on the grid, and let skin, light and line use the same curve (`cone` in `heads.js`) |
| The head jumps in frames with smoke | The search for the head got lost | `poses.py ... move` with a small box around the face |
| The lilac of the mouth and the grey of the eyes turned gold | They are blue-grey, like the skin | `kb` boxes in `heads.js` keep the original colours there |
| Colours a little too dark | OpenCV reads the video with other colour rules | `video()` in `shots.py` |

## The other tools

- **`check.py`** Pictures side by side with the original, a large view with a grid, and a search for flicker. Look at every different drawing before you call a shot finished.
- **`voice.mjs`** Speaks lines with the two cloned voices. It needs the private `.voice` file.
- **`draw.html`** The page that `draw.mjs` opens.
