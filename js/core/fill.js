// Bucket fill that can close gaps in broken lines.
import { clamp } from './util.js';

function attempt(open, w, h, sx, sy, gap) {
  const N = w * h;
  let area = open;
  if (gap > 0) { // shrink the open area away from lines, so narrow gaps shut
    const d = new Int16Array(N), lim = Math.round(gap * 3), far = lim + 9;
    for (let y = 0, i = 0; y < h; y++) for (let x = 0; x < w; x++, i++) {
      if (!open[i]) continue;
      let v = far;
      if (x) v = Math.min(v, d[i - 1] + 3);
      if (y) { v = Math.min(v, d[i - w] + 3); if (x) v = Math.min(v, d[i - w - 1] + 4); if (x < w - 1) v = Math.min(v, d[i - w + 1] + 4); }
      d[i] = v;
    }
    for (let y = h - 1, i = N - 1; y >= 0; y--) for (let x = w - 1; x >= 0; x--, i--) {
      let v = d[i]; if (!v) continue;
      if (x < w - 1) v = Math.min(v, d[i + 1] + 3);
      if (y < h - 1) { v = Math.min(v, d[i + w] + 3); if (x < w - 1) v = Math.min(v, d[i + w + 1] + 4); if (x) v = Math.min(v, d[i + w - 1] + 4); }
      d[i] = v;
    }
    area = new Uint8Array(N);
    for (let i = 0; i < N; i++) area[i] = d[i] > lim ? 1 : 0;
  }
  let seed = sy * w + sx;
  if (!area[seed]) { // tapped close to a line: look around for the nearest roomy spot
    let best = -1, bd = 1e9; const R = Math.ceil(gap) + 4;
    for (let y = Math.max(0, sy - R); y <= Math.min(h - 1, sy + R); y++) for (let x = Math.max(0, sx - R); x <= Math.min(w - 1, sx + R); x++) {
      const q = (x - sx) ** 2 + (y - sy) ** 2;
      if (area[y * w + x] && q < bd) { bd = q; best = y * w + x; }
    }
    if (best < 0) return null;
    seed = best;
  }
  const mask = new Uint8Array(N), stack = [seed];
  while (stack.length) { // scanline flood
    const i = stack.pop(); if (mask[i]) continue;
    const y = (i / w) | 0, row = y * w; let l = i, r = i;
    while (l > row && area[l - 1] && !mask[l - 1]) l--;
    while (r < row + w - 1 && area[r + 1] && !mask[r + 1]) r++;
    for (let k = l; k <= r; k++) {
      mask[k] = 1;
      if (y && area[k - w] && !mask[k - w] && (k === l || !area[k - w - 1] || mask[k - w - 1])) stack.push(k - w);
      if (y < h - 1 && area[k + w] && !mask[k + w] && (k === l || !area[k + w - 1] || mask[k + w - 1])) stack.push(k + w);
    }
  }
  if (gap > 0) spread(mask, area, open, w, h, Math.ceil(gap * 3) + 4);
  return mask;
}
// Give the strip beside the lines back. The filled area and everything outside it spread at the
// same speed, so at a gap in the line they meet in the middle instead of leaking through.
function spread(mask, area, open, w, h, steps) {
  const N = mask.length, own = new Uint8Array(N); let edge = [];
  for (let i = 0; i < N; i++) if (area[i]) own[i] = mask[i] ? 1 : 2;
  for (let i = 0; i < N; i++) if (own[i]) {
    const x = i % w;
    if ((x && !own[i - 1]) || (x < w - 1 && !own[i + 1]) || (i >= w && !own[i - w]) || (i < N - w && !own[i + w])) edge.push(i);
  }
  for (let s = 0; s < steps && edge.length; s++) {
    const next = [];
    for (const i of edge) {
      const x = i % w, o = own[i], put = j => { if (!own[j] && open[j]) { own[j] = o; next.push(j); } };
      if (x) put(i - 1); if (x < w - 1) put(i + 1); if (i >= w) put(i - w); if (i < N - w) put(i + w);
    }
    edge = next;
  }
  for (let i = 0; i < N; i++) mask[i] = own[i] === 1 ? 1 : 0;
}
function grow(mask, w, h, steps) {
  let edge = [];
  for (let i = 0; i < mask.length; i++) if (mask[i]) {
    const x = i % w;
    if ((x && !mask[i - 1]) || (x < w - 1 && !mask[i + 1]) || (i >= w && !mask[i - w]) || (i < mask.length - w && !mask[i + w])) edge.push(i);
  }
  for (let s = 0; s < steps && edge.length; s++) {
    const next = [];
    const put = i => { if (!mask[i]) { mask[i] = 1; next.push(i); } };
    for (const i of edge) {
      const x = i % w, l = x > 0, r = x < w - 1, u = i >= w, d = i < mask.length - w;
      if (l) put(i - 1); if (r) put(i + 1); if (u) put(i - w); if (d) put(i + w);
      if (s % 2) { if (l && u) put(i - w - 1); if (r && u) put(i - w + 1); if (l && d) put(i + w - 1); if (r && d) put(i + w + 1); }
    }
    edge = next;
  }
}
export function fillMask(img, sx, sy, { tolerance = 40, gap = 0, expand = 2 } = {}) {
  const { width: w, height: h, data: D } = img;
  sx = clamp(Math.floor(sx), 0, w - 1); sy = clamp(Math.floor(sy), 0, h - 1);
  const o = (sy * w + sx) * 4, a0 = D[o + 3], r0 = D[o] * a0 / 255, g0 = D[o + 1] * a0 / 255, b0 = D[o + 2] * a0 / 255;
  const open = new Uint8Array(w * h);
  for (let i = 0, j = 0; i < open.length; i++, j += 4) {
    const a = D[j + 3], k = a / 255;
    open[i] = Math.abs(a - a0) <= tolerance && Math.abs(D[j] * k - r0) <= tolerance && Math.abs(D[j + 1] * k - g0) <= tolerance && Math.abs(D[j + 2] * k - b0) <= tolerance ? 1 : 0;
  }
  let mask = null, g = gap;
  while (!(mask = attempt(open, w, h, sx, sy, g)) && g > .5) g = g > 1.5 ? g / 2 : 0;
  if (!mask) return null;
  if (expand > 0) grow(mask, w, h, Math.round(expand));
  let x0 = w, y0 = h, x1 = -1, y1 = -1;
  for (let i = 0; i < mask.length; i++) if (mask[i]) { const x = i % w, y = (i / w) | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
  return { mask, x: x0, y: y0, w: x1 - x0 + 1, h: y1 - y0 + 1 };
}
