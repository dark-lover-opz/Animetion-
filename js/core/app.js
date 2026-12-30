// The studio itself: current project, tools, view, playback. The panels in js/ui only call into this.
import { Emitter, makeCanvas, freeCanvas, clamp, clipRect, emptyRect, growRect, hexToRgb, rgbToHex, store as prefs, isPhone } from './util.js';
import { Project, Layer, Cel, CelStore, History, NO_FX, wrapFrame } from './doc.js';
import { BRUSHES, ERASERS, Stroke, Smudge } from './brush.js';
import { fillMask } from './fill.js';
import { compose } from './render.js';
import { applyFx, fxActive, clearWobble } from './fx.js';
import { AudioTrack } from './audio.js';
import { saveProject } from './storage.js';

const HANDLE = 13;

export class App extends Emitter {
  constructor(canvas) {
    super();
    this.canvas = canvas; this.g = canvas.getContext('2d', { alpha: false });
    this.cels = new CelStore(this); this.history = new History(this); this.audio = new AudioTrack(this);
    this.view = { x: 0, y: 0, s: 1, r: 0 };
    this.frame = 0; this.layerId = null; this.playing = false; this.loop = true;
    this.tool = 'brush'; this.color = prefs.get('color', '#1b2a6b'); this.recent = prefs.get('recent', []);
    const saved = prefs.get('brushes', {});
    this.brushes = BRUSHES.map(b => ({ ...b, ...saved[b.id] })); this.erasers = ERASERS.map(b => ({ ...b, ...saved[b.id] }));
    this.brushId = prefs.get('brush', 'rough'); this.eraserId = prefs.get('eraser', 'e-hard');
    this.fill = { gap: 22, tolerance: 45, expand: 2, all: true, ...prefs.get('fill', {}) };
    this.shape = 'ellipse';
    this.onion = { on: true, before: 1, after: 0, opacity: .35, ...prefs.get('onion', {}) };
    this.penOnly = prefs.get('penOnly', false);
    this.fxPreview = false; this.live = null; this.float = null; this.clip = null;
    this._input(canvas);
    new ResizeObserver(() => this._resize()).observe(canvas.parentElement);
    document.addEventListener('visibilitychange', () => { if (document.hidden) { this.pause(); this.save(true); } });
    addEventListener('pagehide', () => this.save(true));
    const tick = t => { requestAnimationFrame(tick); this._tick(t); };
    requestAnimationFrame(tick);
  }

  // ---------- project ----------
  async setProject(p, { fresh = false } = {}) {
    await this.save(true); this.pause(); this.dropFloat();
    this.cels.clear(); clearWobble(); this.history.clear();
    this.project = p; this.frame = 0;
    this.layerId = (p.layers.findLast(l => !l.still) || p.layers.at(-1)).id;
    this.comp = makeCanvas(p.w, p.h);
    if (this.liveCanvas) freeCanvas(this.liveCanvas);
    this.liveCanvas = makeCanvas(p.w, p.h);
    this.dirtySince = fresh ? Date.now() : 0;
    this._resize(); this.fit();
    await this.audio.load().catch(() => { p.audio = null; this.say('The sound file could not be read, so it was removed.'); });
    this.emit('project'); this.emit('structure'); this.emit('frame'); this.emit('fx');
    prefs.set('last', p.id);
    if (fresh) this.touched();
  }
  get layer() { return this.project.layer(this.layerId) || this.project.layers.at(-1); }
  get cel() { return this.layer.celAt(this.frame); }
  setLayer(id) { if (id === this.layerId) return; this.commitFloat(); this.layerId = id; this.emit('layer'); this.requestRender(); }
  setFrame(f) {
    f = wrapFrame(f, this.project.frames);
    if (this.playing) this.pause();
    if (f !== this.frame) { this.commitFloat(); this.frame = f; }
    this.emit('frame'); this.requestRender(); this._keepNear();
  }
  stepDrawing(d) { // jump between drawings on this layer
    const l = this.layer.still ? (this.project.layers.findLast(x => !x.still) || this.layer) : this.layer, i = l.indexAt(this.frame) + d, n = l.cels.length;
    if (l.still) return this.setFrame(this.frame + d);
    this.setFrame(l.cels[wrapFrame(i, n)].start);
  }
  _keepNear() {
    const keep = new Set();
    for (const l of this.project.layers) { const i = l.indexAt(this.frame); for (let k = -2; k <= 2; k++) if (l.cels[i + k]) keep.add(l.cels[i + k]); }
    this.cels.trim(keep);
  }
  touched() {
    if (!this.project) return;
    this.project.updated = Date.now(); this.dirtySince ||= Date.now(); this.emit('saving', 'waiting');
    clearTimeout(this._st); this._st = setTimeout(() => this.save(), 1400);
  }
  async save(now) {
    if (!this.project || !this.dirtySince || this.temporary) return;
    if (this._saving) { await this._saving; if (!this.dirtySince) return; }
    if (!now && (this.drawing || this.playing)) { clearTimeout(this._st); this._st = setTimeout(() => this.save(), 900); return; }
    clearTimeout(this._st); this.dirtySince = 0;
    this._saving = (async () => {
      try { await saveProject(this, this.thumb()); this.emit('saving', 'saved'); }
      catch (e) { console.error(e); this.dirtySince = Date.now(); this.emit('saving', 'failed'); }
      finally { this._saving = null; }
    })();
    return this._saving;
  }
  thumb() {
    const p = this.project, s = 220 / Math.max(p.w, p.h), c = makeCanvas(p.w * s, p.h * s), full = makeCanvas(p.w, p.h);
    compose(full, p, this.cels, this.frame, {});
    c.ctx.fillStyle = '#fff'; c.ctx.fillRect(0, 0, c.width, c.height); c.ctx.imageSmoothingQuality = 'high'; c.ctx.drawImage(full, 0, 0, c.width, c.height); freeCanvas(full);
    return c.toDataURL('image/jpeg', .8);
  }
  say(text) { this.emit('toast', text); }

