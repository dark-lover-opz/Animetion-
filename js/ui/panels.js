// Colour, brush, layer and effect settings.
import { el, btn, icon, slider } from './icons.js';
import { hexToRgb, rgbToHex, rgbToHsv, hsvToRgb, makeCanvas, clamp, isPhone } from '../core/util.js';
import { Stroke } from '../core/brush.js';
import { BLENDS } from '../core/doc.js';
import { FX_PRESETS, FX_SLIDERS } from '../core/fx.js';

export const PALETTE = ['#12151c', '#ffffff', '#1b2a6b', '#1f5fe0', '#59b7f2', '#bfe9fb', '#6a4bc4', '#c98fd9', '#f08a5d', '#ffd9b5', '#6b3a2e', '#b5452f', '#f2c14e', '#4f9d69', '#aeb6bf', '#4a5059'];
const pct = v => Math.round(v * 100) + '%';

export function panels(app, root) {
  const tabs = el('div', { class: 'tabs', role: 'tablist' }), sec = {}, mk = (id, title) => sec[id] = el('div', { 'data-sec': id }, el('div', { class: 'head closer' }, el('h2', {}, title), btn('close', 'Close', () => open(null))));
  mk('color', 'Colour'); mk('brush', 'Brush'); mk('layers', 'Layers'); mk('fx', 'Effects');
  const tabBtn = {}; for (const [id, t] of [['brush', 'Brush'], ['layers', 'Layers'], ['fx', 'Effects']]) tabs.append(tabBtn[id] = el('button', { type: 'button', role: 'tab', onclick: () => open(id) }, t));
  root.append(sec.color, tabs, sec.brush, sec.layers, sec.fx);
  let cur = null, tab = 'brush';
  function open(id) {
    if (id && id !== 'color') tab = id;
    cur = isPhone() && cur === id ? null : id; show();
  }
  function show() {
    const phone = isPhone(), vis = phone ? cur : tab;
    root.classList.toggle('open', phone && !!cur);
    for (const k in sec) sec[k].classList.toggle('show', phone ? k === vis : k === 'color' || k === vis);
    for (const k in tabBtn) tabBtn[k].setAttribute('aria-selected', k === tab);
    const fx = phone ? cur === 'fx' : tab === 'fx'; if (app.fxPreview !== fx) { app.fxPreview = fx; app.requestRender(); }
    if (vis === 'layers') drawThumbs(); if (vis === 'brush') drawBrushes();
    app.emit('panel', phone ? cur : tab);
  }
  matchMedia('(max-width: 900px)').addEventListener('change', () => { cur = null; show(); });
  app.on('touchcanvas', () => { if (cur && isPhone() && cur !== 'fx') { cur = null; show(); } });

  // ---- colour wheel ----
  const S = 208, wheel = makeCanvas(S * 2, S * 2); wheel.className = 'wheel'; wheel.style.width = wheel.style.height = S + 'px'; wheel.setAttribute('aria-label', 'Colour wheel');
  let hsv = [230, .7, .4], drag = null;
  const R = S - 4, r0 = R - 34, q = r0 * .69;
  function paintWheel() {
    const g = wheel.ctx; g.clearRect(0, 0, S * 2, S * 2); g.save(); g.translate(S, S);
    const cg = g.createConicGradient ? g.createConicGradient(0, 0, 0) : null;
    if (cg) { for (let i = 0; i <= 12; i++) cg.addColorStop(i / 12, `hsl(${i * 30},100%,50%)`); g.strokeStyle = cg; g.lineWidth = R - r0 - 8; g.beginPath(); g.arc(0, 0, (R + r0) / 2 + 2, 0, 7); g.stroke(); }
    g.fillStyle = `hsl(${hsv[0]},100%,50%)`; g.fillRect(-q, -q, q * 2, q * 2);
    let l = g.createLinearGradient(-q, 0, q, 0); l.addColorStop(0, '#fff'); l.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = l; g.fillRect(-q, -q, q * 2, q * 2);
    l = g.createLinearGradient(0, -q, 0, q); l.addColorStop(0, 'rgba(0,0,0,0)'); l.addColorStop(1, '#000'); g.fillStyle = l; g.fillRect(-q, -q, q * 2, q * 2);
    const a = hsv[0] / 57.2958, m = (R + r0) / 2 + 2, dot = (x, y, r, c) => { g.beginPath(); g.arc(x, y, r, 0, 7); g.fillStyle = c; g.fill(); g.lineWidth = 5; g.strokeStyle = '#fff'; g.stroke(); g.lineWidth = 2; g.strokeStyle = '#262b31'; g.stroke(); };
    dot(Math.cos(a) * m, Math.sin(a) * m, 13, `hsl(${hsv[0]},100%,50%)`); dot(-q + hsv[1] * q * 2, q - hsv[2] * q * 2, 12, app.color); g.restore();
  }
  const pick = e => { const b = wheel.getBoundingClientRect(), x = (e.clientX - b.left - b.width / 2) * S * 2 / b.width, y = (e.clientY - b.top - b.height / 2) * S * 2 / b.height;
    if (e.type === 'pointerdown') drag = Math.hypot(x, y) > r0 - 6 ? 'h' : 'q';
    if (drag === 'h') hsv[0] = (Math.atan2(y, x) * 57.2958 + 360) % 360; else { hsv[1] = clamp((x + q) / (2 * q), 0, 1); hsv[2] = clamp((q - y) / (2 * q), 0, 1); }
    app.setColor(rgbToHex(...hsvToRgb(...hsv))); };
  wheel.addEventListener('pointerdown', e => { wheel.setPointerCapture(e.pointerId); pick(e); }); wheel.addEventListener('pointermove', e => { if (drag) pick(e); });
  for (const v of ['pointerup', 'pointercancel']) wheel.addEventListener(v, () => { drag = null; });
  const hex = el('input', { type: 'text', maxlength: 7, 'aria-label': 'Colour code', onchange: () => { if (/^#?[0-9a-f]{6}$/i.test(hex.value.trim())) app.setColor('#' + hex.value.trim().replace('#', '').toLowerCase()); else hex.value = app.color; } });
  const now = el('span', { class: 'swatch', style: 'width:32px;height:32px' }), chip = c => el('button', { type: 'button', style: `--c:${c}`, 'aria-label': 'Use ' + c, onclick: () => app.setColor(c) });
  const recent = el('div', { class: 'chips' });
  sec.color.append(wheel, el('div', { class: 'hexrow' }, now, hex, el('button', { type: 'button', class: 'line', html: icon('pick') + 'Pick', onclick: () => { app.setTool('pick'); open(isPhone() ? null : tab); } })), el('div', { class: 'chips' }, PALETTE.map(chip)), recent);
  const colour = () => { const n = rgbToHsv(...hexToRgb(app.color)); if (!drag) { if (n[1] < .01 || n[2] < .01) n[0] = hsv[0]; hsv = n; } paintWheel(); hex.value = app.color; now.style.setProperty('--c', app.color); };
  const rec = () => { recent.replaceChildren(...app.recent.map(chip)); recent.hidden = !app.recent.length; };
  app.on('color', colour); app.on('recent', rec); colour(); rec();

  // ---- brushes ----
  const list = el('div', { class: 'brushes' }), set = el('div'); sec.brush.append(list, set);
  let listFor = null, sl = {};
  function drawBrushes() {
    const er = app.tool === 'eraser', src = er ? app.erasers : app.brushes, title = sec.brush.querySelector('h2'); title.textContent = er ? 'Eraser' : 'Brush';
    if (listFor !== er) {
      listFor = er;
      list.replaceChildren(...src.map(b => { const c = makeCanvas(236, 76); const x = el('button', { type: 'button', 'data-id': b.id, onclick: () => app.pickBrush(b.id) }, el('span', {}, el('b', {}, b.name), el('small', {}, b.hint)), c); preview(b, c); return x; }));
    }
    for (const b of list.children) b.setAttribute('aria-pressed', b.dataset.id === app.activeBrush.id);
    const b = app.activeBrush; set.replaceChildren(); sl = {};
    const add = (k, label, o) => { if (b[k] === undefined || (o.hide)) return; set.append(sl[k] = slider(label, { value: b[k], oninput: v => app.setBrushProp(k, v), ...o })); };
    add('size', 'Size', { min: 1, max: 600, curve: 2.4, fmt: v => Math.round(v) }); add('opacity', 'Opacity', { min: .02, max: 1, step: .01, fmt: pct });
    if (b.kind !== 'ink' && b.kind !== 'glow' && b.kind !== 'smudge') add('flow', 'Paint flow', { min: .01, max: 1, step: .01, curve: 1.8, fmt: pct });
    add('steady', 'Steady hand', { min: 0, max: 1, step: .01, fmt: pct });
    if (b.kind !== 'smudge' && b.kind !== 'spray') add('texture', 'Paper grain', { min: 0, max: 1, step: .01, fmt: pct });
    if (b.kind === 'ink' && !er) add('breaks', 'Line breaks', { min: 0, max: 1, step: .01, fmt: pct });
    set.append(el('button', { type: 'button', class: 'line', style: 'margin-top:8px', onclick: () => { app.resetBrush(); drawBrushes(); } }, 'Reset this brush'));
  }
  function preview(b, c) {
    c.ctx.clearRect(0, 0, 236, 76); if (b.kind === 'smudge') { c.ctx.fillStyle = '#2f6bdb'; c.ctx.fillRect(0, 14, 100, 48); c.ctx.filter = 'blur(9px)'; c.ctx.fillRect(60, 22, 110, 30); c.ctx.filter = 'none'; return; }
    if (app.stroke) return;
    const st = new Stroke({ brush: { ...b, size: b.kind === 'ink' || b.kind === 'glow' ? clamp(b.size, 5, 14) * (b.id.startsWith('e-') ? 2 : 1) : clamp(b.size, 14, 40), steady: 0 }, color: '#262b31', w: 236, h: 76, seed: 5, speedPress: false });
    for (let i = 0; i <= 40; i++) { const t = i / 40; st.add(22 + t * 192, 38 + Math.sin(t * 6.283) * 15, .25 + .6 * Math.sin(t * 3.14), i * 9); }
    st.finish(); c.ctx.globalAlpha = b.opacity; c.ctx.drawImage(st.buf, 0, 0); c.ctx.globalAlpha = 1;
  }
  const secOn = id => sec[id].classList.contains('show');
  app.on('brush', () => { if (!secOn('brush')) return; if (listFor !== (app.tool === 'eraser') || list.querySelector('[aria-pressed=true]')?.dataset.id !== app.activeBrush.id) drawBrushes(); else { sl.size?.set(app.activeBrush.size); sl.opacity?.set(app.activeBrush.opacity); } });

  // ---- layers ----
  const ltools = el('div', { class: 'row', style: 'display:flex;gap:2px;margin:2px 0 8px' }, btn('plus', 'Add layer', () => app.addLayer()), btn('copy', 'Copy layer', () => app.copyLayer()), btn('up', 'Move layer up', () => app.moveLayer(1)), btn('down', 'Move layer down', () => app.moveLayer(-1)), el('span', { class: 'push' }), btn('trash', 'Delete layer', () => app.deleteLayer()));
  const lbox = el('div'), paper = el('div'); sec.layers.append(ltools, lbox, paper);
  function layers() {
    if (!app.project) return;
    lbox.replaceChildren(...[...app.project.layers].reverse().map(l => {
      const on = l === app.layer, info = [l.still && 'same on every frame', l.clip && 'clipped', l.blend !== 'source-over' && BLENDS.find(b => b[0] === l.blend)?.[1].split(' (')[0], l.opacity < 1 && pct(l.opacity), l.wobble > 0 && 'wobbles'].filter(Boolean).join(', ');
      const box = el('div', { class: 'layer' + (on ? ' on' : ''), 'data-id': l.id }, el('div', { class: 'row' },
        el('button', { type: 'button', class: 'pick', 'aria-pressed': on, onclick: () => app.setLayer(l.id) }, makeCanvas(80, 80), el('span', {}, l.name, info ? el('small', {}, info) : null)),
        btn(l.visible ? 'eye' : 'eyeoff', (l.visible ? 'Hide ' : 'Show ') + l.name, () => app.setLayerProp(l, 'visible', !l.visible)),
        btn(l.locked ? 'lock' : 'unlock', (l.locked ? 'Unlock ' : 'Lock ') + l.name, () => app.setLayerProp(l, 'locked', !l.locked), { 'aria-pressed': l.locked })));
      if (on) {
        const sw = (k, t) => el('label', { class: 'field' }, t, el('input', { type: 'checkbox', class: 'switch', ...(l[k] ? { checked: true } : {}), onchange: e => { if (k === 'still' && e.target.checked && l.cels.length > 1 && !confirm('Keep only the drawing you see now on this layer? Its other drawings are removed. You can undo this.')) { e.target.checked = false; return; } app.setLayerProp(l, k, e.target.checked); } }));
        box.append(el('div', { class: 'more' },
          el('label', { class: 'field' }, 'Name', el('input', { type: 'text', value: l.name, maxlength: 30, onchange: e => app.setLayerProp(l, 'name', e.target.value.trim() || l.name) })),
          el('label', { class: 'field' }, 'Mixing', el('select', { onchange: e => app.setLayerProp(l, 'blend', e.target.value) }, BLENDS.map(([v, t]) => el('option', { value: v, ...(v === l.blend ? { selected: true } : {}) }, t)))),
          slider('Opacity', { min: 0, max: 1, step: .01, value: l.opacity, fmt: pct, oninput: v => app.setLayerProp(l, 'opacity', v, true), onchange: () => layers() }),
          slider('Wobble', { min: 0, max: 1, step: .01, value: l.wobble, fmt: pct, oninput: v => app.setLayerProp(l, 'wobble', v, true), onchange: () => layers() }),
          sw('still', 'Same on every frame'), sw('clip', 'Clip to the layer below'), sw('alphaLock', 'Paint only where there is paint')));
      }
      return box;
    }));
    const p = app.project, none = p.paper === 'none';
    paper.replaceChildren(el('div', { class: 'field', style: 'padding:0 8px;border-top:1px solid var(--bar-3);margin-top:6px' }, 'Paper', el('span', { style: 'display:flex;gap:8px;align-items:center' },
      el('input', { type: 'color', value: none ? '#ffffff' : p.paper, 'aria-label': 'Paper colour', onchange: e => app.edit(x => { x.paper = e.target.value; }) }),
      el('button', { type: 'button', class: 'line', 'aria-pressed': none, onclick: () => app.edit(x => { x.paper = none ? '#ffffff' : 'none'; }) }, none ? 'Use a colour' : 'See-through'))));
    drawThumbs();
  }
  function drawThumbs() {
    if (!app.project || !secOn('layers')) return;
    for (const b of lbox.querySelectorAll('[data-id]')) { const l = app.project.layer(b.dataset.id); if (!l) continue; const c = b.querySelector('canvas'), g = c.getContext('2d'), cel = l.celAt(app.frame), cv = cel.empty ? null : app.cels.get(cel); g.clearRect(0, 0, 80, 80); if (cv) { const s = Math.min(80 / cv.width, 80 / cv.height); g.drawImage(cv, (80 - cv.width * s) / 2, (80 - cv.height * s) / 2, cv.width * s, cv.height * s); } }
  }
  let tq; const lazy = () => { clearTimeout(tq); tq = setTimeout(drawThumbs, 120); };
  app.on('structure layer project', layers); app.on('cel frame', lazy);

  // ---- effects ----
  const box = el('div'); sec.fx.append(el('p', { class: 'tip' }, 'These move while the animation plays and are added to your video. They never change your drawings.'),
    el('div', { class: 'presets' }, FX_PRESETS.map(p => el('button', { type: 'button', class: 'line', onclick: () => app.usePreset(p.fx) }, p.name))), box);
  function fx() { if (app.project) box.replaceChildren(...FX_SLIDERS.map(([k, t, max]) => slider(t, { min: 0, max: max || 1, step: max ? 1 : .01, value: app.project.fx[k] || 0, fmt: max ? v => Math.round(v) + '°' : pct, oninput: v => app.setFx(k, v) }))); }
  app.on('fx project', fx);
  show();
  return { open, get current() { return isPhone() ? cur : tab; } };
}
