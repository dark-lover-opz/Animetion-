# Animetion Studio

Draw frame-by-frame animation in your browser, on a phone or a PC. Nothing to install.

![The studio with the water drop sample open](docs/studio.jpg)

## What it does

- **10 brushes**: rough broken ink, clean pen, pencil, streaky paint, wash, airbrush, speckle, flat marker, light and smudge. Pen pressure works.
- **Frames and layers**: a timing sheet, held drawings, onion skin, mixing modes, clipping, and an automatic line wobble.
- **Fill that closes gaps**, so it works on broken outlines. There is also a lasso fill.
- **Moving light**: glow, light leaks, water swirls, dust, grain, camera shake and blur.
- **Sound**: add music or a voice and it plays in time.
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

## Files

| Folder | What is inside |
| --- | --- |
| `js/core` | Brushes, fill, layers, effects, saving and video export |
| `js/ui` | Timeline, panels and dialogs |
| `vendor` | [mp4-muxer](https://github.com/Vanilagy/mp4-muxer) and [gifenc](https://github.com/mattdesl/gifenc), both MIT |
| `fonts` | M PLUS Rounded 1c, SIL Open Font License |
