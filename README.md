# Animetion Studio

Draw frame-by-frame animation in your browser, on a phone or a PC. Nothing to install.

![The studio with the water drop sample open](docs/studio.jpg)

## What it does

- **10 brushes**: rough broken ink, clean pen, pencil, streaky paint, wash, airbrush, speckle, flat marker, light and smudge. Pen pressure works.
- **Frames and layers**: a timing sheet, held drawings, onion skin, mixing modes, clipping, and an automatic line wobble.
- **Fill that closes gaps**, so it works on broken outlines. There is also a lasso fill.
- **Moving light**: glow, light leaks, water swirls, dust, grain, camera shake and blur.
- **Sound**: add music and it plays in time.
- **Voices**: pick a voice, type the line, and it is spoken at the frame you are on. Four free voices are included, and you can add your own by recording 10 seconds.
- **Save as** MP4, GIF, PNG frames for After Effects, or a project file.

Animations are saved in the browser you draw in. Use **Save, Project file** to back one up or move it to another device.

## Put it online

There is no build step.

- **GitHub Pages**: Settings, Pages, Deploy from a branch, `master`, `/ (root)`, Save.
- **Vercel**: Add New Project, import this repository, leave every setting as it is, Deploy.

To run it on your own PC, open a terminal in this folder and run `python -m http.server`, then visit `http://localhost:8000`.

## Draw from code

The page has a `studio` object that uses the same brushes as your hand:

```js
studio.on('Lines', 0).stroke([[100, 100], [300, 220], [520, 160]], { brush: 'rough', color: '#1b2a6b', size: 9 });
```

`js/sample.js` draws the whole water drop this way. Add `#sample` to the address to open it.

## With the Telegram bot

The bot opens the studio inside Telegram and works in it while you watch: it traces the lines with the pen, puts in the colour and fills the timeline. Afterwards the animation is a normal project that you can change. `js/bot.js` does this. The film itself comes from the bot.

## Voices

Press the microphone above the timing sheet. The first line downloads the voice tool once (about 150 MB). After that it runs on your own device, also without internet. Recordings and words are never uploaded.

- **Add a voice** records you, reads a sound file, or opens a `.voice` file saved from another device.
- Only add your own voice, or the voice of someone who said yes.
- Voices you add stay in your browser. Do not put `.voice` files in this repository: it is public, and anyone could then use that voice.
- It speaks English.

From code:

```js
await studio.voice.say('Wait for me!', { voice: 'Young man', frame: 12 });
```

## Files

| Folder | What is inside |
| --- | --- |
| `js/core` | Brushes, fill, layers, effects, saving and video export |
| `js/ui` | Timeline, panels and dialogs |
| `js/voice` | The voices and the engine that speaks |
| `brain` | The characters, the world and the story of the film made with the studio, and how to make the next part. Start with [brain/README.md](brain/README.md) |
| `voice` | Voice model and the four free voices. Credits and licences are in [voice/README.md](voice/README.md) |
| `vendor` | [mp4-muxer](https://github.com/Vanilagy/mp4-muxer) and [gifenc](https://github.com/mattdesl/gifenc), both MIT, and the parts the voice tool needs |
| `fonts` | M PLUS Rounded 1c, SIL Open Font License |
