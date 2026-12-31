import { App } from './core/app.js';
import { store as prefs, isPhone } from './core/util.js';
import { el, btn, icon, slider } from './ui/icons.js';
import { panels } from './ui/panels.js';
import { timeline } from './ui/timeline.js';
import { dialogs, pickFile } from './ui/dialogs.js';
import { openProject } from './core/storage.js';
import { makeApi } from './api.js';
import { waterDrop } from './sample.js';
import { Voices } from './voice/voices.js';

const $ = id => document.getElementById(id);
const app = new App($('view')); app.voices = new Voices(); const studio = makeApi(app);
window.studio = studio;
const pan = panels(app, $('panel'));
timeline(app, $('time'));
const dlg = dialogs(app, $('dlg'), () => waterDrop(studio));

// ---- top bar ----
const name = el('input', { class: 'name', 'aria-label': 'Animation name', maxlength: 60, spellcheck: 'false', onchange: () => { app.project.name = name.value.trim() || 'Untitled'; name.value = app.project.name; app.touched(); }, onkeydown: e => { if (e.key === 'Enter') name.blur(); } });
const state = el('span', { class: 'state' });
const undo = btn('undo', 'Undo (Ctrl Z)', () => app.history.undo()), redo = btn('redo', 'Redo (Ctrl Shift Z)', () => app.history.redo());
const bLayers = btn('layers', 'Layers', () => pan.open('layers')), bFx = btn('fx', 'Light effects', () => pan.open('fx'));
$('top').append(btn('home', 'My animations', () => dlg.home()), name, state, el('span', { class: 'push' }), undo, redo, btn('fit', 'Fit the page to the screen (0)', () => app.fit(), { class: 'ib pc' }), bFx, bLayers, btn('help', 'Help', () => dlg.help()),
  el('button', { type: 'button', class: 'go', title: 'Save or share', onclick: () => dlg.exporter(), 'aria-label': 'Save or share', html: icon('save') + '<span>Save</span>' }));
app.on('project', () => { name.value = app.project.name; });
app.on('saving', s => { state.textContent = { waiting: '', saved: 'Saved in this browser', failed: 'Not saved: browser storage is full or blocked' }[s]; if (s === 'failed') app.say('This browser could not save. Use Save, Project file to keep your work.'); });
const hist = () => { undo.disabled = !app.history.past.length; redo.disabled = !app.history.future.length; }; app.on('history', hist); hist();

// ---- tools ----
const TOOLS = [['brush', 'Brush (B)'], ['eraser', 'Eraser (E)'], ['fill', 'Fill (F)'], ['lassofill', 'Lasso fill: draw a shape and it fills (L)'], ['shape', 'Shapes (S)'], ['move', 'Select and move (V)'], ['pick', 'Pick a colour (I)'], ['hand', 'Move the page (H)', 1]];
const swatch = el('button', { type: 'button', class: 'swatch', title: 'Colour', 'aria-label': 'Colour', onclick: () => pan.open('color') });
const tb = {}; $('tools').append(swatch, ...TOOLS.map(([id, t, pc]) => tb[id] = btn(id, t, () => { if (app.tool === id || !isPhone()) { app.setTool(id); if (['brush', 'eraser'].includes(id)) pan.open('brush'); } else { app.setTool(id); if (pan.current) pan.open(null); } }, { class: 'ib' + (pc ? ' pc' : '') })));
const col = () => swatch.style.setProperty('--c', app.color); app.on('color', col); col();
const tool = () => { for (const k in tb) tb[k].setAttribute('aria-pressed', k === app.tool); $('view').className = app.tool === 'hand' ? 'hand' : ['brush', 'eraser', 'shape'].includes(app.tool) ? 'none' : ''; context(); }; app.on('tool', tool);
app.on('panel', p => { bLayers.setAttribute('aria-pressed', p === 'layers'); bFx.setAttribute('aria-pressed', p === 'fx'); });

// ---- size and opacity within thumb reach (phones) ----
const qs = slider('Size', { min: 1, max: 600, curve: 2.4, value: app.activeBrush.size, fmt: v => Math.round(v), oninput: v => app.setBrushProp('size', v) });
const qo = slider('Opacity', { min: .02, max: 1, step: .01, value: app.activeBrush.opacity, fmt: v => Math.round(v * 100), oninput: v => app.setBrushProp('opacity', v) });
$('quick').append(qs, qo); app.on('brush', () => { qs.set(app.activeBrush.size); qo.set(app.activeBrush.opacity); });

// ---- options for the current tool ----
const ctx = $('context');
function context() {
  const t = app.tool, k = [];
  if (t === 'fill') k.push(slider('Close gaps', { min: 0, max: 40, value: app.fill.gap, oninput: v => app.setFill({ gap: v }) }), el('select', { class: 'box', 'aria-label': 'Which lines to follow', onchange: e => app.setFill({ all: e.target.value === '1' }) }, el('option', { value: '1', ...(app.fill.all ? { selected: true } : {}) }, 'All layers'), el('option', { value: '0', ...(app.fill.all ? {} : { selected: true }) }, 'This layer')));
  if (t === 'shape') for (const [s, n] of [['line', 'Line'], ['ellipse', 'Oval'], ['rect', 'Box']]) k.push(btn(s, n, () => { app.shape = s; context(); }, { 'aria-pressed': app.shape === s }));
  if (t === 'lassofill') k.push(el('span', { class: 'note' }, 'Draw round an area to fill it'));
  if (t === 'pick') k.push(el('span', { class: 'note' }, 'Touch a colour in the picture'));
  if (t === 'move') {
    if (app.float) { const m = app.float.m; k.push(btn('fliph', 'Flip left to right', () => app.floatSet({ sx: -m.sx })), btn('flipv', 'Flip top to bottom', () => app.floatSet({ sy: -m.sy })), btn('copy', 'Copy', () => app.copyDrawing()), btn('trash', 'Delete', () => app.floatDelete()), el('button', { type: 'button', class: 'go', html: icon('check') + 'Done', onclick: () => app.commitFloat() })); }
    else k.push(el('span', { class: 'note' }, 'Circle a part, or tap for all'), btn('paste', 'Paste', () => app.pasteDrawing(), { disabled: !app.clip }), btn('image', 'Add a picture', async () => { const f = await pickFile('image/*'); if (f) app.placeImage(f).catch(() => app.say('That picture could not be opened.')); }));
  }
  ctx.replaceChildren(...k); ctx.hidden = !k.length;
}
app.on('float clip', context);
tool();

