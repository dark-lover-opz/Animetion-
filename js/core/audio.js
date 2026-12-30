// The sound of the animation: one music track, plus spoken lines that start at their own frame.
const heard = new WeakMap(); // blob -> decoded sound, so undo and redo do not decode again
export class AudioTrack {
  constructor(app) { this.app = app; this.buffer = null; this.peaks = null; this.nodes = []; app.on('structure', () => this.lines()); }
  ctx() { return this._c ||= new (window.AudioContext || window.webkitAudioContext)(); }
  get has() { return !!this.buffer || !!this.app.project?.voices.length; }
  async load() {
    this.stop(); this.buffer = this.peaks = null;
    const a = this.app.project.audio;
    if (a) {
      this.buffer = await this.ctx().decodeAudioData(await a.blob.arrayBuffer());
      const d = this.buffer.getChannelData(0), per = Math.floor(this.buffer.sampleRate / 50);
      this.peaks = new Float32Array(Math.ceil(d.length / per));
      for (let i = 0; i < this.peaks.length; i++) { let m = 0; for (let k = i * per; k < Math.min(d.length, (i + 1) * per); k += 4) m = Math.max(m, Math.abs(d[k])); this.peaks[i] = m; }
    }
    await this.lines(); this.app.emit('audio');
  }
  // Gets the spoken lines ready to play.
  async lines() {
    for (const v of this.app.project?.voices || []) if (!heard.has(v.blob)) try { heard.set(v.blob, await this.ctx().decodeAudioData(await v.blob.arrayBuffer())); } catch (e) { console.warn('Voice line could not be read', e); }
  }
  // Starts every sound that is heard between `from` and `to` (seconds in the animation), at time `at` of `c`.
  _start(c, at, from, to) {
    const out = [], p = this.app.project, put = (buf, t0, vol) => {
      const skip = Math.max(0, from - t0), wait = Math.max(0, t0 - from), len = Math.min(buf.duration - skip, to - from - wait); if (len <= 0) return;
      const n = c.createBufferSource(), g = c.createGain(); n.buffer = buf; g.gain.value = vol; n.connect(g); g.connect(c.destination); n.start(at + wait, skip, len); out.push(n);
    };
    if (this.buffer) put(this.buffer, 0, p.audio?.vol ?? 1);
    for (const v of p.voices) if (heard.has(v.blob)) put(heard.get(v.blob), v.start / p.fps, v.vol ?? 1);
    return out;
  }
  play(from) {
    this.stop(); if (!this.has) return;
    const c = this.ctx(), p = this.app.project; c.resume(); this.nodes = this._start(c, c.currentTime, from, p.frames / p.fps);
  }
  stop() { for (const n of this.nodes) try { n.stop(); } catch { /* already stopped */ } this.nodes = []; }
  // All sound that fits the animation, ready to be put in the video.
  async render(seconds) {
    await this.lines();
    const rate = 48000, off = new OfflineAudioContext(2, Math.max(1, Math.round(seconds * rate)), rate), loop = this.app.project.frames / this.app.project.fps;
    for (let t = 0; t < seconds - 1e-3; t += loop) this._start(off, t, 0, loop);
    return off.startRendering();
  }
}