  // Runs a change to frames or layers with undo.
  edit(fn) {
    this.commitFloat();
    const p = this.project, before = p.snapshot(), f0 = this.frame, l0 = this.layerId;
    const res = fn(p);
    this.frame = clamp(this.frame, 0, p.frames - 1);
    if (!p.layer(this.layerId)) this.layerId = p.layers.at(-1).id;
    const after = p.snapshot(), f1 = this.frame, l1 = this.layerId;
    const go = (s, f, l) => { p.restore(s); this.frame = clamp(f, 0, p.frames - 1); this.layerId = p.layer(l) ? l : p.layers.at(-1).id; this.emit('structure'); this.emit('frame'); };
    this.history.push({ undo: () => go(before, f0, l0), redo: () => go(after, f1, l1), bytes: 2000 });
    this.emit('structure'); this.emit('frame'); this.requestRender();
    return res;
  }
  newDrawing(copy = false) {
    if (this.playing) this.pause();
    this.edit(p => { this.frame = p.addDrawing(this.layer, this.frame, copy ? (a, b) => this.cels.copy(a, b) : null); });
    this._keepNear();
  }
  deleteDrawing() {
    const p = this.project, l = this.layer.still ? p.layers.findLast(x => !x.still) : this.layer;
    if (p.frames <= 1) return this.clearCel();
    this.edit(() => {
      const i = l ? l.indexAt(this.frame) : 0, st = l ? l.cels[i].start : this.frame, n = l && l.cels.length > 1 ? l.endOf(i, p.frames) - st : 1;
      for (let k = 0; k < n; k++) p.removeFrame(st);
      this.frame = Math.max(0, Math.min(st, p.frames - 1));
    });
  }
  hold(d) {
    const p = this.project, l = this.layer.still ? (p.layers.findLast(x => !x.still) || this.layer) : this.layer, i = l.indexAt(this.frame), end = l.endOf(i, p.frames);
    if (d < 0 && end - l.cels[i].start <= 1) return;
    this.edit(() => (d > 0 ? p.insertGap(end, 1) : p.removeFrame(end - 1)));
  }
  splitHere() { // a new drawing on this layer only, without adding time
    const l = this.layer, c = l.celAt(this.frame);
    if (l.still) return this.say('This layer stays the same on every frame. Turn that off in Layers first.');
    if (c.start === this.frame) return this.say('This frame already has its own drawing on this layer.');
    this.edit(() => { l.cels.push(new Cel(this.frame)); l.cels.sort((a, b) => a.start - b.start); });
  }
  mergeHere() {
    const l = this.layer, i = l.indexAt(this.frame);
    if (!i) return this.say('The first drawing on a layer cannot be joined to an earlier one.');
    this.edit(() => l.cels.splice(i, 1));
  }
  addLayer() {
    this.edit(p => { const l = new Layer('Layer ' + (p.layers.length + 1)); const src = this.layer.still ? p.layers.findLast(x => !x.still) : this.layer;
      if (src) l.cels = src.cels.map(c => new Cel(c.start));
      p.layers.splice(p.layers.indexOf(this.layer) + 1, 0, l); this.layerId = l.id; });
  }
  copyLayer() {
    this.edit(p => { const s = this.layer, l = new Layer(s.name + ' copy', { ...s, id: undefined, cels: s.cels.map(c => { const n = new Cel(c.start); this.cels.copy(c, n); return n; }) });
      l.id = new Cel().id; l.name = s.name + ' copy'; p.layers.splice(p.layers.indexOf(s) + 1, 0, l); this.layerId = l.id; });
  }
  deleteLayer() {
    if (this.project.layers.length < 2) return this.say('A project needs at least one layer.');
    this.edit(p => { const i = p.layers.indexOf(this.layer); p.layers.splice(i, 1); this.layerId = p.layers[Math.max(0, i - 1)].id; });
  }
  moveLayer(d) {
    const p = this.project, i = p.layers.indexOf(this.layer), j = i + d;
    if (j < 0 || j >= p.layers.length) return;
    this.edit(() => { const [l] = p.layers.splice(i, 1); p.layers.splice(j, 0, l); });
  }
  setLayerProp(l, k, v, quiet) {
    if (quiet) { l[k] = v; this.touched(); this.requestRender(); return; }
    this.edit(p => {
      l[k] = v;
      if (k === 'still' && v && l.cels.length > 1) { const keep = l.celAt(this.frame); keep.start = 0; l.cels = [keep]; }
    });
  }
  setFx(k, v) { this.project.fx[k] = v; this.touched(); this.requestRender(); }
  usePreset(fx) { Object.assign(this.project.fx, NO_FX, fx); this.touched(); this.emit('fx'); this.requestRender(); }

  // ---------- brush settings ----------
  get brush() { return this.brushes.find(b => b.id === this.brushId) || this.brushes[0]; }
  get eraser() { return this.erasers.find(b => b.id === this.eraserId) || this.erasers[0]; }
  get activeBrush() { return this.tool === 'eraser' ? this.eraser : this.brush; }
  // Sizes are stored for a 1080 px canvas, so a brush feels the same on every project.
  get unit() { return Math.min(this.project.w, this.project.h) / 1080; }
  scaled(b) { return { ...b, size: Math.max(.8, b.size * this.unit), dot: (b.dot || 1.6) * Math.max(.7, this.unit) }; }
  setBrushProp(k, v) {
    const b = this.activeBrush; b[k] = v;
    const out = {}; for (const x of [...this.brushes, ...this.erasers]) out[x.id] = { size: x.size, opacity: x.opacity, steady: x.steady, texture: x.texture, breaks: x.breaks, flow: x.flow };
    for (const o of Object.values(out)) for (const q in o) if (o[q] === undefined) delete o[q];
    prefs.set('brushes', out); this.emit('brush'); this.requestRender();
  }
  resetBrush() { const src = [...BRUSHES, ...ERASERS].find(b => b.id === this.activeBrush.id); Object.assign(this.activeBrush, src); this.setBrushProp('size', src.size); }
  pickBrush(id) { if (this.tool === 'eraser' && ERASERS.some(b => b.id === id)) { this.eraserId = id; prefs.set('eraser', id); } else { this.brushId = id; prefs.set('brush', id); if (this.tool !== 'shape') this.setTool('brush'); } this.emit('brush'); }
  setTool(t) { if (t === this.tool) return; this.commitFloat(); this.tool = t; this.lasso = null; this.emit('tool'); this.emit('brush'); this.requestRender(); }
  setColor(hex, done = true) {
    this.color = hex; if (done) prefs.set('color', hex); this.emit('color');
  }
  useColor() { const r = [this.color, ...this.recent.filter(c => c !== this.color)].slice(0, 12); if (r[0] !== this.recent[0]) { this.recent = r; prefs.set('recent', r); this.emit('recent'); } }
  setOnion(o) { Object.assign(this.onion, o); prefs.set('onion', this.onion); this.emit('onion'); this.requestRender(); }
  setFill(o) { Object.assign(this.fill, o); prefs.set('fill', this.fill); }

