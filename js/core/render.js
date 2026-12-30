// Puts the layers of one frame together.
import { makeCanvas } from './util.js';
import { wobble } from './fx.js';

let group, tintCache = new Map();
const temp = (w, h) => { if (!group || group.width !== w || group.height !== h) group = makeCanvas(w, h); return group; };

function tinted(cel, canvas, color) { // a drawing recoloured for onion skin
  const key = cel.id + ':' + cel.ver + color;
  let c = tintCache.get(key);
  if (c) return c;
  const s = Math.min(1, 720 / Math.max(canvas.width, canvas.height));
  c = makeCanvas(canvas.width * s, canvas.height * s);
  const g = c.ctx; g.drawImage(canvas, 0, 0, c.width, c.height);
  g.globalCompositeOperation = 'source-atop'; g.globalAlpha = .82; g.fillStyle = color; g.fillRect(0, 0, c.width, c.height);
  tintCache.set(key, c);
  if (tintCache.size > 12) tintCache.delete(tintCache.keys().next().value);
  return c;
}

// o: { time, wobble, live:{cel,canvas}, onion:{layer,before,after,opacity}, paper, only }
// Returns the list of drawings that are still loading (empty when the frame is complete).
export function compose(target, project, store, f, o = {}) {
  const { width: w, height: h } = target, g = target.ctx, missing = [];
  const variant = o.time == null ? 0 : Math.floor(o.time * 7 + 1e-6) % 3;
  const source = layer => {
    const cel = layer.celAt(f);
    if (o.live && o.live.cel === cel) return o.live.canvas;
    if (cel.empty) return null;
    const c = store.get(cel);
    if (!c) { missing.push(cel); return null; }
    return layer.wobble > 0 && o.time != null ? wobble(cel, c, layer.wobble, (variant + cel.start) % 3) : c;
  };
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  g.clearRect(0, 0, w, h);
  if (o.paper !== false && project.paper !== 'none') { g.fillStyle = project.paper; g.fillRect(0, 0, w, h); }
  let base = null;
  for (const layer of project.layers) {
    if (o.only && o.only !== layer) continue;
    if (!layer.clip) base = layer;
    if (!layer.visible || (layer.clip && base && !base.visible)) continue;
    if (o.onion && o.onion.layer === layer && !layer.still && !['lighter', 'screen'].includes(layer.blend)) { // a light layer would tint the whole page
      const i = layer.indexAt(f), { before, after, opacity } = o.onion;
      for (let k = Math.max(before, after); k >= 1; k--) for (const [n, max, col] of [[i - k, before, '#e0453a'], [i + k, after, '#2f8f5b']]) {
        if (k > max || n < 0 || n >= layer.cels.length) continue;
        const cel = layer.cels[n]; if (cel.empty) continue;
        const c = store.get(cel); if (!c) { missing.push(cel); continue; }
        g.globalAlpha = opacity * (1 - (k - 1) / (max + .5));
        g.drawImage(tinted(cel, c, col), 0, 0, w, h);
      }
      g.globalAlpha = 1;
    }
    let src = source(layer);
    if (!src) continue;
    if (layer.clip && base && base !== layer) {
      const under = source(base); if (!under) continue;
      const t = temp(w, h), k = t.ctx;
      k.globalCompositeOperation = 'copy'; k.drawImage(src, 0, 0, w, h);
      k.globalCompositeOperation = 'destination-in'; k.drawImage(under, 0, 0, w, h);
      src = t;
    }
    g.globalAlpha = layer.opacity; g.globalCompositeOperation = layer.blend;
    g.drawImage(src, 0, 0, w, h);
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
  }
  return missing;
}
