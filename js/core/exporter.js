// Turns the project into a video, GIF or picture files.
import { makeCanvas, toBlob, clamp } from './util.js';
import { compose } from './render.js';
import { applyFx } from './fx.js';
import { makeZip } from './zip.js';

const even = v => Math.max(2, Math.round(v / 2) * 2);
export function outSize(p, target) { // target = length of the short side, or 0 for the original
  const s = target ? target / Math.min(p.w, p.h) : 1;
  return [even(p.w * s), even(p.h * s)];
}
async function drawFrame(app, buf, f, t, o = {}) {
  const p = app.project;
  await Promise.all(p.layers.filter(l => l.visible).map(l => app.cels.load(l.celAt(f))));
  compose(buf, p, app.cels, f, { time: t, paper: o.paper, only: o.only });
  await app.cels.trim(new Set(p.layers.map(l => l.celAt(f))));
  return o.fx === false ? buf : applyFx(buf, p.fx, t + (o.past || 0), t * p.fps / p.frames, o.paper === false);
}
const check = o => { if (o.cancelled?.()) throw new DOMException('Cancelled', 'AbortError'); };
const breathe = () => new Promise(r => setTimeout(r));

async function videoConfig(w, h, fps, bitrate) {
  if (!('VideoEncoder' in window)) return null;
  const list = [['avc1.640033', 'avc'], ['avc1.640028', 'avc'], ['avc1.4d0028', 'avc'], ['avc1.42e028', 'avc'], ['avc1.42001f', 'avc'], ['vp09.00.40.08', 'vp9']];
  for (const [codec, box] of list) {
    const c = { codec, width: w, height: h, framerate: fps, bitrate, ...(box === 'avc' ? { avc: { format: 'avc' } } : {}) };
    try { if ((await VideoEncoder.isConfigSupported(c)).supported) return { c, box }; } catch { /* try the next one */ }
  }
  return null;
}
async function audioConfig(rate, ch) {
  if (!('AudioEncoder' in window)) return null;
  for (const [codec, box] of [['mp4a.40.2', 'aac'], ['opus', 'opus']]) {
    const c = { codec, sampleRate: rate, numberOfChannels: ch, bitrate: 160000 };
    try { if ((await AudioEncoder.isConfigSupported(c)).supported) return { c, box }; } catch { /* next */ }
  }
  return null;
}

export async function exportVideo(app, o) {
  const p = app.project, [w, h] = outSize(p, o.size), fps = o.fps || 30, loops = o.loops || 1;
  const dur = p.frames / p.fps, total = Math.max(1, Math.round(dur * loops * fps));
  const buf = makeCanvas(p.w, p.h), last = makeCanvas(w, h, { alpha: false });
  last.ctx.imageSmoothingQuality = 'high';
  const draw = async i => {
    const t = (i / fps) % dur, f = Math.min(p.frames - 1, Math.floor(t * p.fps + 1e-4));
    last.ctx.fillStyle = '#ffffff'; last.ctx.fillRect(0, 0, w, h);
    last.ctx.drawImage(await drawFrame(app, buf, f, t, { fx: o.fx, past: i / fps - t }), 0, 0, w, h);
  };
  const vid = await videoConfig(w, h, fps, clamp(w * h * fps * .22, 3e6, 28e6));
  const sound = o.audio !== false && app.audio.buffer ? await app.audio.render(total / fps) : null;
  if (!vid) return recordVideo(app, last, draw, total, fps, sound, o);

  const { Muxer, ArrayBufferTarget } = await import('../../vendor/mp4-muxer.mjs');
  const aud = sound && await audioConfig(sound.sampleRate, sound.numberOfChannels);
  const mux = new Muxer({
    target: new ArrayBufferTarget(), fastStart: 'in-memory', firstTimestampBehavior: 'offset',
    video: { codec: vid.box, width: w, height: h, frameRate: fps },
    ...(aud ? { audio: { codec: aud.box, sampleRate: sound.sampleRate, numberOfChannels: sound.numberOfChannels } } : {}),
  });
  let fail = null;
  const enc = new VideoEncoder({ output: (c, m) => mux.addVideoChunk(c, m), error: e => { fail = e; } });
  enc.configure(vid.c);
  try {
    for (let i = 0; i < total; i++) {
      check(o); if (fail) throw fail;
      await draw(i);
      const vf = new VideoFrame(last, { timestamp: Math.round(i * 1e6 / fps), duration: Math.round(1e6 / fps) });
      enc.encode(vf, { keyFrame: i % (fps * 2) === 0 }); vf.close();
      while (enc.encodeQueueSize > 6) await new Promise(r => setTimeout(r, 4));
      o.progress?.((i + 1) / total); if (i % 3 === 0) await breathe();
    }
    await enc.flush(); if (fail) throw fail;
  } finally { if (enc.state !== 'closed') enc.close(); }
  if (aud) {
    const ae = new AudioEncoder({ output: (c, m) => mux.addAudioChunk(c, m), error: e => { fail = e; } });
    ae.configure(aud.c);
    const N = 4096, ch = sound.numberOfChannels;
    for (let i = 0; i < sound.length; i += N) {
      const n = Math.min(N, sound.length - i), d = new Float32Array(n * ch);
      for (let c = 0; c < ch; c++) d.set(sound.getChannelData(c).subarray(i, i + n), c * n);
      const ad = new AudioData({ format: 'f32-planar', sampleRate: sound.sampleRate, numberOfFrames: n, numberOfChannels: ch, timestamp: Math.round(i * 1e6 / sound.sampleRate), data: d });
      ae.encode(ad); ad.close();
    }
    await ae.flush(); ae.close(); if (fail) throw fail;
  }
  mux.finalize();
  return { blob: new Blob([mux.target.buffer], { type: 'video/mp4' }), ext: 'mp4', codec: vid.c.codec, sound: aud?.box || null };
}