  // ---------- pixels ----------
  canDraw(quiet) {
    const l = this.layer, why = l.locked ? `“${l.name}” is locked. Unlock it in Layers to draw.` : !l.visible ? `“${l.name}” is hidden. Show it to draw.` : '';
    if (why && !quiet) this.say(why);
    return !why;
  }
  // Pixels of cel changed inside r; before = small canvas with the old pixels.
  _record(cel, r, before, wasEmpty) {
    if (this.quiet) { this.cels.changed(cel); return; } // drawing from a script: no undo steps
    const cv = cel.canvas, after = makeCanvas(r.w, r.h); after.ctx.drawImage(cv, r.x, r.y, r.w, r.h, 0, 0, r.w, r.h);
    this.cels.changed(cel);
    const put = async (img, empty) => {
      await this.cels.load(cel); const c = this.cels.ensure(cel);
      c.ctx.clearRect(r.x, r.y, r.w, r.h); if (img) c.ctx.drawImage(img, r.x, r.y);
      this.cels.changed(cel, empty); this.emit('cel', cel); this._show(cel);
    };
    this.history.push({ undo: () => put(before, wasEmpty), redo: () => put(after, false), bytes: r.w * r.h * 8 });
    this.emit('cel', cel); this.requestRender();
  }
  _show(cel) { // move to where an undone change happened
    for (const l of this.project.layers) { const i = l.cels.indexOf(cel); if (i >= 0) { const e = l.endOf(i, this.project.frames); if (this.frame < cel.start || this.frame >= e) { this.frame = cel.start; this.emit('frame'); } return; } }
  }
  // Paint into the current drawing with full undo: fn gets the 2D context.
  paint(rect, fn, cel = this.cel) {
    if (!cel.empty && !cel.canvas) { this.cels.load(cel).then(() => this.paint(rect, fn, cel)); return; }
    const wasEmpty = cel.empty, cv = this.cels.ensure(cel), r = clipRect(rect, this.project.w, this.project.h);
    if (r.w <= 0 || r.h <= 0) return;
    const before = this.quiet ? null : makeCanvas(r.w, r.h); before?.ctx.drawImage(cv, r.x, r.y, r.w, r.h, 0, 0, r.w, r.h);
    cv.ctx.save(); fn(cv.ctx); cv.ctx.restore();
    this._record(cel, r, before, wasEmpty);
  }
  clearCel() {
    if (!this.canDraw() || this.cel.empty) return;
    this.commitFloat(); const { w, h } = this.project;
    this.paint({ x0: 0, y0: 0, x1: w, y1: h }, g => g.clearRect(0, 0, w, h));
  }

  beginStroke(brush, { erase = false, speedPress = true, seed, color = this.color } = {}) {
    const cel = this.cel, cv = cel.empty && !cel.canvas ? null : this.cels.get(cel);
    if (!cel.empty && !cv) return false; // still loading
    const { w, h } = this.project, L = this.liveCanvas, b = this.scaled(brush);
    L.ctx.setTransform(1, 0, 0, 1, 0, 0); L.ctx.globalAlpha = 1; L.ctx.globalCompositeOperation = 'copy';
    if (cv) L.ctx.drawImage(cv, 0, 0); else { L.ctx.globalCompositeOperation = 'source-over'; L.ctx.clearRect(0, 0, w, h); }
    L.ctx.globalCompositeOperation = 'source-over';
    this.live = { cel, canvas: L }; this.busyCel = cel;
    const st = b.kind === 'smudge' ? new Smudge({ brush: b, target: L, speedPress }) : new Stroke({ brush: b, color: erase ? '#000000' : color, w, h, seed, speedPress });
    this.stroke = { st, cel, base: cv, mode: erase ? 'destination-out' : this.layer.alphaLock ? 'source-atop' : 'source-over', op: b.opacity, smudge: b.kind === 'smudge' };
    return true;
  }
  _liveUpdate(r) {
    const s = this.stroke; if (s.smudge || r.w <= 0 || r.h <= 0) return;
    const g = this.liveCanvas.ctx;
    g.clearRect(r.x, r.y, r.w, r.h);
    if (s.base) g.drawImage(s.base, r.x, r.y, r.w, r.h, r.x, r.y, r.w, r.h);
    g.globalAlpha = s.op; g.globalCompositeOperation = s.mode;
    g.drawImage(s.st.buf, r.x, r.y, r.w, r.h, r.x, r.y, r.w, r.h);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  }
  moveStroke(x, y, p, t) { this.stroke.st.add(x, y, p, t); this._liveUpdate(this.stroke.st.takeDirty()); this.requestRender(); }
  endStroke() {
    const s = this.stroke; if (!s) return;
    const r = s.st.finish(); s.st.takeDirty(); this._liveUpdate(r);
    this.stroke = null;
    const drop = () => { this.live = null; this.busyCel = null; this.requestRender(); };
    if (r.w <= 0 || r.h <= 0 || (s.cel.empty && s.mode !== 'source-over')) return drop();
    const L = this.liveCanvas;
    this.paint({ x0: r.x + 2, y0: r.y + 2, x1: r.x + r.w - 2, y1: r.y + r.h - 2 }, g => { g.clearRect(r.x, r.y, r.w, r.h); g.drawImage(L, r.x, r.y, r.w, r.h, r.x, r.y, r.w, r.h); }, s.cel);
    drop();
  }
  cancelStroke() { this.stroke = null; this.live = null; this.busyCel = null; this.requestRender(); }

