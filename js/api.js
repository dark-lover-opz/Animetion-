// Draw from code with the same brushes a hand uses. Open the browser console and type `studio`.
//   studio.on('Lines', 0).stroke([[100,100],[300,220]], { brush: 'rough', color: '#1b2a6b', size: 9 })
import { Layer, Cel, Project } from './core/doc.js';
import { hash } from './core/util.js';
import { placeLine } from './voice/voices.js';

export function makeApi(app) {
  const find = name => typeof name === 'string' ? app.project.layers.find(l => l.name === name) : app.project.layers[name];
  let seed = 1;
  const pen = {
    // Chooses the layer and frame that the next marks go on. Makes the drawing if it is not there yet.
    on(layer, frame = 0) {
      const l = find(layer); if (!l) throw new Error('No layer called ' + layer);
      app.layerId = l.id;
      while (app.project.frames <= frame) app.project.frames++;
      if (!l.still && !l.cels.some(c => c.start === frame)) { l.cels.push(new Cel(frame)); l.cels.sort((a, b) => a.start - b.start); }
      app.frame = frame; return pen;
    },
    // points: [x, y] or [x, y, pressure 0-1]
    stroke(points, { brush = 'rough', color = '#12151c', size, opacity, seed: s = seed++, erase = false, inside = false, ...rest } = {}) {
      const base = [...app.brushes, ...app.erasers].find(b => b.id === brush); if (!base) throw new Error('No brush called ' + brush);
      const b = { ...base, steady: 0, ...rest }; if (size) b.size = size / app.unit; if (opacity != null) b.opacity = opacity;
      const was = app.layer.alphaLock; if (inside) app.layer.alphaLock = true;
      if (app.beginStroke(b, { erase, seed: s, color, speedPress: false })) { points.forEach(([x, y, p = .5], i) => app.stroke.st.add(x, y, p, i * 8)); app.endStroke(); }
      app.layer.alphaLock = was; return pen;
    },
    shape(points, color, { erase = false, inside = false } = {}) { const l = app.layer, was = l.alphaLock; if (inside) l.alphaLock = true; app.polygon(points.map(([x, y]) => ({ x, y })), color, erase); l.alphaLock = was; return pen; },
    bucket(x, y, color, opt) { app.bucket(x, y, color, opt); return pen; },
  };
  // Spoken lines from code: await studio.voice.say('Wait for me!', { voice: 'Young man', frame: 12 })
  const voice = {
    list: () => app.voices.list(),
    open: file => app.voices.fromFile(file), // a .voice file
    async say(text, { voice: who, frame = app.frame, fit = true, vol = 1, ...o } = {}) {
      const v = who ? await app.voices.find(who) : (await app.voices.list())[0], r = await app.voices.make(v, text, o);
      const l = placeLine(app, { ...r, text, who: v.name, voice: v.id, speed: o.speed ?? 1, seed: o.seed ?? 1, vol }, { frame, fit }); await app.audio.lines(); return l;
    },
  };
  return {
    app, ...pen, hash, voice,
    // Starts a project and lets fn draw it. No undo steps are kept for scripted marks.
    async make({ name, w = 720, h = 720, fps = 8, paper = '#ffffff', layers, fx = {} }, fn) {
      const p = new Project({ name, w, h, fps, paper });
      p.layers = layers.map(([n, props]) => new Layer(n, props)); Object.assign(p.fx, fx);
      await app.setProject(p, { fresh: true });
      app.quiet = true;
      try { await fn(pen, p); } finally { app.quiet = false; }
      app.frame = 0; app.layerId = p.layers.at(-1).id; app.emit('structure'); app.emit('frame'); app.touched(); app.requestRender();
      return p;
    },
  };
}
