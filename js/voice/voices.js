// The voices you can pick from, and the engine that speaks with them.
// Free voices come with the studio. Voices you add stay in this browser and are never uploaded.
import { uid } from '../core/util.js';
import { makeZip, readZip } from '../core/zip.js';

export const RATE = 24000, CACHE = 'animetion-voice-1';
let dbp;
const db = () => dbp ||= new Promise((ok, no) => { const r = indexedDB.open('animetion-voices', 1); r.onupgradeneeded = () => r.result.createObjectStore('voices', { keyPath: 'id' }); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
const ask = async (mode, fn) => { const t = (await db()).transaction('voices', mode), r = fn(t.objectStore('voices')); return new Promise((ok, no) => { t.oncomplete = () => ok(r.result); t.onerror = t.onabort = () => no(t.error); }); };

export function wav(a, rate = RATE) {
  const d = new DataView(new ArrayBuffer(44 + a.length * 2)), s = (o, t) => [...t].forEach((c, i) => d.setUint8(o + i, c.charCodeAt(0)));
  s(0, 'RIFF'); d.setUint32(4, 36 + a.length * 2, true); s(8, 'WAVEfmt '); d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, 1, true); d.setUint32(24, rate, true); d.setUint32(28, rate * 2, true); d.setUint16(32, 2, true); d.setUint16(34, 16, true); s(36, 'data'); d.setUint32(40, a.length * 2, true);
  for (let i = 0; i < a.length; i++) d.setInt16(44 + i * 2, Math.max(-1, Math.min(1, a[i])) * 32767, true);
  return new Blob([d.buffer], { type: 'audio/wav' });
}
// Any sound file as one channel at the speed the engine wants.
export async function samples(blob) {
  const c = new OfflineAudioContext(1, 1, RATE), b = await c.decodeAudioData(await blob.arrayBuffer()), out = new Float32Array(b.length);
  for (let k = 0; k < b.numberOfChannels; k++) { const d = b.getChannelData(k); for (let i = 0; i < out.length; i++) out[i] += d[i] / b.numberOfChannels; }
  return out;
}

export class Voices {
  constructor() { this.base = new URL('../../voice/voices/', import.meta.url); this.n = 0; }
  async list() {
    this._free ||= fetch(new URL('list.json', this.base)).then(r => r.json()).then(l => l.map(v => ({ ...v, free: true }))).catch(() => { this._free = null; return []; });
    const mine = await ask('readonly', s => s.getAll()).catch(() => []);
    return [...mine.sort((a, b) => a.made - b.made), ...await this._free];
  }
  async find(name) { const l = await this.list(), v = l.find(x => x.id === name || x.name === name); if (!v) throw new Error('No voice called ' + name); return v; }
  sound(v) { return v.free ? fetch(new URL(v.id + '.mp3', this.base)).then(r => r.blob()) : Promise.resolve(v.blob); }
  // agreed must be true: a voice may only be added by its owner, or with the owner's yes.
  async add({ name, note = '', text, blob, agreed }) {
    if (!agreed) throw new Error('Only add your own voice, or the voice of someone who said yes.');
    const v = { id: 'my' + uid(), name: name.trim().slice(0, 40) || 'My voice', note: note.slice(0, 60), text: text.trim(), blob, agreed: true, made: Date.now() + this.n++ };
    await ask('readwrite', s => s.put(v)); return v;
  }
  remove(id) { return ask('readwrite', s => s.delete(id)); }
  async toFile(list) {
    return makeZip([{ name: 'voices.json', blob: new Blob([JSON.stringify({ animetionVoices: 1, voices: list.map((v, i) => ({ name: v.name, note: v.note, text: v.text, agreed: true, file: i + '.wav' })) })]) }, ...list.map((v, i) => ({ name: i + '.wav', blob: v.blob }))]);
  }
  async fromFile(file) {
    const bad = new Error('This is not an Animetion voice file. Voice files end in .voice'); let z; try { z = await readZip(file); } catch { throw bad; }
    if (!z['voices.json']) throw bad;
    const have = await this.list(), out = [];
    for (const v of JSON.parse(new TextDecoder().decode(z['voices.json'])).voices) {
      const old = have.find(h => !h.free && h.name === v.name && h.text === v.text); if (old) { out.push(old); continue; }
      out.push(await this.add({ ...v, agreed: v.agreed === true, blob: new Blob([z[v.file]], { type: 'audio/wav' }) }));
    }
    return out;
  }

  // ---- the engine ----
  async ready() { try { return !!(await (await caches.open(CACHE)).match(new URL('../../voice/vocoder.onnx', import.meta.url).href)); } catch { return false; } }
  _call(msg, on, move) {
    clearTimeout(this._idle);
    if (!this.w) { this.w = new Worker(new URL('worker.js', import.meta.url), { type: 'module' }); this.jobs = new Map(); this.w.onmessage = ({ data: d }) => { const j = this.jobs.get(d.id); if (!j) return; if (d.type === 'done') { this.jobs.delete(d.id); j.ok(d); } else if (d.type === 'error') { this.jobs.delete(d.id); j.no(new Error(d.message)); } else j.on?.(d); if (!this.jobs.size) this._rest(); };
      this.w.onerror = e => { const all = [...this.jobs.values()]; this.free(); for (const j of all) j.no(new Error('The voice tool stopped. This device may be short of memory: close other tabs and try again. ' + (e.message || ''))); }; }
    const id = ++this.n; return new Promise((ok, no) => { this.jobs.set(id, { ok, no, on }); this.w.postMessage({ ...msg, id }, move || []); });
  }
  _rest() { clearTimeout(this._idle); this._idle = setTimeout(() => this.free(), 120000); } // gives the memory back after two quiet minutes
  free() { clearTimeout(this._idle); this.w?.terminate(); this.w = null; this.jobs?.clear(); }
  stop() { this.w?.postMessage({ type: 'stop' }); }
  load(on) { return this._call({ type: 'load' }, on); }
  // Makes one spoken line. Returns { blob, dur } with dur in seconds.
  async make(v, text, { speed = 1, steps = 4, seed = 1, on } = {}) {
    const ref = await samples(await this.sound(v)), d = await this._call({ type: 'say', ref, refText: v.text, text, speed, steps, seed }, on, [ref.buffer]);
    return { blob: wav(d.audio, d.rate), dur: d.audio.length / d.rate };
  }
}
// Puts a line on the timeline. fit: make the animation longer when the line would be cut off.
export function placeLine(app, line, { frame = app.frame, fit = true } = {}) {
  const v = { vol: 1, ...line, id: uid(), start: frame };
  app.edit(p => { p.voices.push(v); const need = Math.ceil(frame + v.dur * p.fps); if (fit && need > p.frames) p.frames = need; });
  return v;
}