  // Read pixels through a copy, so drawing canvases stay on the graphics chip.
  readPixels(all = true) {
    const { w, h } = this.project;
    if (!this.cpu || this.cpu.width !== w || this.cpu.height !== h) this.cpu = makeCanvas(w, h, { willReadFrequently: true });
    const g = this.cpu.ctx; g.clearRect(0, 0, w, h);
    if (all) { compose(this.comp, this.project, this.cels, this.frame, { paper: false }); g.drawImage(this.comp, 0, 0); this.requestRender(); }
    else if (!this.cel.empty && this.cel.canvas) g.drawImage(this.cel.canvas, 0, 0);
    return g.getImageData(0, 0, w, h);
  }
  bucket(x, y, color = this.color, opt = {}) {
    const { w, h } = this.project; if (x < 0 || y < 0 || x >= w || y >= h) return;
    const o = { ...this.fill, ...opt }, u = this.unit;
    const m = fillMask(this.readPixels(o.all), x, y, { tolerance: o.tolerance, gap: o.gap * u, expand: Math.max(1, Math.round(o.expand * u)) });
    if (!m) return;
    const c = makeCanvas(m.w, m.h), img = c.ctx.createImageData(m.w, m.h), [r, g, b] = hexToRgb(color);
    for (let j = 0, k = 0; j < m.h; j++) for (let i = 0, q = (m.y + j) * w + m.x; i < m.w; i++, q++, k += 4) if (m.mask[q]) { img.data[k] = r; img.data[k + 1] = g; img.data[k + 2] = b; img.data[k + 3] = 255; }
    c.ctx.putImageData(img, 0, 0);
    // If this layer is see-through where you tapped, paint goes under the lines on it.
    let under = true;
    if (!this.cel.empty && this.cel.canvas) { const one = makeCanvas(1, 1, { willReadFrequently: true }); one.ctx.drawImage(this.cel.canvas, -Math.floor(x), -Math.floor(y)); under = one.ctx.getImageData(0, 0, 1, 1).data[3] < 12; }
    this.useColor();
    this.paint({ x0: m.x, y0: m.y, x1: m.x + m.w, y1: m.y + m.h }, g => { g.globalCompositeOperation = under ? 'destination-over' : 'source-over'; g.drawImage(c, m.x, m.y); });
  }
  polygon(pts, color = this.color, erase = false) {
    if (pts.length < 3) return; const r = emptyRect(); for (const p of pts) growRect(r, p.x, p.y, 2);
    this.paint(r, g => { g.globalCompositeOperation = erase ? 'destination-out' : this.layer.alphaLock ? 'source-atop' : 'source-over'; g.fillStyle = color; tracePath(g, pts); g.fill(); });
  }
  eyedrop(x, y) {
    const { w, h } = this.project; if (x < 0 || y < 0 || x >= w || y >= h) return;
    const one = this._one ||= makeCanvas(1, 1, { willReadFrequently: true });
    compose(this.comp, this.project, this.cels, this.frame, {}); this.requestRender();
    one.ctx.clearRect(0, 0, 1, 1); one.ctx.drawImage(this.comp, -Math.floor(x), -Math.floor(y));
    const d = one.ctx.getImageData(0, 0, 1, 1).data; if (d[3] < 8) return;
    this.setColor(rgbToHex(d[0], d[1], d[2]));
  }

