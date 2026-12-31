# The two characters

All numbers are for the picture size of the film, 1519 x 734.

## Gold fighter

![His sheet](gold-fighter/sheet.webp)

- **Head:** tall and pointed like a drop, wide at the ears. On top sit three curls and one small flame. In the talking scene it leans to the left. Never a round head.
- **Ears:** one pair, pointed, standing out to the sides, darker inside.
- **Eyes:** big, dark grey, almond shaped. Far away: flat dark with two small lights. Close: a lighter grey ring, a thin black upright slit, one white light on the upper right.
- **Marks:** dark blue broken lightning bands (`#2f2d4a`) on the arms.
- **Body:** slim, bare, drawn with few lines. One long tail with a leaf end.
- **Line colour:** `#160a08`, 3 to 4 pixels wide.

| Light | Skin | Shadow side | Deep shadow | Edge light |
| --- | --- | --- | --- | --- |
| In the dark of the rock (shots a, b) | `#c4851c` | `#925a10` | `#563814` | `#fef3d5` |
| In the open (shot e) | `#e5b133` to `#f0c249` | `#d89e27` | `#a06b1f` | `#fef3d9` |
| Close, talking (shot f) | `#e5af33` at the top | `#b57315` at the bottom | | `#fef5e0` |

![His mouths](gold-fighter/mouths.webp)

He talks with two mouth drawings, closed and open. They change every 2 to 5 frames while he speaks, and stay closed in pauses.

## D21, dark form

![His sheet](d21/sheet.webp)

- **Hair:** tall, thick, wavy like a flame. It moves slowly all the time.
- **Ears:** fins with two skins between three points.
- **Face:** smooth oval. With his power on, an X shaped light covers eyes and nose, and only the mouth shows. Without it: bright cyan eyes, small dark pupils, many thin shade lines on the forehead.
- **Lines:** glowing cyan bands across chest, shoulders, arms, belly and thighs, and a round mark with a cross on the stomach.
- **Tails:** two, each with an arrow end and a thin cyan line in the middle.
- **Line colour:** `#0b0519`, 3 to 4 pixels wide.

| Part | Colour |
| --- | --- |
| Skin | `#392273`, darker towards the bottom `#2c195c` |
| Shadow | `#1d0f3e` |
| Edge light | `#bfc7f4`, in the talking scene on his right side, which is the left side of the picture |
| Lines and eyes | `#2ee6ff`, with a soft glow |
| Middle of the X | `#f4feff` |
| Skin between the fin points | `#7660bf` |
| Lips | `#efccde` while he talks low, `#f4d4e9` under the X light. In the big close shot from `#9683a1` at the top to `#bfaec1` at the bottom, inside `#703455` |

![His mouths](d21/mouths.webp)

The X light trembles: a new shape every 2 frames. Lines glow in the same strength all the time.

## Files

| File | What it is |
| --- | --- |
| `gold-fighter/poses/`, `d21/poses/` | Every pose cut out, ready to lay over a background. In `sitting-hurt` the gap between arm and body still shows the dark rock |
| `gold-fighter/old-blue-sheet.webp`, `d21/old-blue-sheet.webp` | The old characters. Use them for body poses and for the mouths, never for heads or colours |
| `other-mouths.webp` | Mouths in the shots that are not done yet |
| `parts.js` | Draws the parts that belong to these characters: `crest`, `ear`, `mark`, `tiny`, and `hair`, `fin`, `xlight`, `tail`, `burst` |
| `heads.js` | Where every part sits on every head drawing of the talking scene |
| `ink.js` | The pen of the studio, for lines from code |
| `example.html` | Both heads drawn and moved with nothing but these files |

## Drawing a part

```js
import { crest, hair, xlight } from './parts.js';
crest(c, [753, -296, 1.0, 0], { skin, shade, light, edge }, 5, t);   // x, y of the root, size
hair(c, [1.2, 216, -556, 590], { skin, shade, light, edge }, 4, t);  // size, x, y, where the light lock ends
xlight(c, [768, 398, 1.12], n);                                      // x, y, size, frame number
```

Order from back to front: ears or fins, neck and body, face, edge light, lines, curls or hair, and the X light last.
