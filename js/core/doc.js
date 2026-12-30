// The animation document: a project has layers, a layer has drawings (cels),
// and each drawing stays on screen until the next drawing on that layer starts.
import { uid, makeCanvas, freeCanvas, toBlob, clamp } from './util.js';

export class Cel {
  constructor(start = 0, id = uid()) {
    this.id = id; this.start = start;
    this.canvas = null; this.blob = null;
    this.ver = 0; this.blobVer = -1; this.savedVer = -1;
    this.empty = true; this.used = 0; this._loading = null;
  }
}

export const BLENDS = [
  ['source-over', 'Normal'], ['multiply', 'Multiply (shadow)'], ['screen', 'Screen (light)'],
  ['lighter', 'Add (glow)'], ['overlay', 'Overlay'], ['soft-light', 'Soft light'], ['color', 'Colour'],
];

export class Layer {
  constructor(name, props = {}) {
    Object.assign(this, {
      id: uid(), name, visible: true, opacity: 1, blend: 'source-over',
      clip: false, alphaLock: false, locked: false, still: false, wobble: 0,
    }, props);
    this.cels = props.cels || [new Cel(0)];
  }
  indexAt(f) {
    let i = this.cels.length - 1;
    while (i > 0 && this.cels[i].start > f) i--;
    return i;
  }
  celAt(f) { return this.cels[this.indexAt(f)]; }
  endOf(i, frames) { return i + 1 < this.cels.length ? this.cels[i + 1].start : frames; }
}
export const LAYER_PROPS = ['id', 'name', 'visible', 'opacity', 'blend', 'clip', 'alphaLock', 'locked', 'still', 'wobble'];

export const NO_FX = { glow: 0, leaks: 0, leakHue: 200, swirls: 0, dust: 0, grain: 0, split: 0, vignette: 0, shake: 0, push: 0, blurIn: 0 };

export class Project {
  constructor({ name = 'Untitled', w = 1080, h = 1080, fps = 12, paper = '#ffffff' } = {}) {
    Object.assign(this, { id: uid(), name, w, h, fps, paper, frames: 1, layers: [], fx: { ...NO_FX }, audio: null, voices: [], created: Date.now(), updated: Date.now() });
  }
  static starter(o) {
    const p = new Project(o);
    p.layers = [new Layer('Background', { still: true }), new Layer('Colour'), new Layer('Lines')];
    return p;
  }
  layer(id) { return this.layers.find(l => l.id === id); }
  allCels() { return this.layers.flatMap(l => l.cels); }

  // Undo support for changes to structure (frames, layers), as opposed to pixels.
  snapshot() {
    return {
      frames: this.frames, fps: this.fps, paper: this.paper, order: [...this.layers], voices: this.voices.map(v => ({ ...v })),
      layers: this.layers.map(l => ({ l, props: Object.fromEntries(LAYER_PROPS.map(k => [k, l[k]])), cels: l.cels.map(c => [c, c.start]) })),
    };
  }
  restore(s) {
    this.frames = s.frames; this.fps = s.fps; this.paper = s.paper; this.layers = [...s.order]; this.voices = s.voices.map(v => ({ ...v }));
    for (const { l, props, cels } of s.layers) {
      Object.assign(l, props);
      l.cels = cels.map(([c, st]) => { c.start = st; return c; });
    }
  }

  insertGap(at, count) {
    for (const l of this.layers) for (const c of l.cels) if (c.start >= at && c.start > 0) c.start += count;
    for (const v of this.voices) if (v.start >= at && v.start > 0) v.start += count; // a spoken line stays with its drawing
    this.frames += count;
  }
  // Adds a drawing right after the one showing at f. Layers that change at the same moment get one too.
  addDrawing(layer, f, copyFn) {
    if (layer.still) layer = [...this.layers].reverse().find(l => !l.still) || layer;
    const at = layer.endOf(layer.indexAt(f), this.frames);
    const joins = this.layers.filter(l => l === layer || (!l.still && (at === this.frames || l.cels.some(c => c.start === at))));
    const sources = joins.map(l => l.celAt(at - 1));
    this.insertGap(at, 1);
    joins.forEach((l, i) => {
      const c = new Cel(at);
      if (copyFn) copyFn(sources[i], c);
      l.cels.push(c);
      l.cels.sort((a, b) => a.start - b.start);
    });
    return at;
  }
  removeFrame(f) {
    if (this.frames <= 1) return;
    for (const l of this.layers) {
      const i = l.indexAt(f), c = l.cels[i], len = l.endOf(i, this.frames) - c.start;
      if (len === 1 && l.cels.length > 1) l.cels.splice(i, 1);
      for (const k of l.cels) if (k.start > f) k.start--;
    }
    this.frames--;
    for (const v of this.voices) if (v.start > f) v.start--; else v.start = Math.min(v.start, this.frames - 1);
  }
}

