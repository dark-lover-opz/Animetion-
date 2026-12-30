// Copies a voice: takes a short recording and its words, and says new words in that voice.
// Runs on this device. Nothing is sent anywhere. Model: ZipVoice (k2-fsa), sound made by Vocos.
import * as ort from '../../vendor/ort.wasm.min.mjs';
import { phonemize } from '../../vendor/phonemizer.js';

const HOME = new URL('../../voice/', import.meta.url), CACHE = 'animetion-voice-1', RATE = 24000, N = 1024, HOP = 256, BINS = 513, MELS = 100;
const FILES = [['encoder.onnx', 1], ['decoder.part0', 1], ['decoder.part1', 1], ['decoder.part2', 1], ['decoder.part3', 1], ['vocoder.onnx', 1]];
const TOTAL = 145.1e6;
let enc, dec, voc, tokens, stop = false;

ort.env.wasm.wasmPaths = new URL('../../vendor/', import.meta.url).href;
ort.env.wasm.numThreads = self.crossOriginIsolated ? Math.max(1, Math.min(4, (navigator.hardwareConcurrency || 2) - (navigator.hardwareConcurrency > 4 ? 1 : 0))) : 1;
ort.env.logLevel = 'error';

// ---- the model files: downloaded once, then kept in this browser ----
async function get(name, tick) {
  const url = new URL(name, HOME).href, box = await caches.open(CACHE).catch(() => null), hit = await box?.match(url);
  if (hit) { const b = new Uint8Array(await hit.arrayBuffer()); tick(b.length); return b; }
  const r = await fetch(url, { cache: 'no-store' }); if (!r.ok) throw new Error('The voice tool could not be downloaded. Check the internet and try again.');
  const parts = [], rd = r.body.getReader(); let n = 0;
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; tick(value.length); }
  const b = new Uint8Array(n); let at = 0; for (const p of parts) { b.set(p, at); at += p.length; }
  await box?.put(url, new Response(b, { headers: { 'Content-Type': 'application/octet-stream' } })).catch(() => {}); // full storage: it still works, but downloads again next time
  return b;
}
async function load(say) {
  if (voc) return;
  let got = 0; const tick = n => { got += n; say({ type: 'load', done: Math.min(.97, got / TOTAL) }); };
  tokens = await (await fetch(new URL('tokens.json', HOME))).json();
  const open = b => ort.InferenceSession.create(b, { executionProviders: ['wasm'], graphOptimizationLevel: 'all' });
  enc = await open(await get('encoder.onnx', tick));
  const bits = []; for (let i = 0; i < 4; i++) bits.push(await get('decoder.part' + i, tick));
  const all = new Uint8Array(bits.reduce((s, b) => s + b.length, 0)); let at = 0; while (bits.length) { const b = bits.shift(); all.set(b, at); at += b.length; }
  dec = await open(all);
  voc = await open(await get('vocoder.onnx', tick));
  say({ type: 'load', done: 1 });
}