  // ---------- select, move, copy ----------
  _bounds(canvas) {
    const s = Math.min(1, 400 / Math.max(canvas.width, canvas.height)), c = makeCanvas(canvas.width * s, canvas.height * s, { willReadFrequently: true });
    c.ctx.drawImage(canvas, 0, 0, c.width, c.height); const d = c.ctx.getImageData(0, 0, c.width, c.height).data, r = emptyRect();
    for (let y = 0, i = 3; y < c.height; y++) for (let x = 0; x < c.width; x++, i += 4) if (d[i] > 3) { if (x < r.x0) r.x0 = x; if (x + 1 > r.x1) r.x1 = x + 1; if (y < r.y0) r.y0 = y; if (y + 1 > r.y1) r.y1 = y + 1; }
    if (r.x1 < 0) return null;
    return { x0: Math.max(0, r.x0 / s - 2), y0: Math.max(0, r.y0 / s - 2), x1: Math.min(canvas.width, r.x1 / s + 2), y1: Math.min(canvas.height, r.y1 / s + 2) };
  }
  lift(pts) { // pick up the lassoed part, or everything, so it can be moved
    if (this.float || !this.canDraw()) return false;
    const cel = this.cel; if (cel.empty) { this.say('This drawing is empty, so there is nothing to move.'); return false; }
    const cv = this.cels.get(cel); if (!cv) return false;
    const { w, h } = this.project, piece = makeCanvas(w, h), rest = makeCanvas(w, h);
    if (pts) { piece.ctx.save(); tracePath(piece.ctx, pts); piece.ctx.clip(); piece.ctx.drawImage(cv, 0, 0); piece.ctx.restore(); rest.ctx.drawImage(cv, 0, 0); rest.ctx.globalCompositeOperation = 'destination-out'; tracePath(rest.ctx, pts); rest.ctx.fill(); }
    else piece.ctx.drawImage(cv, 0, 0);
    const b = this._bounds(piece); if (!b) { this.say('Nothing is inside that shape on this layer.'); return false; }
    this._floatOf(cel, piece, rest, b); return true;
  }
  _floatOf(cel, piece, rest, b) {
    const W = Math.ceil(b.x1 - b.x0), H = Math.ceil(b.y1 - b.y0), img = makeCanvas(W, H); img.ctx.drawImage(piece, -b.x0, -b.y0);
    this.float = { cel, img, rest, canvas: makeCanvas(this.project.w, this.project.h), w: W, h: H, m: { x: b.x0 + W / 2, y: b.y0 + H / 2, sx: 1, sy: 1, r: 0 }, moved: false };
    this.busyCel = cel; this._floatDraw(); this.emit('float');
  }
  _floatDraw() {
    const f = this.float, g = f.canvas.ctx, m = f.m;
    g.globalCompositeOperation = 'copy'; g.drawImage(f.rest, 0, 0); g.globalCompositeOperation = 'source-over';
    g.save(); g.translate(m.x, m.y); g.rotate(m.r); g.scale(m.sx, m.sy); g.imageSmoothingQuality = 'high'; g.drawImage(f.img, -f.w / 2, -f.h / 2); g.restore();
    this.live = { cel: f.cel, canvas: f.canvas }; this.requestRender();
  }
  floatSet(m) { Object.assign(this.float.m, m); this.float.moved = true; this._floatDraw(); }
  commitFloat() {
    const f = this.float; if (!f) return;
    this.float = null; this.live = null; this.busyCel = null;
    if (f.moved) { const { w, h } = this.project; this.paint({ x0: 0, y0: 0, x1: w, y1: h }, g => { g.globalCompositeOperation = 'copy'; g.drawImage(f.canvas, 0, 0); }, f.cel); }
    this.emit('float'); this.requestRender();
  }
  dropFloat() { if (!this.float) return; this.float = null; this.live = null; this.busyCel = null; this.emit('float'); this.requestRender(); }
  floatDelete() { const f = this.float; if (!f) return; f.img.ctx.clearRect(0, 0, f.w, f.h); f.moved = true; this._floatDraw(); this.commitFloat(); }
  copyDrawing() {
    if (this.float) { this.clip = { img: this.float.img, x: this.float.m.x, y: this.float.m.y }; this.emit('clip'); return this.say('Copied. Go to any frame and choose Paste.'); }
    const cv = this.cel.empty ? null : this.cels.get(this.cel), b = cv && this._bounds(cv);
    if (!b) return this.say('This drawing is empty.');
    const img = makeCanvas(b.x1 - b.x0, b.y1 - b.y0); img.ctx.drawImage(cv, -b.x0, -b.y0);
    this.clip = { img, x: (b.x0 + b.x1) / 2, y: (b.y0 + b.y1) / 2 }; this.emit('clip'); this.say('Drawing copied. Go to any frame and choose Paste.');
  }
  async pasteDrawing(src = this.clip) {
    if (!src || !this.canDraw()) return; this.commitFloat(); this.setTool('move');
    const cel = this.cel; await this.cels.load(cel);
    const rest = makeCanvas(this.project.w, this.project.h); if (cel.canvas) rest.ctx.drawImage(cel.canvas, 0, 0);
    const img = makeCanvas(src.img.width, src.img.height); img.ctx.drawImage(src.img, 0, 0);
    this.float = { cel, img, rest, canvas: makeCanvas(this.project.w, this.project.h), w: img.width, h: img.height, m: { x: src.x, y: src.y, sx: src.s || 1, sy: src.s || 1, r: 0 }, moved: true };
    this.busyCel = cel; this._floatDraw(); this.emit('float');
  }
  async placeImage(blob) {
    const bmp = await createImageBitmap(blob), { w, h } = this.project, s = Math.min(w / bmp.width, h / bmp.height), img = makeCanvas(bmp.width * Math.min(1, s), bmp.height * Math.min(1, s));
    img.ctx.imageSmoothingQuality = 'high'; img.ctx.drawImage(bmp, 0, 0, img.width, img.height);
    await this.pasteDrawing({ img, x: w / 2, y: h / 2, s: Math.max(1, s) });
  }

  // ---------- playback ----------
  play() {
    if (this.playing) return; this.commitFloat();
    if (this.frame >= this.project.frames - 1) this.frame = 0;
    this.playing = true; this._t0 = null; this._shown = -1; this._past = 0; // seconds already played, so effects do not jump when the loop restarts
    this.emit('play');
  }
  pause() { if (!this.playing) return; this.playing = false; this.audio.stop(); this.emit('play'); this.emit('frame'); this.requestRender(); }
  toggle() { this.playing ? this.pause() : this.play(); }
  _tick(now) {
    if (!this.project) return;
    if (this.playing) {
      const p = this.project, dur = p.frames / p.fps;
      if (this._t0 == null) { this._t0 = now - this.frame / p.fps * 1000; this.audio.play(this.frame / p.fps); }
      let t = (now - this._t0) / 1000;
      if (t >= dur) {
        if (!this.loop) { this.frame = p.frames - 1; return this.pause(); }
        this._t0 = now; this._past += dur; t = 0; this.audio.play(0);
      }
      const f = Math.min(p.frames - 1, Math.floor(t * p.fps)), keep = new Set();
      let wait = false;
      for (let k = 0; k < Math.min(p.frames, 8); k++) for (const l of p.layers) if (l.visible) { const c = l.celAt((f + k) % p.frames); keep.add(c); if (!c.empty && !this.cels.get(c) && k === 0) wait = true; }
      if (f !== this._shown) this.cels.trim(keep);
      if (wait) { this._t0 += now - (this._lastTick || now); this._lastTick = now; return; } // hold until ready
      this._lastTick = now; this.clock = t;
      if (f !== this.frame) { this.frame = f; this.emit('playhead'); }
      const moving = fxActive(p.fx) || p.layers.some(l => l.wobble > 0);
      if (f !== this._shown || moving) { this._shown = f; this._render(t); }
      return;
    }
    if (this.fxPreview) { this.clock = (now / 1000) % Math.max(4, this.project.frames / this.project.fps); this._render(this.clock); return; }
    if (this._need) { this._need = false; this._render(null); }
  }
  requestRender() { this._need = true; }

