// The water drop sample, drawn mark by mark with the studio's own brushes.
import { hash } from './core/util.js';

const TAU = Math.PI * 2;
export function waterDrop(studio) {
  const N = 16, W = 720, C = [352, 372];
  return studio.make({
    name: 'Water drop', w: W, h: W, fps: 8, paper: '#2f7fe6',
    layers: [['Water', { still: true, wobble: .25 }], ['Glints', { blend: 'screen', opacity: .8 }], ['Drop colour', {}], ['Lines', {}]],
    fx: { glow: .3, leaks: .5, leakHue: 192, swirls: .8, dust: .35, grain: .26, vignette: .3, shake: .22 },
  }, async pen => {
    // ---- painted water, one drawing for the whole loop ----
    pen.on('Water');
    const sweep = (x, y, len, a, bend, p = .6) => Array.from({ length: 22 }, (_, i) => { const t = i / 21 - .5; return [x + Math.cos(a) * t * len - Math.sin(a) * bend * (t * t - .1) * 4, y + Math.sin(a) * t * len + Math.cos(a) * bend * (t * t - .1) * 4, p]; });
    const seas = [['#1f5ee0', 0, 560], ['#1c49c9', 0, 690], ['#2f86ea', 720, 420], ['#55bdf3', 640, 90], ['#86e0fa', 700, 40], ['#2a72e6', 70, 330], ['#2358d8', 420, 640]];
    seas.forEach(([c, x, y], i) => { for (let k = 0; k < 3; k++) pen.stroke(sweep(x + (hash(i, k, 1) - .5) * 260, y + (hash(i, k, 2) - .5) * 180, 620, -.5 + hash(i, k, 3) * .5, 40), { brush: 'wash', color: c, size: 260, opacity: .75 }); });
    for (let i = 0; i < 20; i++) pen.stroke(sweep(hash(i, 5) * W, hash(i, 6) * W, 240 + 220 * hash(i, 7), -.62 + hash(i, 8) * .3, 26), { brush: 'paint', color: ['#63c3f5', '#2f86ea', '#1b52d0', '#7fdcfa'][i % 4], size: 50 + 50 * hash(i, 9), opacity: .34 });
    pen.stroke([[700, 20], [610, 80], [560, 40]], { brush: 'air', color: '#c9f8ff', size: 420, opacity: .8 });
    pen.stroke([[20, 700], [160, 690], [60, 600]], { brush: 'air', color: '#152c9a', size: 460, opacity: .75 });

    // ---- the drop, drawn again for every frame ----
    for (let f = 0; f < N; f++) {
      const t = f / N * TAU, sq = 1 + .05 * Math.sin(t * 2), tilt = .42 + .10 * Math.sin(t), dy = 10 * Math.sin(t + .8), cx = C[0] + 6 * Math.cos(t), cy = C[1] + dy;
      const at = (x, y) => { const X = x / sq, Y = y * sq, c = Math.cos(tilt), s = Math.sin(tilt); return [cx + X * c - Y * s, cy + X * s + Y * c]; };
      // u goes round the drop once, starting at the tip
      const R = 158, edge = (u, k = 1) => { const a = u * TAU, side = Math.pow(Math.abs(Math.sin(a / 2)), 1.12), sway = Math.sin(a * 2 + t) * 2.2; return at((R * .84 * Math.sin(a) * side + sway) * k, (-R * 1.14 * Math.cos(a) + 14) * k); };
      const arc = (a, b, k = 1, n = 40, p = .55) => Array.from({ length: n + 1 }, (_, i) => { const u = i / n; return [...edge(a + (b - a) * u, k), typeof p === 'function' ? p(u) : p]; });

      pen.on('Drop colour', f);
      pen.shape(arc(0, .995, .985, 70), '#7fa6d8');
      const inP = { inside: true };
      pen.stroke([at(-70, 70), at(-10, 120), at(60, 90)], { brush: 'wash', color: '#1f3fae', size: 190, opacity: 1, ...inP });
      pen.stroke([at(-60, 40), at(-70, 95), at(-20, 140), at(50, 135)], { brush: 'air', color: '#15236b', size: 130, opacity: .95, ...inP });
      // a small sunset is mirrored in the drop: dark water, a red band, warm light
      pen.stroke([at(-104, 36), at(-20, 52), at(80, 40)], { brush: 'wash', color: '#3a2f86', size: 90, opacity: 1, ...inP });
      pen.stroke([at(-78, 22), at(-10, 34), at(84, 20)], { brush: 'paint', color: '#8c3f6d', size: 34, opacity: .9, ...inP });
      pen.stroke([at(-50, 6), at(16, 16), at(88, 2)], { brush: 'paint', color: '#d8694f', size: 24, opacity: .85, ...inP });
      pen.stroke([at(6, -4), at(40, 0), at(84, -14)], { brush: 'paint', color: '#ffc58c', size: 15, opacity: .9, ...inP });
      pen.stroke([at(-66, 82), at(-20, 104), at(40, 98)], { brush: 'paint', color: '#2f6fe8', size: 38, opacity: .9, ...inP });
      pen.stroke([at(-8, -120), at(-14, -76), at(-26, -40)], { brush: 'wash', color: '#eef6fb', size: 110, opacity: 1, ...inP });
      pen.stroke([at(-6, -96), at(-14, -52)], { brush: 'speckle', color: '#ffffff', size: 120, opacity: .9, ...inP });
      pen.stroke([at(-50, 20), at(10, 8), at(70, 30)], { brush: 'speckle', color: '#1d2766', size: 90, opacity: .5, ...inP });
      pen.stroke(arc(.16, .42, .93, 26, u => .35 + .5 * Math.sin(u * 3.14)), { brush: 'paint', color: '#ffd9b0', size: 26, opacity: .95, ...inP });
      pen.stroke(arc(.60, .80, .92, 20, u => .3 + .4 * Math.sin(u * 3.14)), { brush: 'paint', color: '#c4f1ff', size: 20, opacity: .95, ...inP });
      pen.stroke([at(-24, 118), at(8, 132), at(38, 120)], { brush: 'air', color: '#57c6ff', size: 64, opacity: .9, ...inP });

      pen.on('Lines', f);
      const ink = '#0d1636';
      pen.stroke(arc(.02, .53, 1, 46, u => .42 + .3 * Math.sin(u * 5 + f)), { color: ink, size: 6.4, seed: 100 + f });
      pen.stroke(arc(.50, 1.0, 1, 46, u => .5 + .25 * Math.cos(u * 4 + f)), { color: ink, size: 6.4, seed: 300 + f });
      const ring = (x, y, a, b, r, s, o = {}) => pen.stroke(Array.from({ length: 23 }, (_, i) => { const q = i / 21 * TAU + s; return [x + Math.cos(q) * a * Math.cos(r) - Math.sin(q) * b * Math.sin(r), y + Math.cos(q) * a * Math.sin(r) + Math.sin(q) * b * Math.cos(r), .5]; }), { seed: 500 + f * 7 + s * 10 | 0, breaks: .2, ...o });
      const h = at(-14, -84); ring(h[0], h[1], 21, 13, tilt - .35, f, { color: '#ffffff', size: 4.4 });
      const h2 = at(-38, -42); ring(h2[0], h2[1], 7, 5, 0, f + 1, { color: '#ffffff', size: 3.4 });
      pen.stroke([at(28, 128), at(52, 112), at(68, 88)], { color: '#ffffff', size: 4, seed: 800 + f });

      // bubbles rise and come round again, so the loop has no jump
      const bub = [[150, 13, .0], [214, 8, .37], [548, 17, .2], [600, 9, .62], [506, 7, .85], [104, 9, .7]];
      bub.forEach(([x, r, p], i) => {
        const u = (f / N + p) % 1, y = 770 - u * 850, X = x + 13 * Math.sin(u * 11 + i), sc = r * (.75 + .4 * u);
        pen.on('Drop colour', f); pen.shape(Array.from({ length: 14 }, (_, k) => [X + Math.cos(k / 14 * TAU) * sc, y + Math.sin(k / 14 * TAU) * sc]), i % 2 ? '#bfeafc' : '#9ed6f7');
        pen.stroke([[X + sc * .3, y + sc * .45], [X + sc * .65, y]], { brush: 'air', color: '#3a6fcf', size: sc * 1.5, opacity: .8, inside: true });
        pen.on('Lines', f); ring(X, y, sc, sc * .95, 0, f + i, { color: ink, size: 4.2 });
        pen.stroke([[X - sc * .45, y - sc * .2], [X - sc * .15, y - sc * .5]], { color: '#ffffff', size: 3.2, breaks: 0 });
      });

      pen.on('Glints', f);
      for (let i = 0; i < 5; i++) { const x = 90 + i * 140 + 26 * Math.sin(t + i * 2), y = 110 + 130 * hash(i, 31) + (i % 2) * 330; pen.stroke(Array.from({ length: 9 }, (_, k) => [x + k * 13, y - k * 9 + 5 * Math.sin(k * .8 + t + i)]), { brush: 'marker', color: '#7fd4ff', size: 15 + 8 * hash(i, 32), opacity: .26 + .16 * Math.sin(t + i) }); }
      if (f % 4 === 3) await new Promise(r => setTimeout(r)); // let the page breathe
    }
  });
}
