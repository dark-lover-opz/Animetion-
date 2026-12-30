// Brush engine. A stroke is laid down as many small stamps into a buffer the size of
// the drawing, then blended onto the layer, so opacity stays even where a line crosses itself.
import { makeCanvas, clamp, lerp, hash, noise1, emptyRect, growRect, rectIsEmpty, clipRect, hexToRgb, mixRgb } from './util.js';

// size: pixels on a 1080 canvas. press: how much pen pressure (or speed) changes size and flow.
export const BRUSHES = [
  { id: 'rough', name: 'Rough ink', kind: 'ink', size: 9, opacity: 1, press: .55, flowPress: 0, rough: .55, breaks: .24, taper: 1, texture: .18, steady: .35, hint: 'Broken, wobbly outline' },
  { id: 'pen', name: 'Clean pen', kind: 'ink', size: 7, opacity: 1, press: .75, flowPress: 0, rough: 0, breaks: 0, taper: 1.4, texture: 0, steady: .5, hint: 'Smooth line with thin ends' },
  { id: 'pencil', name: 'Pencil', kind: 'tip', tip: 'grain', size: 9, opacity: .9, press: .45, flowPress: .7, flow: .5, spacing: .16, taper: .5, texture: .62, steady: .25, spin: true, hint: 'Sketching and hatching' },
  { id: 'paint', name: 'Paint', kind: 'tip', tip: 'bristle', size: 70, opacity: .95, press: .3, flowPress: .5, flow: .42, spacing: .05, taper: .25, texture: .22, steady: .3, follow: true, hint: 'Streaky bristles' },
  { id: 'wash', name: 'Wash', kind: 'tip', tip: 'soft', size: 150, opacity: .6, press: .2, flowPress: .6, flow: .16, spacing: .09, taper: 0, texture: .42, steady: .2, hint: 'Soft colour with paper grain' },
  { id: 'air', name: 'Airbrush', kind: 'tip', tip: 'soft', size: 200, opacity: .8, press: 0, flowPress: .7, flow: .09, spacing: .08, taper: 0, texture: 0, steady: .2, hint: 'Smooth shading' },
  { id: 'speckle', name: 'Speckle', kind: 'spray', size: 170, opacity: 1, press: .2, flowPress: .6, flow: .5, spacing: .06, taper: 0, texture: 0, steady: .1, dot: 1.7, hint: 'Grainy spray of dots' },
  { id: 'marker', name: 'Flat marker', kind: 'tip', tip: 'flat', size: 46, opacity: .55, press: 0, flowPress: 0, flow: 1, spacing: .03, taper: 0, texture: .12, steady: .3, hint: 'See-through flat streaks' },
  { id: 'light', name: 'Light', kind: 'glow', size: 14, opacity: 1, press: .5, flowPress: 0, rough: .15, breaks: 0, taper: 1.2, texture: 0, steady: .35, hint: 'Bright core with a halo' },
  { id: 'smudge', name: 'Smudge', kind: 'smudge', size: 80, opacity: .7, press: .2, flowPress: .4, spacing: .07, steady: .1, hint: 'Pulls wet paint around' },
];
export const ERASERS = [
  { id: 'e-hard', name: 'Hard eraser', kind: 'ink', size: 40, opacity: 1, press: .4, flowPress: 0, rough: 0, breaks: 0, taper: 0, texture: 0, steady: .15, hint: 'Clean edge' },
  { id: 'e-soft', name: 'Soft eraser', kind: 'tip', tip: 'soft', size: 140, opacity: .8, press: .1, flowPress: .7, flow: .2, spacing: .08, taper: 0, texture: 0, steady: .15, hint: 'Fades paint out' },
  { id: 'e-speckle', name: 'Speckle eraser', kind: 'spray', size: 130, opacity: 1, press: .2, flowPress: .6, flow: .5, spacing: .06, taper: 0, texture: 0, steady: .1, dot: 1.9, hint: 'Adds light grain' },
];

