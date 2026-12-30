// Small shared helpers.
export const clamp = (v, a, b) => (v < a ? a : v > b ? b : v);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, v) => { const t = clamp((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
let n = 0;
export const uid = () => Date.now().toString(36) + (n++).toString(36) + Math.random().toString(36).slice(2, 6);

export function makeCanvas(w, h, opts) {
  const c = document.createElement('canvas');
  c.width = Math.max(1, Math.round(w));
  c.height = Math.max(1, Math.round(h));
  c.ctx = c.getContext('2d', opts);
  return c;
}
export function freeCanvas(c) { if (c) { c.width = 1; c.height = 1; } }
export const toBlob = (canvas, type = 'image/png', q) =>
  new Promise((ok, no) => canvas.toBlob(b => (b ? ok(b) : no(new Error('The picture could not be saved'))), type, q));

// Repeatable random number from integers: the same stroke always draws the same way.
export function hash(a, b = 0, c = 0) {
  let h = 0x9e3779b1;
  h = Math.imul(h ^ (a | 0), 0x85ebca6b); h ^= h >>> 13;
  h = Math.imul(h ^ (b | 0), 0xc2b2ae35); h ^= h >>> 16;
  h = Math.imul(h ^ (c | 0), 0x27d4eb2f); h ^= h >>> 15;
  h = Math.imul(h, 0x85ebca6b); h ^= h >>> 13;
  return (h >>> 0) / 4294967296;
}
export function noise1(x, seed) {
  const i = Math.floor(x), f = x - i, t = f * f * (3 - 2 * f);
  return lerp(hash(i, seed), hash(i + 1, seed), t);
}

export class Emitter {
  constructor() { this._l = {}; }
  on(ev, fn) { for (const e of ev.split(' ')) (this._l[e] ||= []).push(fn); return this; }
  emit(ev, data) { for (const fn of this._l[ev] || []) fn(data); }
}

// Rectangles as {x0,y0,x1,y1}
export const emptyRect = () => ({ x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity });
export const rectIsEmpty = r => !r || r.x1 <= r.x0 || r.y1 <= r.y0;
export function growRect(r, x, y, pad) {
  if (x - pad < r.x0) r.x0 = x - pad;
  if (y - pad < r.y0) r.y0 = y - pad;
  if (x + pad > r.x1) r.x1 = x + pad;
  if (y + pad > r.y1) r.y1 = y + pad;
}
export function clipRect(r, w, h) {
  const x = clamp(Math.floor(r.x0) - 2, 0, w), y = clamp(Math.floor(r.y0) - 2, 0, h);
  const X = clamp(Math.ceil(r.x1) + 2, 0, w), Y = clamp(Math.ceil(r.y1) + 2, 0, h);
  return { x, y, w: X - x, h: Y - y };
}

// Colour
export function hexToRgb(hex) {
  let h = String(hex).replace('#', '');
  if (h.length === 3) h = [...h].map(c => c + c).join('');
  const v = parseInt(h, 16) || 0;
  return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
}
export const rgbToHex = (r, g, b) => '#' + [r, g, b].map(v => clamp(Math.round(v), 0, 255).toString(16).padStart(2, '0')).join('');
export function rgbToHsv(r, g, b) {
  r /= 255; g /= 255; b /= 255;
  const M = Math.max(r, g, b), m = Math.min(r, g, b), d = M - m;
  let h = 0;
  if (d) h = M === r ? ((g - b) / d + 6) % 6 : M === g ? (b - r) / d + 2 : (r - g) / d + 4;
  return [h * 60, M ? d / M : 0, M];
}
export function hsvToRgb(h, s, v) {
  const f = k => { const q = (k + h / 60) % 6; return 255 * (v - v * s * Math.max(0, Math.min(q, 4 - q, 1))); };
  return [f(5), f(3), f(1)];
}
export const mixRgb = (a, b, t) => a.map((v, i) => lerp(v, b[i], t));

export const store = {
  get(k, d) { try { const v = localStorage.getItem('animetion.' + k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem('animetion.' + k, JSON.stringify(v)); } catch { /* private mode */ } },
};
export const isPhone = () => matchMedia('(max-width: 900px)').matches;