  // ---------- view ----------
  _resize() {
    const el = this.canvas.parentElement, dpr = Math.min(2, devicePixelRatio || 1), w = el.clientWidth, h = el.clientHeight;
    if (!w || !h) return;
    const first = !this.vw, was = { w: this.vw, h: this.vh }; this.vw = w; this.vh = h; this.dpr = dpr;
    this.canvas.width = Math.round(w * dpr); this.canvas.height = Math.round(h * dpr);
    if (this.project) { if (first || this.fitted) this.fit(); else { this.view.x += (w - was.w) / 2; this.view.y += (h - was.h) / 2; } }
    if (this.project && !this.playing) this._render(null);
    if (!this.project) { this.g.setTransform(1, 0, 0, 1, 0, 0); this.g.fillStyle = '#585d65'; this.g.fillRect(0, 0, this.canvas.width, this.canvas.height); }
  }
  fit() {
    if (!this.project || !this.vw) return; const { w, h } = this.project, phone = isPhone(), side = phone ? 8 : 40, top = phone ? 8 : 28;
    const s = Math.min((this.vw - side * 2) / w, (this.vh - top * 2) / h);
    this.view = { s, r: 0, x: this.vw / 2, y: this.vh / 2, cx: w / 2, cy: h / 2 }; this.fitted = true; this.emit('view'); this.requestRender();
  }
  toDoc(px, py) { const v = this.view, dx = px - v.x, dy = py - v.y, c = Math.cos(-v.r), s = Math.sin(-v.r); return { x: (dx * c - dy * s) / v.s + v.cx, y: (dx * s + dy * c) / v.s + v.cy }; }
  toView(x, y) { const v = this.view, dx = (x - v.cx) * v.s, dy = (y - v.cy) * v.s, c = Math.cos(v.r), s = Math.sin(v.r); return { x: dx * c - dy * s + v.x, y: dx * s + dy * c + v.y }; }
  zoomAt(px, py, k, dr = 0, dx = 0, dy = 0) { // keeps the point under the fingers in place
    const v = this.view, d = this.toDoc(px, py);
    v.s = clamp(v.s * k, .04, 24); v.r += dr; v.cx = d.x; v.cy = d.y; v.x = px + dx; v.y = py + dy;
    this.fitted = false; this.emit('view'); this.requestRender();
  }

  _render(time) {
    const p = this.project, g = this.g, v = this.view, still = time == null;
    const on = this.onion.on && still && !this.fxPreview;
    compose(this.comp, p, this.cels, this.frame, { live: this.live, time: still ? null : time, onion: on ? { layer: this.layer, ...this.onion } : null });
    const img = still ? this.comp : applyFx(this.comp, p.fx, time + (this.playing ? this._past : 0), time * p.fps / p.frames);
    const d = this.dpr; g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#585d65'; g.fillRect(0, 0, this.canvas.width, this.canvas.height);
    g.setTransform(d * v.s * Math.cos(v.r), d * v.s * Math.sin(v.r), -d * v.s * Math.sin(v.r), d * v.s * Math.cos(v.r), d * v.x, d * v.y); g.translate(-v.cx, -v.cy);
    g.fillStyle = 'rgba(20,24,30,.28)'; const e = 3 / v.s; g.fillRect(-e / 3, -e / 3, p.w + e, p.h + e * 1.3);
    if (p.paper === 'none') { g.fillStyle = this._checks(); g.fillRect(0, 0, p.w, p.h); }
    g.imageSmoothingEnabled = v.s < 3; g.imageSmoothingQuality = v.s < .6 ? 'medium' : 'low';
    g.drawImage(img, 0, 0, p.w, p.h);
    if (still) this._overlay(g, d);
  }
  _checks() { if (!this._chk) { const c = makeCanvas(32, 32); c.ctx.fillStyle = '#fff'; c.ctx.fillRect(0, 0, 32, 32); c.ctx.fillStyle = '#dfe3e6'; c.ctx.fillRect(0, 0, 16, 16); c.ctx.fillRect(16, 16, 16, 16); this._chk = this.g.createPattern(c, 'repeat'); } return this._chk; }
  _overlay(g, d) {
    g.setTransform(d, 0, 0, d, 0, 0);
    const dash = path => { g.lineWidth = 3; g.strokeStyle = 'rgba(255,255,255,.9)'; g.setLineDash([]); path(); g.stroke(); g.lineWidth = 1.5; g.strokeStyle = '#2f6bdb'; g.setLineDash([6, 4]); path(); g.stroke(); g.setLineDash([]); };
    if (this.lasso?.length > 1) {
      if (this.tool === 'lassofill') { g.fillStyle = this.color + '66'; this._viewPath(g, this.lasso); g.fill(); }
      dash(() => this._viewPath(g, this.lasso));
    }
    if (this.float) {
      const c = this._corners(); dash(() => { g.beginPath(); c.box.forEach((q, i) => (i ? g.lineTo(q.x, q.y) : g.moveTo(q.x, q.y))); g.closePath(); });
      g.lineWidth = 2; g.strokeStyle = '#2f6bdb'; g.beginPath(); g.moveTo(c.top.x, c.top.y); g.lineTo(c.rot.x, c.rot.y); g.stroke();
      for (const q of [...c.box, c.rot]) { g.beginPath(); g.arc(q.x, q.y, q === c.rot ? 8 : 7, 0, 7); g.fillStyle = q === c.rot ? '#2f6bdb' : '#fff'; g.fill(); g.strokeStyle = q === c.rot ? '#fff' : '#2f6bdb'; g.stroke(); }
    }
    if (this.hover && !this.float && ['brush', 'eraser', 'shape'].includes(this.tool)) {
      const r = Math.max(1.5, this.activeBrush.size * this.unit * this.view.s / 2);
      g.lineWidth = 2.5; g.strokeStyle = 'rgba(255,255,255,.75)'; g.beginPath(); g.arc(this.hover.x, this.hover.y, r, 0, 7); g.stroke(); g.lineWidth = 1; g.strokeStyle = 'rgba(20,24,30,.9)'; g.stroke();
    }
  }
  _viewPath(g, pts) { g.beginPath(); pts.forEach((p, i) => { const q = this.toView(p.x, p.y); i ? g.lineTo(q.x, q.y) : g.moveTo(q.x, q.y); }); }
  _corners() {
    const { m, w, h } = this.float, c = Math.cos(m.r), s = Math.sin(m.r), at = (a, b) => { const x = a * w / 2 * m.sx, y = b * h / 2 * m.sy; return this.toView(m.x + x * c - y * s, m.y + x * s + y * c); };
    const box = [at(-1, -1), at(1, -1), at(1, 1), at(-1, 1)], top = { x: (box[0].x + box[1].x) / 2, y: (box[0].y + box[1].y) / 2 }, mid = this.toView(m.x, m.y), L = Math.hypot(top.x - mid.x, top.y - mid.y) || 1;
    return { box, top, mid, rot: { x: top.x + (top.x - mid.x) / L * 30, y: top.y + (top.y - mid.y) / L * 30 } };
  }