// ---- brush tips ----
const tips = new Map();
function tipFor(kind, size, hex) {
  const px = clamp(2 ** Math.ceil(Math.log2(Math.max(4, size))), 8, 512);
  const key = kind + px + hex;
  let c = tips.get(key);
  if (c) { tips.delete(key); tips.set(key, c); return c; }
  c = makeCanvas(px, px);
  const g = c.ctx, r = px / 2, rgb = hexToRgb(hex), rgba = a => `rgba(${rgb},${a})`;
  if (kind === 'soft') {
    const gr = g.createRadialGradient(r, r, 0, r, r, r);
    for (let i = 0; i <= 12; i++) { const t = i / 12; gr.addColorStop(t, rgba((Math.exp(-4.2 * t * t) * (1 - t ** 4)).toFixed(4))); }
    g.fillStyle = gr; g.fillRect(0, 0, px, px);
  } else if (kind === 'grain') {
    const count = Math.min(1600, px * 14);
    for (let i = 0; i < count; i++) {
      const a = hash(i, 11) * 6.283, d = Math.pow(hash(i, 12), .62) * r * .96, s = Math.max(.7, px * (.02 + .05 * hash(i, 13)));
      g.fillStyle = rgba((.25 + .6 * hash(i, 14)).toFixed(2));
      g.fillRect(r + Math.cos(a) * d - s / 2, r + Math.sin(a) * d - s / 2, s, s);
    }
  } else if (kind === 'bristle') {
    // Hairs sit in a line across the stroke; small colour shifts per hair make streaks.
    const hairs = 34;
    for (let i = 0; i < hairs; i++) {
      const y = (i + .5) / hairs * 2 - 1, edge = Math.sqrt(1 - y * y * .92), a = hash(i, 21);
      const shift = (hash(i, 22) - .5) * .22, c2 = mixRgb(rgb, shift > 0 ? [255, 255, 255] : [0, 0, 0], Math.abs(shift));
      g.fillStyle = `rgba(${c2.map(Math.round)},${(edge * (.18 + .82 * a * a)).toFixed(3)})`;
      const h = r * (.05 + .07 * hash(i, 23)), w = r * (.10 + .16 * hash(i, 24));
      g.beginPath(); g.ellipse(r + (hash(i, 25) - .5) * r * .3, r + y * r * .95, w, h, 0, 0, 6.284); g.fill();
    }
  } else if (kind === 'flat') {
    g.translate(r, r); g.fillStyle = rgba(1); g.fillRect(-r * .16, -r * .92, r * .32, r * 1.84);
  }
  tips.set(key, c);
  if (tips.size > 40) tips.delete(tips.keys().next().value);
  return c;
}

// ---- paper grain, cut out of a stroke ----
const grains = new Map();
function grainPattern(ctx, amount) {
  const key = Math.round(amount * 50);
  let tile = grains.get(key);
  if (!tile) {
    const S = 256; tile = makeCanvas(S, S);
    const img = tile.ctx.createImageData(S, S);
    const val = (x, y, s, seed) => {
      const n = S / s, i = Math.floor(x / s), j = Math.floor(y / s), f = x / s - i, k = y / s - j;
      const u = f * f * (3 - 2 * f), v = k * k * (3 - 2 * k), h = (a, b) => hash(a % n, b % n, seed);
      return lerp(lerp(h(i, j), h(i + 1, j), u), lerp(h(i, j + 1), h(i + 1, j + 1), u), v);
    };
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) {
      const v = .5 * val(x, y, 2, 1) + .32 * val(x, y, 4, 2) + .18 * hash(x, y, 3);
      img.data[(y * S + x) * 4 + 3] = clamp((v - (.86 - amount * .62)) * 5.5, 0, .97) * 255;
    }
    tile.ctx.putImageData(img, 0, 0);
    grains.set(key, tile);
  }
  return ctx.createPattern(tile, 'repeat');
}

// Buffers shared by all strokes (one stroke happens at a time).
let raw, core, out, used = null;
function buffers(w, h) {
  if (!raw || raw.width !== w || raw.height !== h) { used = null; raw = makeCanvas(w, h); core = makeCanvas(w, h); out = makeCanvas(w, h); }
}

