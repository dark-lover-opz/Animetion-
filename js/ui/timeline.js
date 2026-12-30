// Transport buttons and the timing sheet. As on a paper timing sheet: a number starts a
// drawing, a line means it is held, and x is an empty drawing.
import { el, btn, icon, esc } from './icons.js';

export function timeline(app, root) {
  const play = btn('play', 'Play (P)', () => app.toggle(), { class: 'ib play' });
  const count = el('span', { class: 'count' }), holdN = el('b'), minus = btn('minus', 'Hold this drawing one frame less', () => app.hold(-1)), plus = btn('plus', 'Hold this drawing one frame longer', () => app.hold(1));
  const onion = btn('onion', 'Onion skin: see the drawing before (O)', () => app.setOnion({ on: !app.onion.on }));
  const loop = btn('loop', 'Repeat', () => { app.loop = !app.loop; loop.setAttribute('aria-pressed', app.loop); });
  loop.setAttribute('aria-pressed', app.loop);
  const fps = el('select', { 'aria-label': 'Frames per second', title: 'Frames per second', onchange: () => app.edit(p => { p.fps = +fps.value; }) }, [6, 8, 10, 12, 15, 24, 30].map(n => el('option', { value: n }, n + ' fps')));
  const mic = btn('mic', 'Voice line: type it and a voice says it (T)', () => app.emit('voice'));
  const more = btn('more', 'More frame tools', () => app.emit('framemenu'));
  const bar = el('div', { id: 'transport' },
    btn('prev', 'Previous drawing (,)', () => app.stepDrawing(-1)), play, btn('next', 'Next drawing (.)', () => app.stepDrawing(1)), count,
    el('button', { type: 'button', class: 'go', title: 'New drawing (N)', onclick: () => app.newDrawing(), html: icon('plus') + 'Frame' }),
    btn('copy', 'Repeat this drawing in a new frame (D)', () => app.newDrawing(true)), btn('trash', 'Delete this drawing', () => app.deleteDrawing()), mic,
    el('span', { class: 'sep' }), el('span', { class: 'hold' }, 'Hold', minus, holdN, plus), el('span', { class: 'sep' }), onion, loop, fps, more);
  const inner = el('div', { class: 'in' }), sheet = el('div', { id: 'sheet' }, inner);
  root.append(bar, sheet);
  const head = el('div', { id: 'playhead' }), tab = el('div', { class: 'nowtab' });
  let cw = 26, cels = [];

  function build() {
    const p = app.project; if (!p) return;
    cw = parseFloat(getComputedStyle(root).getPropertyValue('--cell')) || 26;
    const n = p.frames, W = n * cw, half = Math.max(2, Math.round(p.fps / 2)), at = sheet.scrollLeft;
    sheet.style.setProperty('--fps', p.fps); fps.value = p.fps;
    if (!fps.value) { fps.append(el('option', { value: p.fps }, p.fps + ' fps')); fps.value = p.fps; }
    let marks = ''; for (let f = 0; f < n; f++) if (f % p.fps === 0) marks += `<span class="s" style="left:${f * cw}px">${f ? f / p.fps + 's' : 1}</span>`; else if ((f + 1) % half === 0 || p.fps <= 12) marks += `<span style="left:${f * cw}px">${f + 1}</span>`;
    const ruler = el('div', { class: 'r ruler' }, el('div', { class: 'n' }, el('span', { style: 'padding-left:8px' }, 'Frame')), el('div', { class: 'track', style: `width:${W}px`, html: marks }));
    ruler.lastChild.append(tab); ruler.lastChild.dataset.scrub = 1;
    const rows = [...p.layers].reverse().map(l => {
      let k = 0; const h = l.cels.map((c, i) => { const len = l.endOf(i, n) - c.start; if (!c.empty) k++; return `<div class="cel${c.empty ? ' x' : ''}${len === 1 ? ' one' : ''}" data-id="${c.id}" style="left:${c.start * cw + 1}px;width:${len * cw - 2}px"><i>${c.empty ? '×' : k}</i></div>`; }).join('');
      return el('div', { class: 'r' + (l.visible ? '' : ' off'), 'data-layer': l.id },
        el('div', { class: 'n' }, el('button', { type: 'button', class: 't', title: l.name, onclick: () => app.setLayer(l.id) }, l.name),
          el('button', { type: 'button', class: 'v', 'aria-label': (l.visible ? 'Hide ' : 'Show ') + l.name, html: icon(l.visible ? 'eye' : 'eyeoff'), onclick: () => app.setLayerProp(l, 'visible', !l.visible) })),
        el('div', { class: 'track', style: `width:${W}px`, html: h }));
    });
    const extra = [];
    if (app.audio.peaks) {
      const c = el('canvas', { class: 'wave' }), P = app.audio.peaks; c.width = Math.min(8000, W); c.height = 26; const g = c.getContext('2d'); g.fillStyle = '#5f9a78';
      for (let x = 0; x < c.width; x += 2) { const v = P[Math.floor(x / c.width * n / p.fps * 50)] || 0; g.fillRect(x, 13 - v * 12, 1.4, Math.max(1, v * 24)); }
      c.style.width = W + 'px';
      extra.push(el('div', { class: 'r' }, el('div', { class: 'n' }, el('span', { style: 'padding-left:8px' }, 'Sound')), el('div', { class: 'track', style: `width:${W}px` }, c)));
    }
    // One row for each person who speaks.
    for (const who of new Set(p.voices.map(v => v.who))) {
      const tr = el('div', { class: 'track', style: `width:${W}px` });
      for (const v of p.voices.filter(x => x.who === who)) tr.append(el('button', { type: 'button', class: 'say', title: `${who}: ${v.text}`, style: `left:${v.start * cw + 1}px;width:${Math.max(cw, Math.min(n - v.start, v.dur * p.fps) * cw) - 2}px`, onclick: e => { e.stopPropagation(); app.emit('voice', v); } }, v.text));
      extra.push(el('div', { class: 'r' }, el('div', { class: 'n' }, el('span', { class: 'who', title: who }, who)), tr));
    }
    inner.replaceChildren(ruler, ...rows, ...extra, head);
    cels = [...inner.querySelectorAll('.cel')]; sheet.scrollLeft = at;
    mark();
  }
  function headAt() {
    head.style.transform = tab.style.transform = `translateX(${app.frame * cw}px)`; tab.textContent = app.frame + 1;
    count.textContent = `${app.frame + 1} of ${app.project.frames}`;
    const x = app.frame * cw, nameW = parseFloat(getComputedStyle(root).getPropertyValue('--name')) || 92, view = sheet.clientWidth - nameW;
    if (x < sheet.scrollLeft || x + cw > sheet.scrollLeft + view) sheet.scrollLeft = app.playing ? x - cw : x - view / 2;
  }
  function mark() {
    if (!app.project) return; headAt();
    const l = app.layer, i = l.indexAt(app.frame), id = l.cels[i].id;
    for (const c of cels) c.classList.toggle('now', c.dataset.id === id);
    for (const r of inner.querySelectorAll('[data-layer]')) r.classList.toggle('on', r.dataset.layer === l.id);
    const t = l.still ? app.project.layers.findLast(x => !x.still) || l : l, j = t.indexAt(app.frame), len = t.endOf(j, app.project.frames) - t.cels[j].start;
    holdN.textContent = len; minus.disabled = len <= 1;
  }
  // Tap a square to go there; drag along the ruler to scrub.
  let scrub = false;
  const at = (e, tr) => Math.max(0, Math.min(app.project.frames - 1, Math.floor((e.clientX - tr.getBoundingClientRect().left) / cw)));
  sheet.addEventListener('pointerdown', e => { const tr = e.target.closest('.track'); if (tr?.dataset.scrub) { scrub = tr; tr.setPointerCapture(e.pointerId); app.setFrame(at(e, tr)); e.preventDefault(); } });
  sheet.addEventListener('pointermove', e => { if (scrub) { const f = at(e, scrub); if (f !== app.frame) app.setFrame(f); } });
  addEventListener('pointerup', () => { scrub = false; });
  sheet.addEventListener('click', e => { const tr = e.target.closest('.track'), r = tr?.closest('[data-layer]'); if (r) { app.setLayer(r.dataset.layer); app.setFrame(at(e, tr)); } });

  app.on('project structure audio', build); app.on('frame layer', mark); app.on('playhead', headAt);
  app.on('cel', cel => { const l = app.project.layers.find(x => x.cels.includes(cel)); const d = cels.find(c => c.dataset.id === cel.id); if (l && d && d.classList.contains('x') !== cel.empty) build(); });
  app.on('play', () => { play.innerHTML = icon(app.playing ? 'pause' : 'play'); const s = app.playing ? 'Pause (P)' : 'Play (P)'; play.title = s; play.setAttribute('aria-label', s); });
  const on = () => onion.setAttribute('aria-pressed', app.onion.on); app.on('onion', on); on();
}