  // ---------- fingers, pen, mouse ----------
  _input(el) {
    const down = new Map(); let gest = null, tap = null, act = null;
    const pos = e => { const r = this._rect || el.getBoundingClientRect(); return { x: e.clientX - r.left, y: e.clientY - r.top }; };
    const pressure = e => (e.pointerType === 'pen' && e.pressure > 0 ? e.pressure : .5);
    const startGesture = () => {
      if (act) { act.cancel?.(); act = null; this.drawing = false; }
      const [a, b] = [...down.values()]; gest = b ? { a: { ...a }, b: { ...b } } : { a: { ...a } };
    };
    el.addEventListener('pointerdown', e => {
      if (!this.project) return; e.preventDefault(); this._rect = el.getBoundingClientRect(); this.emit('touchcanvas');
      try { el.setPointerCapture(e.pointerId); } catch { /* synthetic event */ }
      const q = pos(e);
      if (e.pointerType === 'pen' && !this.sawPen) { this.sawPen = true; if (!prefs.get('penAsked')) { prefs.set('penAsked', true); this.penOnly = true; prefs.set('penOnly', true); this.emit('pen'); this.say('Pen found. Fingers now only move the page. Change this in Help.'); } }
      if (e.pointerType === 'touch') {
        down.set(e.pointerId, q);
        if (!tap) tap = { t: e.timeStamp, n: 0, moved: false }; tap.n = Math.max(tap.n, down.size);
        if (down.size >= 2 || this.penOnly) { if (act && e.timeStamp - tap.t > 400 && down.size === 2 && !this.penOnly) { down.delete(e.pointerId); return; } startGesture(); return; }
      }
      if (act) return;
      if (this.playing) { this.pause(); return; }
      if (e.button === 1 || (e.button === 0 && this.spaceDown)) { act = this._panTool(q); act.id = e.pointerId; return; }
      if (e.button === 2 || (e.altKey && e.button === 0)) { act = this._pickTool(q); act.id = e.pointerId; return; }
      if (e.button > 0) return;
      act = this._begin(q, pressure(e), e); if (act) { act.id = e.pointerId; this.drawing = true; }
    });
    el.addEventListener('pointermove', e => {
      const q = pos(e);
      if (e.pointerType !== 'touch') { this.hover = q; if (!act && this.project) this.requestRender(); }
      if (down.has(e.pointerId)) {
        const old = down.get(e.pointerId); if (tap && gest && Math.hypot(q.x - (gest.a.x0 ?? old.x), q.y - (gest.a.y0 ?? old.y)) > 9) tap.moved = true;
        down.set(e.pointerId, q);
        if (gest) {
          const [a, b] = [...down.values()];
          if (b && gest.b) {
            const m0 = { x: (gest.a.x + gest.b.x) / 2, y: (gest.a.y + gest.b.y) / 2 }, m1 = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 };
            const d0 = Math.hypot(gest.b.x - gest.a.x, gest.b.y - gest.a.y) || 1, d1 = Math.hypot(b.x - a.x, b.y - a.y) || 1;
            let dr = Math.atan2(b.y - a.y, b.x - a.x) - Math.atan2(gest.b.y - gest.a.y, gest.b.x - gest.a.x); dr = Math.atan2(Math.sin(dr), Math.cos(dr));
            gest.sum = (gest.sum || 0) + Math.abs(m1.x - m0.x) + Math.abs(m1.y - m0.y) + Math.abs(d1 - d0); if (gest.sum > 14 && tap) tap.moved = true;
            if (!tap || tap.moved) this.zoomAt(m0.x, m0.y, d1 / d0, dr, m1.x - m0.x, m1.y - m0.y);
            gest.a = { ...a }; gest.b = { ...b };
          } else if (!b && !gest.b) { if (Math.hypot(a.x - gest.a.x, a.y - gest.a.y) > 3 && tap) tap.moved = true; this.zoomAt(gest.a.x, gest.a.y, 1, 0, a.x - gest.a.x, a.y - gest.a.y); gest.a = { ...a }; }
          return;
        }
      }
      if (act && act.id === e.pointerId) { const list = e.getCoalescedEvents?.() || []; for (const c of list.length ? list : [e]) act.move(pos(c), pressure(c), c); this.requestRender(); }
    });
    const up = e => {
      const had = down.delete(e.pointerId);
      if (act && act.id === e.pointerId) { const a = act; act = null; this.drawing = false; if (e.type === 'pointercancel') a.cancel?.(); else a.end?.(pos(e), e); }
      if (had && gest) { if (!down.size) gest = null; else startGesture(); }
      if (had && !down.size && tap) { if (!tap.moved && e.timeStamp - tap.t < 330 && e.type === 'pointerup') { if (tap.n === 2) this.history.undo(); if (tap.n === 3) this.history.redo(); } tap = null; }
      this.requestRender();
    };
    el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
    el.addEventListener('pointerleave', e => { if (e.pointerType !== 'touch') { this.hover = null; this.requestRender(); } });
    el.addEventListener('contextmenu', e => e.preventDefault());
    el.addEventListener('wheel', e => { e.preventDefault(); if (!this.project) return; const r = el.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      if (e.ctrlKey || !e.shiftKey && Math.abs(e.deltaX) < 1) this.zoomAt(x, y, Math.exp(-clamp(e.deltaY, -120, 120) * (e.ctrlKey ? .01 : .0022))); else this.zoomAt(x, y, 1, 0, -(e.deltaX || e.deltaY), e.deltaX ? -e.deltaY : 0); }, { passive: false });
  }
  _panTool(q) { let l = q; return { move: n => { this.zoomAt(l.x, l.y, 1, 0, n.x - l.x, n.y - l.y); l = n; } }; }
  _pickTool(q) { const go = n => { const d = this.toDoc(n.x, n.y); this.eyedrop(d.x, d.y); }; go(q); return { move: go }; }

  _begin(q, pr, e) {
    const t = this.tool, d = this.toDoc(q.x, q.y);
    if (t === 'hand') return this._panTool(q);
    if (t === 'pick') return { ...this._pickTool(q), end: () => this.setTool('brush') };
    if (t === 'move') return this._moveTool(q, d);
    if (!this.canDraw()) return null;
    if (t === 'fill') return { move() {}, end: n => { if (Math.hypot(n.x - q.x, n.y - q.y) < 14) { this.cels.load(this.cel).then(() => this.bucket(d.x, d.y)); } } };
    if (t === 'lassofill') { this.lasso = [d]; return { move: n => this._lassoAdd(n), end: () => { const l = this.lasso; this.lasso = null; this.useColor(); this.polygon(l); }, cancel: () => { this.lasso = null; } }; }
    const pen = e.pointerType === 'pen' && e.pressure > 0;
    if (t === 'shape') {
      const seed = (Math.random() * 1e9) | 0; let live = false;
      const draw = n => { if (live) this.cancelStroke(); const k = this.toDoc(n.x, n.y); if (!this.beginStroke({ ...this.brush, steady: 0 }, { seed, speedPress: false })) return; live = true; for (const s of shapePath(this.shape, d, k, this.shiftDown)) this.stroke.st.add(s.x, s.y, .5, s.t); this._liveUpdate(this.stroke.st.takeDirty()); this.requestRender(); };
      return { move: n => { this._shapeAt = n; if (!this._shapeQ) { this._shapeQ = requestAnimationFrame(() => { this._shapeQ = 0; if (this._shapeAt) draw(this._shapeAt); }); } },
        end: n => { cancelAnimationFrame(this._shapeQ); this._shapeQ = 0; this._shapeAt = null; if (Math.hypot(n.x - q.x, n.y - q.y) < 3) return live && this.cancelStroke(); draw(n); this.useColor(); this.endStroke(); }, cancel: () => { this._shapeAt = null; if (live) this.cancelStroke(); } };
    }
    if (!this.beginStroke(this.activeBrush, { erase: t === 'eraser', speedPress: !pen })) return null;
    this.moveStroke(d.x, d.y, pr, e.timeStamp);
    return { move: (n, p, ev) => { const k = this.toDoc(n.x, n.y); this.moveStroke(k.x, k.y, p, ev.timeStamp); }, end: () => { if (t === 'brush') this.useColor(); this.endStroke(); }, cancel: () => this.cancelStroke() };
  }
  _lassoAdd(n) { const k = this.toDoc(n.x, n.y), l = this.lasso.at(-1); if (Math.hypot(k.x - l.x, k.y - l.y) * this.view.s > 2) this.lasso.push(k); }
  _moveTool(q, d) {
    const f = this.float;
    if (f) {
      const c = this._corners(), near = p => Math.hypot(p.x - q.x, p.y - q.y) < HANDLE + 9, m = { ...f.m };
      if (near(c.rot)) { const a0 = Math.atan2(q.y - c.mid.y, q.x - c.mid.x); return { move: n => { let r = m.r + Math.atan2(n.y - c.mid.y, n.x - c.mid.x) - a0; if (this.shiftDown) r = Math.round(r / .2618) * .2618; this.floatSet({ r }); } }; }
      const i = c.box.findIndex(near);
      if (i >= 0) { const d0 = Math.hypot(q.x - c.mid.x, q.y - c.mid.y) || 1; return { move: n => { const k = Math.max(.03, Math.hypot(n.x - c.mid.x, n.y - c.mid.y) / d0); this.floatSet({ sx: m.sx * k, sy: m.sy * k }); } }; }
      if (inside(q, c.box)) return { move: n => { const k = this.toDoc(n.x, n.y); this.floatSet({ x: m.x + k.x - d.x, y: m.y + k.y - d.y }); } };
      this.commitFloat(); return null;
    }
    if (!this.canDraw()) return null;
    this.lasso = [d];
    return { move: n => this._lassoAdd(n), end: () => { const l = this.lasso; this.lasso = null; this.cels.load(this.cel).then(() => this.lift(l.length > 5 ? l : null)); }, cancel: () => { this.lasso = null; } };
  }
}