export class Stroke {
  // speedPress: no real pressure (mouse, finger), so slow = thick and fast = thin.
  constructor({ brush, color = '#000000', w, h, seed = (Math.random() * 1e9) | 0, speedPress = true }) {
    buffers(w, h);
    Object.assign(this, { b: brush, color, w, h, seed, speedPress });
    if (used) { const r = clipRect(used, w, h); if (r.w > 0 && r.h > 0) for (const c of [raw, core, out]) c.ctx.clearRect(r.x, r.y, r.w, r.h); } // only where the last stroke was
    this.buf = out;
    used = this.all = emptyRect(); this.dirty = emptyRect();
    this.pts = []; this.samples = []; this.dist = 0; this.carry = 0; this.done = 0;
    this.light = '#' + mixRgb(hexToRgb(color), [255, 255, 255], .82).map(v => Math.round(v).toString(16).padStart(2, '0')).join('');
  }

  add(x, y, p = .5, t = performance.now()) {
    const last = this.pts[this.pts.length - 1];
    if (!last) {
      const p0 = this.speedPress ? .55 : p;
      this.pts.push({ x, y, p: p0, t }); this.tip = { x, y }; this.goal = { x, y };
      this._emit({ x, y, p: p0, d: 0, a: 0 }); this._paint(); return;
    }
    this.goal = { x, y };
    const k = 1 - .9 * Math.sqrt(clamp(this.b.steady || 0, 0, 1)) * .95;
    const nx = lerp(last.x, x, k), ny = lerp(last.y, y, k);
    const step = Math.hypot(nx - last.x, ny - last.y);
    if (step < .35) return;
    let np = p;
    if (this.speedPress) {
      const speed = step / Math.max(1, t - last.t); // px per ms
      np = lerp(last.p, clamp(.85 - speed * .22 * (1080 / Math.max(this.w, this.h)), .22, .85), .25);
    } else np = lerp(last.p, p, .5);
    this._push(nx, ny, np, t);
    this._paint();
  }
  _push(x, y, p, t) {
    const P = this.pts, a = P[P.length - 1];
    P.push({ x, y, p, t });
    if (P.length === 2) this._curve(a, a, { x: (a.x + x) / 2, y: (a.y + y) / 2, p: (a.p + p) / 2 });
    else {
      const z = P[P.length - 3];
      this._curve({ x: (z.x + a.x) / 2, y: (z.y + a.y) / 2, p: (z.p + a.p) / 2 }, a, { x: (a.x + x) / 2, y: (a.y + y) / 2, p: (a.p + p) / 2 });
    }
  }
  _curve(A, C, B) {
    const len = Math.hypot(C.x - A.x, C.y - A.y) + Math.hypot(B.x - C.x, B.y - C.y);
    const n = Math.max(2, Math.ceil(len / 1.5));
    let px = A.x, py = A.y;
    for (let i = 1; i <= n; i++) {
      const t = i / n, u = 1 - t;
      const x = u * u * A.x + 2 * u * t * C.x + t * t * B.x, y = u * u * A.y + 2 * u * t * C.y + t * t * B.y, p = u * u * A.p + 2 * u * t * C.p + t * t * B.p;
      const seg = Math.hypot(x - px, y - py);
      if (!seg) continue;
      const gap = this._gap(p), ang = Math.atan2(y - py, x - px);
      let at = gap - this.carry;
      while (at <= seg) {
        const f = at / seg;
        this._emit({ x: px + (x - px) * f, y: py + (y - py) * f, p, d: this.dist + at, a: ang });
        at += gap;
      }
      this.carry = seg - (at - gap); this.dist += seg; px = x; py = y;
    }
  }
  _gap(p) {
    const b = this.b, s = this._size(p);
    if (b.kind === 'ink' || b.kind === 'glow') return Math.max(.5, s * .09);
    return Math.max(.8, s * (b.spacing || .08));
  }
  _size(p) { return this.b.size * (1 - this.b.press + this.b.press * Math.min(1.25, p * 1.55)); }
  _emit(s) { this.samples.push(s); }

