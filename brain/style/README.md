# How the brother's film looks and moves

Read this before you draw or animate anything. It was measured in his film, picture by picture. The owner compares every new video with it.

## The first rule: his characters stay his characters

**Use his own drawings. Never remake the two characters.** No 3D bodies, no redrawing, no new model, no repainting. All of that was tried and the owner said each time that it looks ugly. What works is: cut his drawing out of the frame, sharpen it, put it in a new place. The tools for this are in [`../part-1/tools`](../part-1/README.md).

New things may be: the order, the story, the camera, the place behind them, smoke, light, lightning, stones, ink pictures. These must look like his too.

## Colours

Skin is flat. There is one base colour, one flat shadow and a big flat light area with a hard edge. No soft shading, no texture on skin.

| | Base | Shadow | Light side | Other |
| --- | --- | --- | --- | --- |
| **Light blue fighter**, normal light | `#70b3d7` | `#4e7baa`, close and dark places `#1b7594` | `#fdf8fe`, lilac `#d9cdf3` | eyes `#2c2944` with grey rings and two small white lights |
| **Dark blue one** (Finneous) | `#023367`, face `#03376f` | `#0a1c42` | lilac `#b9c5f7`, `#c4bcf0` | red lines `#e3134c`, white H light `#fdf8fe` with a red edge `#ea3078` |

| World | Colour | World | Colour |
| --- | --- | --- | --- |
| Sky | `#c92a62`, `#a74965`, `#71283f` | Ground lit | `#cd9dad`, `#b28293` |
| Far haze | `#e8cade` | Ground, middle and shadow | `#8c5a6d`, `#4f1e2d`, `#190914` |
| Smoke | `#f7e0ef` with shade `#eac1d4` | Ink pictures | `#000000` on `#fdf3fc` |

**The blue morning before the sky turned red** is the same painting with new colours. Only the red place is changed, the characters stay as they are. From dark to light: `#0d1a29`, `#1a2b54`, `#3861a8`, `#7099cc`, `#b3d1db`, `#e6f0cc`, `#fffae6`. See `dawn()` in `base.py`.

## Lines

- Thin, even, very dark blue, almost black. About 3 pixels wide in a 1080 picture, also in a close-up. Lines get thinner at the end and are often left open.
- Few lines on the body. Small groups of 2 to 4 short lines under the eyes, on the forehead and at the muscles show effort.
- Many small upright lines on the forehead when the dark one is angry.

## Places

Painted with wide, soft brush strokes: cracks, scratches and light spots in the ground, torn clouds, rocks hanging in the sky. The top edge of every hill and rock is white pink. No clean gradients, no polygon rocks as a background. His empty places are in [`../world`](../world/README.md) and in `../part-1/art/bg`.

A character needs a **dark, soft contact shadow** on the ground, also while he is in the air: then the shadow is further away and smaller.

## Movement: why his fight looks real

1. **A new drawing for almost every step.** Every pose has another body, not the same body bent a little. Bending one drawing is what makes a walk or a jump look fake.
2. **One drawing stays 2 to 3 pictures, a fast hit only 1 or 2,** a hold 8 to 20. Talking faces stay long, only mouth and eyes change.
3. **The camera moves in every picture**, also when the drawing stays.
4. **Slow, fast, stop.** A body collects itself for 4 to 8 pictures, the hit takes 1 to 3, then it holds and only smoke, hair and tails move on.
5. **The weight is always visible.** The whole foot stands, the knee bends, the back bends with it. After a landing he goes deep down with one hand on the ground.
6. **Very near and very far.** A fist fills the picture, in the next moment he is tiny. A run comes from the far hill right into the camera in one second.
7. **Fast parts are torn.** The edge of an arm or leg turns into long points against the direction of the movement, for 1 or 2 pictures.
8. A character never slides. If he stands in a new place, this place must move exactly like the old one did. `track.py` measures his camera for that.

### Where to find which movement in his film

| Movement | Frames |
| --- | --- |
| Run towards the camera, one full second | 101-128 |
| Hands reach: straight hand, then a hand that grabs and lets go | 157-163, 199-201 |
| Jump over a rock, crouch | 207-270 |
| Landing on one knee in smoke | 511-535 |
| Close fight, blocks and kicks, both characters | 567-751 |
| Kick through the air, then fist into the camera | 865-888 |
| Dive from the sky with both fists | 918-942 |
| Body rolls over in the air: six different drawings | 960, 963, 966, 968, 970, 973, 975 |
| Lands on one hand, slides, gets up | 986-1015 |
| Dash to the horizon, body torn by speed | 1012-1029 |
| Jump from the sky, landing next to the other one | 1031-1056 |
| Gets up slowly | 1504-1560 |
| Walk towards us, whole body | 1734-1840 |
| Both arms up, fist against arm | 2409-2453 |