function tracePath(g, pts) {
  g.beginPath(); const n = pts.length, mid = (a, b) => [(a.x + b.x) / 2, (a.y + b.y) / 2];
  g.moveTo(...mid(pts[n - 1], pts[0]));
  for (let i = 0; i < n; i++) g.quadraticCurveTo(pts[i].x, pts[i].y, ...mid(pts[i], pts[(i + 1) % n]));
  g.closePath();
}
function inside(p, poly) { let r = false; for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) { const a = poly[i], b = poly[j]; if ((a.y > p.y) !== (b.y > p.y) && p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x) r = !r; } return r; }
export function shapePath(kind, a, b, even) {
  let w = b.x - a.x, h = b.y - a.y; const out = [], put = (x, y) => out.push({ x, y, t: out.length * 6 });
  if (even && kind !== 'line') { const m = Math.max(Math.abs(w), Math.abs(h)); w = m * Math.sign(w || 1); h = m * Math.sign(h || 1); }
  if (kind === 'line') { if (even) { const r = Math.round(Math.atan2(h, w) / .2618) * .2618, l = Math.hypot(w, h); w = Math.cos(r) * l; h = Math.sin(r) * l; } for (let i = 0; i <= 24; i++) put(a.x + w * i / 24, a.y + h * i / 24); }
  else if (kind === 'ellipse') for (let i = 0; i <= 74; i++) { const t = i / 72 * 6.2832 - 1.9; put(a.x + w / 2 + Math.cos(t) * w / 2, a.y + h / 2 + Math.sin(t) * h / 2); }
  else { const c = [[0, 0], [1, 0], [1, 1], [0, 1], [0, 0]]; for (let k = 0; k < 4; k++) for (let i = 0; i <= 14; i++) put(a.x + w * (c[k][0] + (c[k + 1][0] - c[k][0]) * i / 14), a.y + h * (c[k][1] + (c[k + 1][1] - c[k][1]) * i / 14)); }
  return out;
}
export { Project };