  _paint(end = 0) {
    const list = this.samples, from = this.done;
    if (from >= list.length) return;
    const b = this.b;
    if (b.kind === 'ink') this._ink(raw.ctx, this.color, from, end, 1);
    else if (b.kind === 'glow') { this._tips(raw.ctx, 'soft', from, end, 6.5, .035); this._ink(core.ctx, this.light, from, end, .8); }
    else if (b.kind === 'spray') this._spray(raw.ctx, from, end);
    else this._tips(raw.ctx, b.tip, from, end, 1, b.flow);
    this.done = list.length;
    this._derive();
  }
  // How thick the line is along its length: thin at the start and end.
  _taper(s, end) {
    const b = this.b; if (!b.taper) return 1;
    const L = Math.max(4, b.size * 3.2 * b.taper), min = b.kind === 'tip' ? .35 : .12;
    let k = clamp(min + (1 - min) * Math.sqrt(s.d / L), 0, 1);
    if (end) { const Le = Math.min(L * 1.5, end * .5); k = Math.min(k, clamp(min + (1 - min) * Math.sqrt(Math.max(0, end - s.d) / Math.max(1, Le)), 0, 1)); }
    return k;
  }
  _mark(x, y, r) { growRect(this.dirty, x, y, r + 2); growRect(this.all, x, y, r + 2); }
  _ink(g, color, from, end, scale) {
    const b = this.b, S = this.samples, short = end && end < b.size * .6;
    g.fillStyle = color; g.beginPath();
    for (let i = from; i < S.length; i++) {
      const s = S[i];
      let r = this._size(s.p) / 2 * scale * (short ? 1 : this._taper(s, end)), x = s.x, y = s.y;
      if (b.rough) {
        const u = s.d / Math.max(2, b.size);
        r *= 1 + b.rough * ((noise1(u * .9, this.seed) - .5) * .8 + (noise1(u * 2.4, this.seed + 1) - .5) * .4);
        const j = (noise1(u * .8, this.seed + 2) - .5) * b.rough * b.size * .5;
        x += -Math.sin(s.a) * j; y += Math.cos(s.a) * j;
      }
      if (b.breaks && !short) {
        // Every so often the pen lifts off the paper for a moment.
        const L = b.size * 11, cell = Math.floor(s.d / L);
        if (hash(cell, this.seed + 3) < b.breaks * 1.7) {
          const mid = (cell + .5 + (hash(cell, this.seed + 4) - .5) * .5) * L, half = b.size * (.35 + 1.1 * hash(cell, this.seed + 5)) * (.6 + b.breaks);
          r *= clamp((Math.abs(s.d - mid) - half) / (b.size * .55), 0, 1);
        }
      }
      if (r < .22) continue;
      g.moveTo(x + r, y); g.arc(x, y, r, 0, 6.2832);
      this._mark(x, y, r);
    }
    g.fill();
  }
  _tips(g, tipKind, from, end, scale, flow) {
    const b = this.b, S = this.samples, tip = tipFor(tipKind, b.size * scale, this.color);
    for (let i = from; i < S.length; i++) {
      const s = S[i], d = this._size(s.p) * scale * (b.kind === 'glow' ? 1 : this._taper(s, end));
      if (d < .5) continue;
      const a = flow * (1 - b.flowPress + b.flowPress * clamp(s.p * 1.6, 0, 1.2));
      let rot = b.follow ? s.a : b.tip === 'flat' ? -.7 : b.spin ? hash(i, this.seed) * 6.283 : 0;
      const c = Math.cos(rot) * d / tip.width, n = Math.sin(rot) * d / tip.width;
      g.globalAlpha = clamp(a, 0, 1);
      g.setTransform(c, n, -n, c, s.x, s.y);
      g.drawImage(tip, -tip.width / 2, -tip.width / 2);
      this._mark(s.x, s.y, d * .72);
    }
    g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1;
  }
  _spray(g, from, end) {
    const b = this.b, S = this.samples;
    g.fillStyle = this.color; g.beginPath();
    for (let i = from; i < S.length; i++) {
      const s = S[i], R = this._size(s.p) / 2;
      const n = Math.min(140, Math.max(2, Math.round(R * R * .011 * b.flow * (1 - b.flowPress + b.flowPress * s.p * 1.6))));
      for (let k = 0; k < n; k++) {
        const u = hash(i, this.seed, k * 3 + 1), a = hash(i, this.seed, k * 3 + 2) * 6.2832;
        const rad = R * Math.min(1.25, Math.sqrt(-Math.log(1 - u * .985)) * .52);
        const q = b.dot * (.45 + .9 * hash(i, this.seed, k * 3 + 3));
        g.rect(s.x + Math.cos(a) * rad, s.y + Math.sin(a) * rad, q, q);
      }
      this._mark(s.x, s.y, R * 1.25 + 3);
    }
    g.fill();
  }
  // Finished look of the changed area: halo, core and paper grain together.
  _derive() {
    if (rectIsEmpty(this.dirty)) return;
    const r = clipRect(this.dirty, this.w, this.h), g = out.ctx, b = this.b;
    if (r.w <= 0 || r.h <= 0) return;
    g.clearRect(r.x, r.y, r.w, r.h);
    g.drawImage(raw, r.x, r.y, r.w, r.h, r.x, r.y, r.w, r.h);
    if (b.kind === 'glow') g.drawImage(core, r.x, r.y, r.w, r.h, r.x, r.y, r.w, r.h);
    if (b.texture > .01) {
      g.globalCompositeOperation = 'destination-out';
      g.fillStyle = grainPattern(g, b.texture);
      g.fillRect(r.x, r.y, r.w, r.h);
      g.globalCompositeOperation = 'source-over';
    }
  }
  takeDirty() { const r = clipRect(this.dirty, this.w, this.h); this.dirty = emptyRect(); return r; }
  finish() {
    const P = this.pts, last = P[P.length - 1];
    if (this.goal && last && P.length > 1) { // catch up with the finger, then close the curve
      if (Math.hypot(this.goal.x - last.x, this.goal.y - last.y) > .5) this._push(this.goal.x, this.goal.y, last.p, last.t);
      const e = P[P.length - 1], z = P[P.length - 2];
      this._curve({ x: (z.x + e.x) / 2, y: (z.y + e.y) / 2, p: (z.p + e.p) / 2 }, e, e);
    }
    // A tap: press several times on the spot, or soft brushes would hardly show.
    if (this.b.kind === 'tip' && this.b.flow <= .5 && this.dist < this.b.size * .15) for (let i = 0; i < 8; i++) this._emit({ ...this.samples[0], d: this.dist });
    if (this.b.taper || this.b.breaks) { // redraw once with a thin end
      const r = clipRect(this.all, this.w, this.h);
      if (r.w > 0 && r.h > 0) for (const c of [raw, core, out]) c.ctx.clearRect(r.x, r.y, r.w, r.h);
      this.dirty = { x0: r.x, y0: r.y, x1: r.x + r.w, y1: r.y + r.h };
      this.done = 0;
      this._paint(Math.max(.01, this.dist));
    } else this._paint();
    return clipRect(this.all, this.w, this.h);
  }
}