// Keeps recent drawings as live canvases and packs the rest as PNG, so long
// animations do not run a phone out of memory.
export class CelStore {
  constructor(app) {
    this.app = app; this.live = new Set(); this.clock = 0;
    const gb = navigator.deviceMemory || 4;
    this.budget = (gb <= 2 ? 160 : gb <= 4 ? 320 : 900) * 1048576;
  }
  size() { const p = this.app.project; return p.w * p.h * 4; }
  // Returns the canvas if it is ready, or null (and starts loading it).
  get(cel) {
    if (cel.canvas) { cel.used = ++this.clock; return cel.canvas; }
    if (!cel.empty) this.load(cel);
    return null;
  }
  // Canvas to draw on; the cel must be loaded first.
  ensure(cel) {
    if (!cel.canvas) { cel.canvas = makeCanvas(this.app.project.w, this.app.project.h); this.live.add(cel); }
    cel.used = ++this.clock;
    return cel.canvas;
  }
  load(cel) {
    if (cel.canvas || cel.empty) { if (cel.canvas) cel.used = ++this.clock; return Promise.resolve(cel.canvas); }
    return cel._loading ||= (async () => {
      try {
        const bmp = await createImageBitmap(cel.blob);
        if (!cel.canvas) { this.ensure(cel).ctx.drawImage(bmp, 0, 0); }
        bmp.close?.();
      } finally { cel._loading = null; }
      this.app.requestRender();
      return cel.canvas;
    })();
  }
  changed(cel, empty = false) { cel.ver++; cel.empty = empty; this.live.add(cel); }
  async pack(cel) {
    if (cel.empty || cel.blobVer === cel.ver) return cel.blob;
    const ver = cel.ver;
    const blob = await toBlob(cel.canvas);
    cel.blob = blob; cel.blobVer = ver;
    return blob;
  }
  async trim(keep = new Set()) {
    if (this._trimming) return;
    const max = Math.max(8, Math.floor(this.budget / this.size()));
    if (this.live.size <= max) return;
    this._trimming = true;
    let freed = 0;
    try {
      const old = [...this.live].filter(c => !keep.has(c)).sort((a, b) => a.used - b.used).slice(0, this.live.size - Math.floor(max * 0.8));
      for (const c of old) {
        if (!c.canvas) { this.live.delete(c); continue; }
        if (c === this.app.busyCel) continue;
        if (c.empty) { freeCanvas(c.canvas); c.canvas = null; this.live.delete(c); freed++; continue; }
        await this.pack(c);
        if (c.blobVer !== c.ver || c === this.app.busyCel) continue; // changed while packing
        freeCanvas(c.canvas); c.canvas = null; this.live.delete(c); freed++;
      }
    } finally { this._trimming = false; }
    if (this.live.size > max && freed) setTimeout(() => this.trim(keep), 60); // more piled up meanwhile
  }
  copy(from, to) {
    if (from.empty) return;
    const src = from.canvas;
    if (!src) { to.blob = from.blob; to.blobVer = to.ver; to.empty = false; return; }
    this.ensure(to).ctx.drawImage(src, 0, 0);
    this.changed(to);
  }
  clear() { for (const c of this.live) { freeCanvas(c.canvas); c.canvas = null; } this.live.clear(); }
}

export class History {
  constructor(app) { this.app = app; this.past = []; this.future = []; this.bytes = 0; this.queue = Promise.resolve(); this.limit = (navigator.deviceMemory || 4) <= 4 ? 90e6 : 260e6; }
  push(e) {
    this.past.push(e); this.future = [];
    this.bytes = this.past.reduce((s, x) => s + (x.bytes || 0), 0);
    while (this.past.length > 1 && (this.bytes > this.limit || this.past.length > 120)) this.bytes -= this.past.shift().bytes || 0;
    this.app.emit('history');
    this.app.touched();
  }
  step(from, to, how) {
    this.queue = this.queue.then(async () => {
      const e = this[from].pop();
      if (!e) return;
      await e[how]();
      this[to].push(e);
      this.app.emit('history'); this.app.touched(); this.app.requestRender();
    }).catch(err => console.error(err));
    return this.queue;
  }
  undo() { return this.step('past', 'future', 'undo'); }
  redo() { return this.step('future', 'past', 'redo'); }
  clear() { this.past = []; this.future = []; this.bytes = 0; this.app.emit('history'); }
}
export const wrapFrame = (f, n) => ((f % n) + n) % n;
export const clampFrame = (f, p) => clamp(f, 0, p.frames - 1);