// ---- words to sounds ----
const MARK = /([.,!?;:…—"“”()]+)/;
async function sounds(text) {
  text = text.replace(/[’‘]/g, "'").replace(/\.\.\./g, '…').replace(/\s*[-–—]\s+|\s+[-–—]\s*/g, ', ').replace(/\s+/g, ' ').trim();
  let s = '';
  for (const part of text.split(MARK)) {
    if (!part) continue;
    if (MARK.test(part)) { s = s.trimEnd() + part; continue; }
    const p = part.trim(); if (!p) { s += ' '; continue; }
    s += (s && !s.endsWith(' ') ? ' ' : '') + (await phonemize(p, 'en-us')).join(' ').trim() + (/\s$/.test(part) ? ' ' : '');
  }
  return s.replace(/\s+/g, ' ').trim();
}
const ids = s => [...s].map(c => tokens[c]).filter(v => v !== undefined);
const ended = t => (/[.!?…,;:]["”)]*$/.test(t.trim()) ? t.trim() : t.trim() + '.');
// Long text is said a few sentences at a time.
function pieces(text, max = 170) {
  const out = []; let cur = '';
  for (const s of text.match(/[^.!?…]+[.!?…]*["”)]*\s*|[.!?…]+/g) || [text]) {
    let t = s.trim(); if (!t) continue;
    while (t.length > max) { let k = t.lastIndexOf(',', max); if (k < 40) k = t.lastIndexOf(' ', max); if (k < 40) k = max; if (cur) { out.push(cur); cur = ''; } out.push(t.slice(0, k + 1).trim()); t = t.slice(k + 1).trim(); }
    if (cur && cur.length + t.length > max) { out.push(cur); cur = ''; }
    cur = (cur + ' ' + t).trim();
  }
  if (cur) out.push(cur); return out;
}

// ---- sound to picture of the sound, and back ----
const COS = new Float64Array(N / 2), SIN = new Float64Array(N / 2), REV = new Uint16Array(N), WIN = new Float32Array(N);
for (let i = 0; i < N / 2; i++) { COS[i] = Math.cos(2 * Math.PI * i / N); SIN[i] = Math.sin(2 * Math.PI * i / N); }
for (let i = 0; i < N; i++) { let r = 0; for (let b = 0; b < 10; b++) r |= ((i >> b) & 1) << (9 - b); REV[i] = r; WIN[i] = .5 - .5 * Math.cos(2 * Math.PI * i / N); }
function fft(re, im, sign) {
  for (let i = 0; i < N; i++) { const j = REV[i]; if (j > i) { let t = re[i]; re[i] = re[j]; re[j] = t; t = im[i]; im[i] = im[j]; im[j] = t; } }
  for (let len = 2; len <= N; len <<= 1) { const h = len >> 1, st = N / len; for (let i = 0; i < N; i += len) for (let k = 0; k < h; k++) { const c = COS[k * st], s = sign * SIN[k * st], a = i + k, b = a + h, x = re[b] * c - im[b] * s, y = re[b] * s + im[b] * c; re[b] = re[a] - x; im[b] = im[a] - y; re[a] += x; im[a] += y; } }
}
const BANK = (() => { const top = 2595 * Math.log10(1 + 12000 / 700), p = Array.from({ length: MELS + 2 }, (_, i) => 700 * (10 ** (top * i / (MELS + 1) / 2595) - 1)), B = [];
  for (let m = 0; m < MELS; m++) { const row = []; for (let k = 0; k < BINS; k++) { const f = k * 12000 / (BINS - 1), v = Math.max(0, Math.min((f - p[m]) / (p[m + 1] - p[m]), (p[m + 2] - f) / (p[m + 2] - p[m + 1]))); if (v > 0) row.push([k, v]); } B.push(row); } return B; })();
function mel(a) {
  const n = Math.floor(a.length / HOP) + 1, out = new Float32Array(n * MELS), re = new Float64Array(N), im = new Float64Array(N), mag = new Float64Array(BINS), L = a.length;
  const at = i => a[i < 0 ? -i : i >= L ? 2 * L - 2 - i : i] || 0;
  for (let t = 0; t < n; t++) { const s = t * HOP - N / 2; for (let i = 0; i < N; i++) { re[i] = at(s + i) * WIN[i]; im[i] = 0; } fft(re, im, -1); for (let k = 0; k < BINS; k++) mag[k] = Math.hypot(re[k], im[k]); for (let m = 0; m < MELS; m++) { let v = 0; for (const [k, w] of BANK[m]) v += mag[k] * w; out[t * MELS + m] = Math.log(Math.max(1e-7, v)); } }
  return { data: out, n };
}
function unmel(mag, x, y, T) {
  const len = (T - 1) * HOP + N, out = new Float32Array(len), sum = new Float32Array(len), re = new Float64Array(N), im = new Float64Array(N);
  for (let t = 0; t < T; t++) {
    for (let k = 0; k < BINS; k++) { const m = mag[k * T + t]; re[k] = m * x[k * T + t]; im[k] = m * y[k * T + t]; }
    im[0] = im[N / 2] = 0; for (let k = 1; k < N / 2; k++) { re[N - k] = re[k]; im[N - k] = -im[k]; }
    fft(re, im, 1); for (let i = 0; i < N; i++) { out[t * HOP + i] += re[i] / N * WIN[i]; sum[t * HOP + i] += WIN[i] * WIN[i]; }
  }
  const a = new Float32Array((T - 1) * HOP); for (let i = 0; i < a.length; i++) a[i] = out[i + N / 2] / Math.max(1e-6, sum[i + N / 2]); return a;
}

// ---- say it ----
const rms = a => { let s = 0; for (const v of a) s += v * v; return Math.sqrt(s / Math.max(1, a.length)); };
function dice(seed) { let a = (seed * 2654435761) >>> 0; const u = () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; return () => Math.sqrt(-2 * Math.log(1 - u())) * Math.cos(2 * Math.PI * u()); }
export const trim = (a, pad = .04) => { const h = 240, lim = Math.max(.004, rms(a) * .08); let s = 0, e = a.length; while (s + h < e && rms(a.subarray(s, s + h)) < lim) s += h; while (e - h > s && rms(a.subarray(e - h, e)) < lim) e -= h; return a.slice(Math.max(0, s - pad * RATE), Math.min(a.length, e + pad * RATE)); };
async function say({ ref, refText, text, steps = 6, speed = 1, seed = 1 }, tell) {
  const big = v => BigInt64Array.from(v, BigInt), T = (type, d, dims) => new ort.Tensor(type, d, dims), num = v => T('float32', new Float32Array([v]), []);
  let a = trim(ref, .08); const r = rms(a), up = r < .1 ? .1 / r : 1; if (up > 1) a = a.map(v => v * up);
  const M = mel(a), P = M.n, cond = M.data.map(v => v * .1), pid = ids(await sounds(ended(refText))), list = pieces(text), done = [], rnd = dice(seed);
  if (!pid.length) throw new Error('This voice has no words saved with it.');
  for (let c = 0; c < list.length; c++) {
    const id = ids(await sounds(ended(list[c]))); if (!id.length) continue;
    const tc = (await enc.run({ tokens: T('int64', big(id), [1, id.length]), prompt_tokens: T('int64', big(pid), [1, pid.length]), prompt_features_len: T('int64', big([P]), []), speed: num(speed) })).text_condition;
    const F = tc.dims[1], sp = new Float32Array(F * MELS); sp.set(cond.subarray(0, Math.min(P, F) * MELS));
    let x = new Float32Array(F * MELS); for (let i = 0; i < x.length; i++) x[i] = rnd();
    const at = i => { const t = i / steps; return .5 * t / (1 - .5 * t); };
    for (let i = 0; i < steps; i++) {
      await new Promise(ok => setTimeout(ok)); if (stop) throw new Error('stopped');
      const v = (await dec.run({ t: num(at(i)), x: T('float32', x, [1, F, MELS]), text_condition: tc, speech_condition: T('float32', sp, [1, F, MELS]), guidance_scale: num(3) })).v.data, d = at(i + 1) - at(i);
      const y = new Float32Array(x.length); for (let k = 0; k < y.length; k++) y[k] = x[k] + v[k] * d; x = y;
      tell({ type: 'step', done: (c + (i + 1) / (steps + .4)) / list.length });
    }
    const G = F - P, m = new Float32Array(MELS * G); for (let t = 0; t < G; t++) for (let k = 0; k < MELS; k++) m[k * G + t] = x[(t + P) * MELS + k] * 10;
    const o = await voc.run({ mels: T('float32', m, [1, MELS, G]) }); done.push(trim(unmel(o.mag.data, o.x.data, o.y.data, G)));
  }
  if (!done.length) throw new Error('Type some English words first.');
  const gap = Math.round(.16 * RATE), out = new Float32Array(done.reduce((s, d) => s + d.length + gap, -gap)); let p = 0; for (const d of done) { out.set(d, p); p += d.length + gap; }
  let top = 0; const f = 120; for (let i = 0; i < out.length; i++) { out[i] /= up; } for (let i = 0; i < f; i++) { out[i] *= i / f; out[out.length - 1 - i] *= i / f; }
  // Every line comes out at the same loudness, whoever says it.
  let s = 0, n = 0; for (const v of out) if (Math.abs(v) > .01) { s += v * v; n++; } const g = .13 / Math.sqrt(s / Math.max(1, n)); for (const v of out) top = Math.max(top, Math.abs(v * g)); const k = g * Math.min(1, .97 / top); for (let i = 0; i < out.length; i++) out[i] *= k;
  return out;
}

let queue = Promise.resolve();
self.onmessage = ({ data: q }) => {
  if (q.type === 'stop') { stop = true; return; }
  queue = queue.then(async () => {
    stop = false; const tell = m => self.postMessage({ ...m, id: q.id });
    try {
      await load(tell);
      if (q.type === 'say') { const audio = await say(q, tell); self.postMessage({ type: 'done', id: q.id, audio, rate: RATE }, [audio.buffer]); }
      else if (q.type === 'sounds') tell({ type: 'done', text: await sounds(ended(q.text)) });
      else tell({ type: 'done', threads: ort.env.wasm.numThreads });
    } catch (e) { tell({ type: 'error', message: e.message || String(e) }); }
  });
};