let tt; app.on('toast', t => { const n = $('toast'); n.textContent = t; n.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => n.classList.remove('on'), 2600 + t.length * 28); });

// ---- keyboard ----
addEventListener('keydown', e => {
  app.shiftDown = e.shiftKey;
  if (e.target.closest?.('input:not([type=range]):not([type=checkbox]),select,textarea') || $('dlg').open || !app.project) return;
  const k = e.key.toLowerCase(), mod = e.ctrlKey || e.metaKey;
  if (mod) {
    if (k === 'z') { e.preventDefault(); e.shiftKey ? app.history.redo() : app.history.undo(); } else if (k === 'y') { e.preventDefault(); app.history.redo(); }
    else if (k === 'c') app.copyDrawing(); else if (k === 'v') app.pasteDrawing(); else if (k === 's') { e.preventDefault(); app.save(true); dlg.exporter(); }
    return;
  }
  const b = app.activeBrush, act = { b: () => app.setTool('brush'), e: () => app.setTool('eraser'), f: () => app.setTool('fill'), l: () => app.setTool('lassofill'), s: () => app.setTool('shape'), v: () => app.setTool('move'), i: () => app.setTool('pick'), h: () => app.setTool('hand'),
    n: () => app.newDrawing(), d: () => app.newDrawing(true), p: () => app.toggle(), t: () => dlg.voice.line(), o: () => app.setOnion({ on: !app.onion.on }), 0: () => app.fit(), ',': () => app.stepDrawing(-1), '.': () => app.stepDrawing(1), arrowleft: () => app.setFrame(app.frame - 1), arrowright: () => app.setFrame(app.frame + 1),
    '[': () => app.setBrushProp('size', Math.max(1, Math.round(b.size / 1.15 - .5))), ']': () => app.setBrushProp('size', Math.min(600, Math.round(b.size * 1.15 + .5))), enter: () => app.commitFloat(), escape: () => { app.dropFloat(); app.pause(); }, delete: () => (app.float ? app.floatDelete() : app.clearCel()), backspace: () => (app.float ? app.floatDelete() : app.clearCel()),
    ' ': () => { app.spaceDown = true; $('view').classList.add('hand'); } }[k];
  if (act && !(e.target.matches?.('input[type=range]') && k.startsWith('arrow'))) { e.preventDefault(); if (!e.repeat || '[],.'.includes(k) || k.startsWith('arrow')) act(); }
});
addEventListener('keyup', e => { app.shiftDown = e.shiftKey; if (e.key === ' ') { app.spaceDown = false; tool(); } });
addEventListener('blur', () => { app.spaceDown = app.shiftDown = false; });
$('stage').addEventListener('dragover', e => e.preventDefault());
$('stage').addEventListener('drop', e => { e.preventDefault(); const f = e.dataTransfer.files[0]; if (f?.type.startsWith('image/') && app.project) app.placeImage(f); });
addEventListener('beforeunload', e => { if (app.dirtySince) { app.save(true); e.preventDefault(); } });

// ---- start: go back to the last animation, or show the start screen ----
(async () => {
  if (/[#&]bot=/.test(location.hash)) { const { bot } = await import('./bot.js'); if (await bot(app, studio, $('dlg'))) return; }
  if (location.hash === '#sample') { await waterDrop(studio); app.play(); return; }
  const last = prefs.get('last');
  if (last) try { await app.setProject(await openProject(last)); return; } catch { prefs.set('last', null); }
  dlg.home();
})().finally(() => { document.documentElement.dataset.ready = '1'; });

if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => {});

// Some phones drop a tap that comes right after a drawn line. If a button was tapped
// but no click arrived, press it ourselves (and ignore the real click if it turns up late).
{
  let down = null, late = null;
  addEventListener('pointerdown', e => { late = null; const b = e.pointerType !== 'mouse' && e.target.closest?.('button'); down = b ? { b, x: e.clientX, y: e.clientY, id: e.pointerId, t: e.timeStamp } : null; }, true);
  addEventListener('pointercancel', () => { down = null; }, true);
  addEventListener('pointerup', e => {
    const d = down; down = null;
    if (!d || d.id !== e.pointerId || e.timeStamp - d.t > 500 || Math.hypot(e.clientX - d.x, e.clientY - d.y) > 12) return;
    d.wait = setTimeout(() => { if (d.clicked || d.b.disabled || !d.b.isConnected) return; late = { b: d.b, until: performance.now() + 700 }; d.b.click(); }, 70);
    pending = d;
  }, true);
  let pending = null;
  addEventListener('click', e => {
    if (!e.isTrusted) return; const b = e.target.closest?.('button');
    if (late && b === late.b && performance.now() < late.until) { late = null; e.stopImmediatePropagation(); e.preventDefault(); return; }
    if (pending && b === pending.b) { pending.clicked = true; clearTimeout(pending.wait); pending = null; }
  }, true);
}
