// One music or voice track that plays along with the animation.
export class AudioTrack {
  constructor(app) { this.app = app; this.buffer = null; this.peaks = null; }
  ctx() { return this._c ||= new (window.AudioContext || window.webkitAudioContext)(); }
  async load() {
    this.stop(); this.buffer = this.peaks = null;
    const a = this.app.project.audio;
    if (a) {
      this.buffer = await this.ctx().decodeAudioData(await a.blob.arrayBuffer());
      const d = this.buffer.getChannelData(0), per = Math.floor(this.buffer.sampleRate / 50);
      this.peaks = new Float32Array(Math.ceil(d.length / per));
      for (let i = 0; i < this.peaks.length; i++) { let m = 0; for (let k = i * per; k < Math.min(d.length, (i + 1) * per); k += 4) m = Math.max(m, Math.abs(d[k])); this.peaks[i] = m; }
    }
    this.app.emit('audio');
  }
  play(from) {
    this.stop(); if (!this.buffer) return;
    const c = this.ctx(); c.resume(); if (from >= this.buffer.duration) return;
    this.node = c.createBufferSource(); this.node.buffer = this.buffer; this.node.connect(c.destination); this.node.start(0, from);
  }
  stop() { try { this.node?.stop(); } catch { /* already stopped */ } this.node = null; }
  // The part of the track that fits the animation, ready to be put in the video.
  async render(seconds) {
    const rate = 48000, off = new OfflineAudioContext(2, Math.max(1, Math.round(seconds * rate)), rate), loop = this.app.project.frames / this.app.project.fps;
    for (let t = 0; t < seconds - 1e-3; t += loop) { const n = off.createBufferSource(); n.buffer = this.buffer; n.connect(off.destination); n.start(t, 0, loop); }
    return off.startRendering();
  }
}