// Smudge works straight on the picture: pick paint up, put it down a step further on.
export class Smudge {
  constructor({ brush, target, speedPress = true }) {
    Object.assign(this, { b: brush, g: target.ctx, t: target, speedPress });
    this.s = Math.max(6, Math.round(brush.size));
    this.load = makeCanvas(this.s, this.s); this.mask = tipFor('soft', this.s, '#000000');
    this.all = emptyRect(); this.dirty = emptyRect();
  }
  add(x, y, p = .5) {
    if (!this.last) { this.last = { x, y }; return; }
    const gap = Math.max(1, this.s * this.b.spacing), d = Math.hypot(x - this.last.x, y - this.last.y);
    if (d < gap) return;
    const n = Math.floor(d / gap), ux = (x - this.last.x) / d * gap, uy = (y - this.last.y) / d * gap, s = this.s, L = this.load.ctx;
    const k = clamp(this.b.opacity * (this.speedPress ? .95 : .4 + p), 0, .98);
    for (let i = 0; i < n; i++) {
      const ax = this.last.x, ay = this.last.y, bx = ax + ux, by = ay + uy;
      L.globalCompositeOperation = 'copy';
      L.drawImage(this.t, ax - s / 2, ay - s / 2, s, s, 0, 0, s, s);
      L.globalCompositeOperation = 'destination-in';
      L.drawImage(this.mask, 0, 0, s, s);
      this.g.globalAlpha = k;
      this.g.drawImage(this.load, bx - s / 2, by - s / 2);
      for (const r of [this.dirty, this.all]) growRect(r, bx, by, s / 2 + 1);
      this.last = { x: bx, y: by };
    }
    this.g.globalAlpha = 1;
  }
  takeDirty() { const r = clipRect(this.dirty, this.t.width, this.t.height); this.dirty = emptyRect(); return r; }
  finish() { return clipRect(this.all, this.t.width, this.t.height); }
}
