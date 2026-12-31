# The Promise, Part 1: how it all started

A 1:52 film, 1920 x 1080, 30 pictures a second, 41 shots, all new drawings. It tells what happened **before** the fight in the brother's film, so it is the beginning of the movie. The brother's film can follow after it.

The owner asked for: the same characters, the feeling of the brother's film in picture, music and sound, but other moments and other camera work; real music, never music made with code; the same two voices; white subtitles in the same font and size as in the brother's film; 16:9; longer than 1:30.

## The story

Two friends stand on the high cliff in a blue and golden world. One asks: "If I ever get lost, will you come and find me?" The other promises it. Then a cyan star falls. The friend pushes Gold out of the way and is hit himself. The sky turns red, and the friend becomes D21. Gold does not want to fight him. For one moment he reaches his friend behind the X light, who can only say one word: "run". The cliff breaks, Gold falls. He wakes up in the ash and walks towards the light, because he has a promise to keep.

**Names on screen:** "Nimquo presents", "The Promise, Part 1", "To be continued". These were a suggestion, the owner can change them.

## Shot by shot

| Shot | Starts | What happens | Line |
| --- | --- | --- | --- |
| s01 | 0:00 | Clouds and flying rocks in the golden morning, "Nimquo presents" | |
| s02 | 0:05 | The high cliff, two tiny friends on top | Gold: before the sky turned red, there were two of us |
| s03 | 0:11 | Both from behind, wind in tails and hair | Friend: if I ever get lost... |
| s03b | 0:13 | The friend from the side, before the change: no light lines, soft eyes | Friend: will you come and find me? |
| s04 | 0:17 | Gold, close | Gold: always, that's a promise |
| s05 | 0:20 | Their tails hook into each other | |
| s06 | 0:23 | A cyan star appears in the sky | |
| s07 | 0:25 | The star in Gold's eye, heart beat | |
| s08 | 0:27 | Gold is scared, fast lines | Friend: look out! |
| s09 | 0:28 | Four black and white drawings: he pushes him away and is hit | |
| s10 | 0:29 | The light hits the ground, the red runs over the blue world | |
| s11 | 0:32 | Title | |
| s12 | 0:36 | Gold crouches in the ash | |
| s13 | 0:39 | He walks and calls | Gold: hey! where are you? |
| s14 | 0:42 | A shape in the smoke, the light lines wake up from the feet to the X | |
| s15 | 0:46 | D21, close | D21: he can't hear you |
| s16 | 0:48 | Gold, close | Gold: what did you do to him? |
| s17 | 0:51 | D21 walks towards us, heavy steps on the beat | D21: I gave him what you never could |
| s18 | 0:53 | The X light bursts | D21: power |
| s19 | 0:55 | From below | D21: he always stood in your shadow |
| s20 | 0:57 | Only the lips | D21: now, you will stand in mine |
| s21 | 0:59 | His shadow falls on Gold | |
| s22 | 1:01 | Gold stands up straight | Gold: I'm not going to fight you |
| s23 | 1:03 | D21, teeth, eyes full of light | D21: then you will fall |
| s24 | 1:05 | The lightning fist | |
| s25 | 1:06 | He dives, the ground breaks | |
| s26 | 1:09 | Gold runs over flying plates, lightning behind him | |
| s27 | 1:12 | He jumps out of the explosion | |
| s28 | 1:13 | D21 attacks | |
| s29 | 1:15 | Gold's eye wakes up | |
| s30 | 1:17 | He opens his hand, he does not make a fist | |
| s31 | 1:18 | Gold against cyan | |
| s32 | 1:21 | Gold, shouting | Gold: I made you a promise! |
| s33 | 1:23 | The X light breaks | |
| s34 | 1:24 | The friend's own face, one tear | Friend: run |
| s35 | 1:27 | The top of the cliff explodes | |
| s36 | 1:29 | Gold falls | |
| s37 | 1:32 | His hand, D21 far above on the edge | Echo of the friend: will you come and find me? |
| s38 | 1:35 | Dark. Gold opens his eyes | |
| s39 | 1:38 | He walks towards the X light on the horizon | Gold: wait for me, I'm coming to find you |
| s40 | 1:46 | "To be continued", music credit | |

## Ideas for what comes next

The brother's film works as the next part: they meet again and fight. In between there is room for the way through the red world. Ask the owner before writing it.

## The sound

- **Music:** "Hiraeth" and "Nightfall" by Scott Buckley, real orchestra pieces, CC BY 4.0. This line has to stand in the description of every upload:
  > Music: 'Hiraeth' and 'Nightfall' by Scott Buckley, released under CC-BY 4.0. www.scottbuckley.com.au
- **How the brother's film sounds:** loud action first. Under the talking only a heart beat, one long low note and heavy steps. Then a big power-up, silence, and the last hit. Part 1 is built the same way.
- **Cuts stand on the beat:** Nightfall has 80 beats a minute, one beat is 0.75 seconds. From s25 to s35 every cut lies on a beat, and its last big hit is the explosion of the cliff.
- **Sounds:** recorded thunder, wind, impacts and steps from Meta "Unity-NorthStar" (MIT), Kenney "Impact", "Sci-fi" and "RPG" sounds (CC0) and moodist. A few hits were cut out of the brother's own film.
- **Voices:** "Blue fighter" speaks Gold, "Dark Phineas" speaks D21 and also the friend before the change, softer and without the dark room. The voice files are private and not here.

## Making it again or changing a shot

`tools/` holds the programs, `art/` the drawings they use. They were written for one folder, so copy them back first:

1. `python3 -m pip install skia-python opencv-python-headless numpy scipy soundfile pillow`
2. `python3 tools/unpack.py /home/claude/p2` puts the programs and the drawings where they belong.
3. `python3 look.py act3 test.jpg s24:.2,.8` shows a shot at 0.2 and 0.8 seconds. Always look first, then render.
4. `python3 rend.py s24` renders one shot. All shots: write their names into `todo.txt` and start `q.sh` twice. Every shot runs in its own process, because one long process runs out of memory.
5. `python3 mix.py` makes the sound, `python3 final.py` joins everything and writes the subtitles.

The sound step needs files that are not in this repository: the music (address above), the sound libraries, the spoken lines and the brother's film.

| File | What is in it |
| --- | --- |
| `eng.py` | drawing engine: bending a drawing, light and shade, lightning, smoke, rocks, glow |
| `kit.py` | how every character drawing moves, mouths, backgrounds |
| `act1.py` to `act5.py` | the shots |
| `film.py` | list of shots, lengths, places of the voices |
| `mix.py` | music, sounds and voices |
| `final.py` | joins the shots, subtitles, export |

## What was learnt

- Mouths always come from the brother's drawings. They were redrawn as clean shapes (`mouth()` in `kit.py`).
- A cut-out figure needs a smooth outline of its own. Rough edges show at once in a close-up (`fixscared.py` shows how to repair one).
- Light on the edge of a figure must continue over the border of the picture, or it ends in a hard step.
- A figure that walks away must lift its feet. Making it smaller is not enough.
- Hold drawings for 2 pictures, but let the camera, smoke and light move on every picture.