## Close faces

- The face fills the picture, often cut at the top. The head moves a little all the time: 2 to 5 pixels up and down, and the camera comes 3 to 7 percent closer.
- **Mouth and lips are always his.** Two or three drawings are enough: closed, half, open. The mouth changes every 2 to 5 pictures and only while there is a voice.
- Eyes: grey, with rings, very wide when he is scared, half closed when he is hurt. A blink takes about 6 pictures.
- Light tells the feeling: half the face white, half dark blue-green when danger is near.

| Face | Frames (mouth open / closed) |
| --- | --- |
| Blue, scared, half in the light | 271-335 |
| Blue, from the side, shouts | open 811, 821, less open 801, 831 |
| Blue, soft and sad | 1211-1231 |
| Blue, hurt, looks down | 1317-1349 |
| Blue, talks calmly | open 1571, closed 1561, 1566 |
| Blue, talks angrily | open 1581-1606, closed 1611-1621 |
| Blue, from the side, very close | open 1995, 2013, closed 2004, 2007 |
| Blue, only the mouth, only the eye | 2021-2106, 2107-2168 |
| Dark one, red eyes | open 1445, 1459, half 1452, 1473, 1480, closed 1466, 1494 |
| Dark one, from below | open 1424, closed 1434, 1438 |
| Dark one, teeth | 1629-1647 |
| Dark one, H light over the face, mouth below | 1654-1682 |
| Dark one, only the lips | open 1687, half 1691, closed 1699 |
| Dark one from behind | 1079-1090 |

## A hit

1. The hit itself is on the picture for 1 or 2 frames.
2. **Two or three ink pictures**, 2 frames each. They are never clean black shapes in a white frame. The edges are rough brush strokes pulled in the direction of the hit, dry scratches inside the black, thin double speed lines from the edge of the picture, a thin red and blue colour edge. His own are at 402, 1091-1093, 1648-1653, 2181-2185, 2604-2656. Always fill the whole picture: a white border shows at once.
3. White light for 3 or 4 frames that gets weaker.
4. The camera shakes hard and gets calm in half a second.
5. Smoke, stones, then stillness.

## Smoke, stones, light

- **Smoke** is not a grey cloud. It is a group of flat, round, pale pink balls with a thin ink line and one flat shade. Holes open in it, the holes grow, and in the end only thin crescents are left. The whole life is 15 to 25 frames.
- **Stones** are small, dark, with three flat sides and a line. They fly up fast and turn.
- **Lightning and beams** are white with a ragged red edge, never only red. They change shape every 2 frames.
- **H light:** two tall and one wide white point across the face of the dark one, with a red edge. It flickers a little.
- A few small glowing dots drift through almost every picture. The corners are darker.

## Camera and cuts

- Shots last 1 to 3 seconds. In a fight there is a cut on every hit. A quiet face may stay 4 seconds.
- After a very fast part comes one long, quiet picture.
- Far view to show the place, then behind a shoulder, then a face, then a hand or an eye, then the hit.

## Story

Short sentences, much silence. The two were best friends, and the fight hurts both. The light one does not want to win, he wants his friend back. Give hope at the end, not doom: the owner asked for an attractive and beautiful story.

## Sound

- Real orchestra music and recorded sounds only. Never music made with code.
- Under the talking: a heart beat, one low note, heavy steps. Then a big power-up, silence, and the last hit.
- Every hit, step, landing, piece of cloth and power light has its own sound, exactly on its picture.
- The owner said the music and sounds of Part 1 are 98 percent perfect. Build the next part in the same way with `mix.py`.
- Voices: the brother is the light blue one, the cousin is the dark one. Dark lines get a deeper body and a big dark room.

## Check before you show it

- [ ] Every character is his drawing. Look at hands, tails and eyes at full size.
- [ ] No red bits of the old place between arms and tails, no hole in white parts.
- [ ] In every walk, run and fall there are many different drawings.
- [ ] Feet do not slide.
- [ ] Ink pictures are rough and fill the picture.
- [ ] Place the new film beside his film and look at both contact sheets.
- [ ] Nothing stays frozen at the end of a shot, not even for half a second.
