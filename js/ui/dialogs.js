// Project list, new animation, saving a video, help.
import { el, btn, icon, slider, esc } from './icons.js';
import { Project } from '../core/doc.js';
import { listProjects, openProject, deleteProject, projectToFile, projectFromFile } from '../core/storage.js';
import { exportVideo, exportGif, exportPngs, exportStill, outSize } from '../core/exporter.js';
import { fxActive } from '../core/fx.js';
import { isPhone, store as prefs } from '../core/util.js';
import { voiceDialogs } from './voice.js';

export const pickFile = accept => new Promise(ok => { const i = el('input', { type: 'file', accept, onchange: () => ok(i.files[0]), oncancel: () => ok(null) }); i.click(); });
const ago = t => { const m = (Date.now() - t) / 6e4; return m < 2 ? 'just now' : m < 60 ? Math.round(m) + ' min ago' : m < 1440 ? Math.round(m / 60) + ' h ago' : new Date(t).toLocaleDateString(undefined, { day: 'numeric', month: 'short' }); };
export const safeName = s => (s.replace(/[^\p{L}\p{N} ._-]/gu, '').trim() || 'animation').slice(0, 60);

export function dialogs(app, dlg, sample) {
  let guard = null, bye = null; // bye: tidies up when a dialog is closed or replaced
  const show = (title, kids, { close = !!app.project } = {}) => {
    bye?.(); bye = null;
    dlg.replaceChildren(el('div', { class: 'in' }, el('div', { class: 'head' }, el('h1', {}, title), close ? btn('close', 'Close', () => shut()) : null), ...kids));
    if (!dlg.open) dlg.showModal(); dlg.scrollTop = 0; dlg.canClose = close;
  };
  const shut = () => { if (guard && !guard()) return; guard = null; bye?.(); bye = null; dlg.close(); };
  dlg.addEventListener('cancel', e => { e.preventDefault(); if (dlg.canClose !== false) shut(); });
  dlg.addEventListener('click', e => { if (e.target === dlg && dlg.canClose) shut(); });
  const busy = text => show(text, [el('p', { class: 'tip' }, 'One moment.')], { close: false });
  const wrong = e => { console.error(e); show('That did not work', [el('p', {}, e.message || String(e)), el('div', { class: 'acts' }, el('button', { type: 'button', class: 'go', onclick: () => home() }, 'Back to my animations'))]); };

  async function home() {
    app.pause(); await app.save(true);
    let all = []; try { all = await listProjects(); } catch (e) { console.warn(e); }
    const card = p => el('div', { class: 'card' },
      el('button', { type: 'button', class: 'open', onclick: async () => { if (app.project?.id === p.id) return shut(); busy('Opening'); try { await app.setProject(await openProject(p.id)); shut(); } catch (e) { wrong(e); } } },
        el('span', { class: 'pic' }, p.thumb ? el('img', { src: p.thumb, alt: '' }) : null), el('b', {}, p.name), el('small', {}, `${(p.frames / p.fps).toFixed(1)} s, ${ago(p.updated)}`)),
      btn('trash', 'Delete ' + p.name, async () => { if (!confirm(`Delete “${p.name}”? This cannot be undone.`)) return; if (app.project?.id === p.id) { app.dirtySince = 0; clearTimeout(app._st); app.project = null; } await deleteProject(p.id); home(); }));
    show('Animetion Studio', [
      el('div', { class: 'acts', style: 'margin:14px 0 4px' }, el('button', { type: 'button', class: 'go', html: icon('plus') + 'New animation', onclick: () => create() }),
        el('button', { type: 'button', class: 'line', html: icon('play') + 'Water drop sample', onclick: async () => { busy('Drawing the sample'); try { await sample(app); shut(); app.play(); } catch (e) { wrong(e); } } }),
        el('button', { type: 'button', class: 'line', onclick: async () => { const f = await pickFile('.animetion,.zip,application/zip'); if (!f) return; busy('Opening'); try { await app.setProject(await projectFromFile(f), { fresh: true }); shut(); } catch (e) { wrong(e); } } }, 'Open project file')),
      el('h2', {}, 'My animations'), all.length ? el('div', { class: 'cards' }, all.map(card)) : el('p', { class: 'tip' }, 'Nothing here yet. Start a new animation, or open the sample to see how one is built.'),
      all.length ? el('p', { class: 'tip' }, 'Animations are kept in this browser only. Clearing browser data deletes them, so save a project file of anything you care about.') : null,
    ], { close: !!app.project });
  }

  const choice = (items, value, set) => { const row = el('div', { class: 'pickrow', role: 'group' }); const paint = () => { for (const b of row.children) b.setAttribute('aria-pressed', b.v === value); }; for (const [v, t, s] of items) { const b = el('button', { type: 'button', onclick: () => { value = v; paint(); set(v); } }, el('b', {}, t), s ? el('small', {}, s) : null); b.v = v; row.append(b); } paint(); return row; };

  function create() {
    let shape = '1:1', q = isPhone() ? 720 : 1080, fps = 12; const name = el('input', { class: 'txt', type: 'text', maxlength: 60, placeholder: 'Untitled', 'aria-label': 'Name' });
    show('New animation', [
      el('h2', {}, 'Name'), name,
      el('h2', {}, 'Shape'), choice([['1:1', 'Square', 'Posts'], ['9:16', 'Tall', 'Reels, Shorts'], ['16:9', 'Wide', 'YouTube']], shape, v => { shape = v; }),
      el('h2', {}, 'Picture size'), choice([[720, '720 p', 'Fast on any phone'], [1080, '1080 p', 'Sharper, needs more memory']], q, v => { q = v; }),
      el('h2', {}, 'Drawings per second'), choice([[8, '8', 'Rough, hand-drawn feel'], [12, '12', 'Usual for anime'], [24, '24', 'Very smooth, twice the work']], fps, v => { fps = v; }),
      el('div', { class: 'acts' }, el('button', { type: 'button', class: 'line', onclick: () => home() }, 'Back'), el('button', { type: 'button', class: 'go', onclick: async () => {
        const [a, b] = shape.split(':').map(Number), long = Math.round(q * 16 / 9 / 2) * 2, w = a === b ? q : a > b ? long : q, h = a === b ? q : a > b ? q : long;
        try { await app.setProject(Project.starter({ name: name.value.trim() || 'Untitled', w, h, fps }), { fresh: true }); shut(); app.say('Draw on the Lines layer, then press Frame for the next drawing.'); } catch (e) { wrong(e); }
      } }, 'Create')),
    ]);
  }

  function exporter() {
    app.pause(); app.commitFloat(); const p = app.project; if (!p) return;
    let kind = 'mp4', size = 0, loops = 1, fx = fxActive(p.fx), clear = false; const opts = el('div'), hasFx = fxActive(p.fx);
    const sizes = [[0, 'Same as canvas'], [720, '720 p'], [1080, '1080 p'], [1440, '1440 p']].map(([v, t]) => { const [w, h] = outSize(p, v); return [v, t, `${w} × ${h}`]; }).filter((x, i, a) => !i || x[2] !== a[0][2]);
    const sw = (t, v, set) => el('label', { class: 'field' }, t, el('input', { type: 'checkbox', class: 'switch', ...(v ? { checked: true } : {}), onchange: e => set(e.target.checked) }));
    const paint = () => { opts.replaceChildren(...[
      kind === 'mp4' && el('h2', {}, 'Size'), kind === 'mp4' && choice(sizes, size, v => { size = v; }),
      kind === 'mp4' && el('div', { style: 'margin-top:10px' }, slider('Play it', { min: 1, max: 10, value: loops, fmt: v => v + '×', oninput: v => { loops = v; } })),
      hasFx && kind !== 'file' && sw('Include light effects', fx, v => { fx = v; }), (kind === 'png' || kind === 'zip') && sw('See-through background', clear, v => { clear = v; }),
      kind === 'zip' && el('p', { class: 'tip' }, 'In After Effects choose File, Import, File, pick frame_0001.png and tick PNG Sequence.'),
      kind === 'file' && el('p', { class: 'tip' }, 'Keeps every layer and drawing, so you can go on working on another phone or PC.'),
    ].filter(Boolean)); go.textContent = { mp4: 'Make the video', gif: 'Make the GIF', zip: 'Make the pictures', png: 'Save the picture', file: 'Save the project file' }[kind]; };
    const go = el('button', { type: 'button', class: 'go', onclick: () => run() });
    show('Save or share', [el('h2', { style: 'margin-top:12px' }, 'What do you want?'), choice([['mp4', 'Video', 'MP4 for YouTube, Reels'], ['gif', 'GIF', 'Short loops'], ['zip', 'Pictures', 'PNG frames for After Effects'], ['png', 'This frame', 'One PNG'], ['file', 'Project file', 'To move or back up']], kind, v => { kind = v; paint(); }), opts, el('div', { class: 'acts' }, go)]);
    paint();
    async function run() {
      let stop = false; const bar = el('progress', { max: 1, value: 0 }), note = el('p', { class: 'tip' }, 'Keep this page open until it is done.');
      show('Working on it', [el('div', { style: 'margin-top:16px' }, bar), note, el('div', { class: 'acts' }, el('button', { type: 'button', class: 'line', onclick: () => { stop = true; } }, 'Cancel'))], { close: false });
      const o = { size, loops, fx, clear, progress: v => { bar.value = v; }, cancelled: () => stop };
      try {
        const r = kind === 'mp4' ? await exportVideo(app, o) : kind === 'gif' ? await exportGif(app, { ...o, size: 0 }) : kind === 'zip' ? await exportPngs(app, o) : kind === 'png' ? await exportStill(app, o) : { blob: await projectToFile(app), ext: 'animetion' };
        finished(r);
      } catch (e) { if (e.name === 'AbortError') return exporter(); wrong(e); }
    }
    function finished(r) {
      const file = new File([r.blob], safeName(p.name) + '.' + r.ext, { type: r.blob.type }), url = URL.createObjectURL(file), mb = (file.size / 1048576).toFixed(1);
      guard = () => { setTimeout(() => URL.revokeObjectURL(url), 60000); return true; };
      const view = /mp4|webm/.test(r.ext) ? el('video', { class: 'result', src: url, controls: true, loop: true, autoplay: true, playsinline: true }) : /gif|png/.test(r.ext) ? el('img', { class: 'result', src: url, alt: 'Your picture' }) : null;
      const share = navigator.canShare?.({ files: [file] }) && isPhone();
      show('Ready', [view, el('p', { class: 'tip' }, `${file.name}, ${mb} MB${app.audio.has && r.ext === 'mp4' && !r.sound ? '. This browser could not add the sound; open the studio in Chrome on Android or Windows for that.' : ''}`),
        el('div', { class: 'acts' }, share ? el('button', { type: 'button', class: 'line', onclick: () => navigator.share({ files: [file], title: p.name }).catch(() => {}) }, 'Share') : null, el('a', { class: 'go', href: url, download: file.name, style: 'text-decoration:none', html: icon('save') + 'Download' }))].filter(Boolean));
    }
  }

  function help() {
    const dl = rows => el('dl', { class: 'keys', html: rows.map(([a, b]) => `<dt>${esc(a)}</dt><dd>${esc(b)}</dd>`).join('') });
    show('Help', [
      el('h2', {}, 'Make your first loop'), el('p', { style: 'margin:0' }, 'Draw an outline on the Lines layer. Press Frame and trace it again, a little differently: the faint red drawing shows where the last one was. Do 6 to 8 of these and press play. Then add paint on the Colour layer, and light in Effects.'),
      el('h2', {}, 'Fingers'), dl([['One finger', 'Draw'], ['Two fingers', 'Move, zoom and turn the page'], ['Tap with two fingers', 'Undo'], ['Tap with three fingers', 'Redo'], ['Tap the active tool again', 'Open its settings']]),
      el('label', { class: 'field', style: 'margin-top:8px' }, 'Draw with a pen only (fingers move the page)', el('input', { type: 'checkbox', class: 'switch', ...(app.penOnly ? { checked: true } : {}), onchange: e => { app.penOnly = e.target.checked; prefs.set('penOnly', app.penOnly); } })),
      el('h2', {}, 'Timing sheet'), dl([['1, 2, 3', 'A new drawing starts here'], ['Line after a number', 'That drawing is held'], ['×', 'Empty drawing']]),
      el('h2', {}, 'Voices'), el('p', { style: 'margin:0' }, 'Press the microphone above the timing sheet, pick who is speaking and type the words. The line starts at the frame you are on. Tap a line on the sheet to change, move or delete it. Only add a voice if it is yours, or the person said yes.'),
      el('h2', {}, 'Keyboard'), dl([['B, E, F, L, S, V', 'Brush, eraser, fill, lasso fill, shape, move'], ['[ and ]', 'Smaller or bigger brush'], ['N, D', 'New frame, repeat this drawing'], [', and .', 'Previous or next drawing'], ['P', 'Play or pause'], ['T', 'Voice line'], ['O', 'Onion skin'], ['Ctrl Z, Ctrl Shift Z', 'Undo, redo'], ['Hold Space, or wheel', 'Move the page, zoom'], ['Alt click', 'Pick a colour'], ['0', 'Fit the page to the screen']]),
    ]);
  }

  function frameMenu() {
    const run = fn => () => { shut(); fn(); }, b = (i, t, s, fn, off) => el('button', { type: 'button', disabled: !!off, onclick: run(fn) }, el('b', {}, t), el('small', {}, s));
    show('Frame tools', [el('div', { class: 'pickrow', style: 'margin-top:14px;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr))' },
      b('copy', 'Copy drawing', 'Only the active layer', () => app.copyDrawing()), b('paste', 'Paste drawing', 'Then move or resize it', () => app.pasteDrawing(), !app.clip),
      b('image', 'Add a picture', 'Place a photo or sketch', async () => { const f = await pickFile('image/*'); if (f) app.placeImage(f).catch(() => app.say('That picture could not be opened.')); }),
      b('trash', 'Clear drawing', 'Only the active layer', () => app.clearCel()), b('cut', 'New drawing here', 'On this layer, no extra time', () => app.splitHere()), b('join', 'Hold the one before', 'Removes this drawing from the layer', () => app.mergeHere()),
      b('mic', 'Voice line', 'Type it and a voice says it', () => voice.line()),
      b('sound', app.project.audio ? 'Change sound' : 'Add sound', 'Music or a recording', async () => { const f = await pickFile('audio/*,video/mp4'); if (f) { app.project.audio = { name: f.name, blob: f, offset: 0 }; try { await app.audio.load(); app.touched(); app.say('Sound added. It plays with the animation.'); } catch { app.project.audio = null; await app.audio.load(); app.say('That sound file could not be read. Try MP3, WAV or M4A.'); } } }),
      app.project.audio ? b('trash', 'Remove sound', app.project.audio.name, async () => { app.project.audio = null; await app.audio.load(); app.touched(); }) : ''),
      app.project.audio && slider('Music loudness', { min: 0, max: 1.5, step: .05, value: app.project.audio.vol ?? 1, fmt: v => Math.round(v * 100) + '%', oninput: v => { app.project.audio.vol = v; app.touched(); } }),
      el('h2', {}, 'Onion skin'), slider('Drawings before', { min: 0, max: 4, value: app.onion.before, oninput: v => app.setOnion({ before: v }) }), slider('Drawings after', { min: 0, max: 4, value: app.onion.after, oninput: v => app.setOnion({ after: v }) }), slider('Strength', { min: .05, max: .9, step: .01, value: app.onion.opacity, fmt: v => Math.round(v * 100) + '%', oninput: v => app.setOnion({ opacity: v }) }),
      el('p', { class: 'tip' }, 'Red is the drawing before, green is the drawing after.')].filter(Boolean));
  }
  app.on('framemenu', frameMenu);
  const voice = voiceDialogs(app, { show, shut, choice, onShut: f => { bye = f; }, pickFile, safeName });
  return { home, create, exporter, help, frameMenu, shut, voice };
}