// Older browsers: play the clip once and record it.
async function recordVideo(app, canvas, draw, total, fps, sound, o) {
  if (!window.MediaRecorder) throw new Error('This browser cannot make videos. Save as GIF or pictures instead, or open the studio in Chrome.');
  const type = ['video/mp4', 'video/webm;codecs=vp9', 'video/webm'].find(t => MediaRecorder.isTypeSupported(t));
  const stream = canvas.captureStream(fps);
  let ac, node;
  if (sound) { ac = new AudioContext(); const d = ac.createMediaStreamDestination(); node = ac.createBufferSource(); node.buffer = sound; node.connect(d); stream.addTrack(d.stream.getAudioTracks()[0]); }
  const rec = new MediaRecorder(stream, { mimeType: type, videoBitsPerSecond: 12e6 }), parts = [];
  rec.ondataavailable = e => parts.push(e.data);
  const stopped = new Promise(r => { rec.onstop = r; });
  await draw(0); rec.start(); node?.start();
  const t0 = performance.now();
  try {
    for (let i = 0; i < total; i++) { check(o); await draw(i); o.progress?.((i + 1) / total); const wait = t0 + (i + 1) * 1000 / fps - performance.now(); await new Promise(r => setTimeout(r, Math.max(0, wait))); }
  } finally { rec.stop(); await stopped; ac?.close(); }
  return { blob: new Blob(parts, { type }), ext: type.startsWith('video/mp4') ? 'mp4' : 'webm', codec: type, sound: null };
}

export async function exportGif(app, o) {
  const { GIFEncoder, quantize, applyPalette } = await import('../../vendor/gifenc.esm.js');
  const p = app.project, [w, h] = outSize(p, o.size || Math.min(480, Math.min(p.w, p.h))), fps = o.fps || Math.min(15, p.fps), dur = p.frames / p.fps, total = Math.max(1, Math.round(dur * fps));
  const buf = makeCanvas(p.w, p.h), c = makeCanvas(w, h, { willReadFrequently: true }), gif = GIFEncoder();
  for (let i = 0; i < total; i++) {
    check(o);
    const t = i / fps, f = Math.min(p.frames - 1, Math.floor(t * p.fps + 1e-4));
    c.ctx.fillStyle = '#ffffff'; c.ctx.fillRect(0, 0, w, h);
    c.ctx.drawImage(await drawFrame(app, buf, f, t, { fx: o.fx }), 0, 0, w, h);
    const { data } = c.ctx.getImageData(0, 0, w, h), pal = quantize(data, 256);
    gif.writeFrame(applyPalette(data, pal), w, h, { palette: pal, delay: Math.round(1000 / fps) });
    o.progress?.((i + 1) / total); await breathe();
  }
  gif.finish();
  return { blob: new Blob([gif.bytes()], { type: 'image/gif' }), ext: 'gif' };
}

// One PNG per frame, for After Effects. Can leave the paper see-through.
export async function exportPngs(app, o) {
  const p = app.project, buf = makeCanvas(p.w, p.h), files = [], fps = o.fx === false ? p.fps : (o.fps || 30), dur = p.frames / p.fps, total = Math.max(1, Math.round(dur * fps));
  const c = makeCanvas(p.w, p.h);
  for (let i = 0; i < total; i++) {
    check(o);
    const t = i / fps, f = Math.min(p.frames - 1, Math.floor(t * p.fps + 1e-4));
    c.ctx.clearRect(0, 0, p.w, p.h);
    c.ctx.drawImage(await drawFrame(app, buf, f, t, { fx: o.fx, paper: o.clear ? false : undefined }), 0, 0);
    files.push({ name: `frame_${String(i + 1).padStart(4, '0')}.png`, blob: await toBlob(c) });
    o.progress?.((i + 1) / total);
  }
  return { blob: await makeZip(files), ext: 'zip', fps };
}
export async function exportStill(app, o) {
  const p = app.project, buf = makeCanvas(p.w, p.h);
  const r = await drawFrame(app, buf, app.frame, app.frame / p.fps, { fx: o.fx, paper: o.clear ? false : undefined });
  const c = makeCanvas(p.w, p.h); c.ctx.drawImage(r, 0, 0);
  return { blob: await toBlob(c), ext: 'png' };
}
