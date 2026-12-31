// The Telegram bot works in the studio while you watch. The bot opens the page with
//   #bot=https://address-of-the-bot&s=story
// and sends every step of its work. Here the pen traces the lines, the colour goes in, and every drawing gets its place on the timeline.
import { Layer, Cel, Project } from './core/doc.js';
import { el } from './ui/icons.js';

const W = 1080, H = 522, FPS = 12, calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const hash = new URLSearchParams(location.hash.slice(1).replace(/\?tgWebApp/g, '&tgWebApp')), next = () => new Promise(k => requestAnimationFrame(k)), wait = t => new Promise(k => setTimeout(k, t));
const unpack = async s => { const b = Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/')), c => c.charCodeAt(0)); return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).text(); };

// finds the lines of a drawing and gives them back as pen strokes, the long ones first
export function lines(img, max = 240) {
  const w = 540, h = 261, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: true }); g.filter = 'blur(1px)'; g.drawImage(img, 0, 0, w, h);
  const a = g.getImageData(0, 0, w, h).data, l = new Float32Array(w * h), m = new Float32Array(w * h), dir = new Uint8Array(w * h);
  for (let i = 0; i < l.length; i++) l[i] = a[i * 4] * .3 + a[i * 4 + 1] * .59 + a[i * 4 + 2] * .11;
  for (let y = 1; y < h - 1; y++) for (let x = 1; x < w - 1; x++) { const k = y * w + x, gx = l[k + 1] - l[k - 1] + .5 * (l[k + 1 - w] - l[k - 1 - w] + l[k + 1 + w] - l[k - 1 + w]), gy = l[k + w] - l[k - w] + .5 * (l[k + w - 1] - l[k - w - 1] + l[k + w + 1] - l[k - w + 1]); m[k] = Math.hypot(gx, gy); dir[k] = Math.round(((Math.atan2(gy, gx) + Math.PI) / Math.PI * 4)) % 4; }
  const D = [1, w + 1, w, w - 1], on = new Uint8Array(w * h); for (let y = 2; y < h - 2; y++) for (let x = 2; x < w - 2; x++) { const k = y * w + x, d = D[dir[k]]; if (m[k] > 26 && m[k] >= m[k - d] && m[k] > m[k + d]) on[k] = m[k] > 58 ? 2 : 1; }
  const N = [1, -1, w, -w, w + 1, w - 1, -w + 1, -w - 1], out = [], go = k => { const p = []; let last = 0; for (;;) { on[k] = 0; p.push(k); let b = 0, s = -9; for (const n of N) if (on[k + n]) { const q = (n === last ? 2 : 0) + m[k + n] / 200; if (q > s) { s = q; b = n; } } if (!b) return p; k += b; last = b; } };
  for (let k = 0; k < on.length; k++) if (on[k] === 2) { const p = go(k); on[k] = 1; const q = go(k); const z = [...q.reverse(), ...p.slice(1)]; if (z.length > 11) out.push(z); }
  out.sort((p, q) => q.length - p.length); const s = W / w;
  return out.slice(0, max).map(p => { const n = p.length; return p.filter((_, i) => i % 4 === 0 || i === n - 1).map((k, i, z) => [(k % w + .5) * s, ((k / w | 0) + .5) * s, .35 + .4 * Math.sin(Math.PI * (i + .5) / z.length)]); });
}

export async function bot(app, studio, dlg) {
  let base; try { base = new URL(hash.get('bot')); } catch { return false; } if (base.protocol !== 'https:' && base.hostname !== '127.0.0.1') return false;
  const who = hash.get('tgWebAppData') || '', bar = el('div', { class: 'bot', role: 'status', 'aria-live': 'polite', hidden: '' }), b = el('b'), s = el('span'); bar.append(b, s); document.getElementById('stage').append(bar); const tell = (x, y = '') => { bar.hidden = false; b.textContent = x; s.textContent = y; };
  let P, at = [];
  const add = (layer, f, empty) => { const l = app.project.layers.find(q => q.name === layer); let c = l.cels.find(q => q.start === f); if (!c) { c = new Cel(f); l.cels.push(c); l.cels.sort((p, q) => p.start - q.start); } return c; };
  const all = { x0: 0, y0: 0, x1: W, y1: H }, pic = d => new Promise((k, n) => { const i = new Image(); i.onload = () => k(i); i.onerror = n; i.src = 'data:image/jpeg;base64,' + d; });
  const step = {
    async plan(o) {
      P = o; at = o.shots.map(q => Math.round(q.at * o.sec * FPS)); const p = new Project({ name: 'Bot film', w: W, h: H, fps: FPS, paper: '#f2ebee' }); p.layers = [new Layer('Colour'), new Layer('Lines')]; p.frames = Math.max(2, Math.round(o.sec * FPS));
      await app.setProject(p, { fresh: true }); app.quiet = true; app.emit('structure'); app.fit(); tell(`I read your story: ${o.shots.length} shots, ${o.sec} seconds`, o.odd.length ? 'Not sure about: ' + o.odd.join(' / ') : ''); await wait(700);
    },
    shot(o) { },
    async pictures(o) {
      const q = P.shots[o.i], end = at[o.i + 1] ?? app.project.frames, len = Math.max(1, end - at[o.i]), L = await Promise.all(o.pics.map(pic)), n = Math.min(L.length, len), name = `Shot ${o.i + 1} of ${P.shots.length}: ${q.name}`;
      tell(name, 'Drawing the lines'); studio.on('Colour', at[o.i]); app.emit('structure'); studio.on('Lines', at[o.i]); app.emit('structure'); app.emit('frame');
      const S = lines(L[0]), per = calm ? 999 : Math.max(2, Math.ceil(S.length / 70)); for (let i = 0; i < S.length;) { const t = performance.now(); for (let k = 0; k < per && i < S.length && performance.now() - t < 24; k++) studio.stroke(S[i++], { brush: 'pen', color: '#1c1230', size: 3.4 }); await next(); }
      tell(name, 'Putting in the colour'); studio.on('Colour', at[o.i]); const K = calm ? 1 : 22; for (let k = 1; k <= K; k++) { const e = k / K * (W + 90) - 45; app.paint(all, g => { g.beginPath(); g.moveTo(0, 0); g.lineTo(e + 45, 0); for (let j = 1; j <= 8; j++) g.lineTo(e + 45 - 90 * j / 8 + (j % 2 ? 16 : -12), H * j / 8); g.lineTo(0, H); g.closePath(); g.clip(); g.drawImage(L[0], 0, 0, W, H); }); await next(); }
      if (n > 1) { tell(name, `${n} drawings on the timeline`); add('Lines', at[o.i] + Math.max(1, Math.round(len / n))); for (let k = 1; k < n; k++) { const f = at[o.i] + Math.round(k * len / n); studio.on('Colour', f); app.paint(all, g => g.drawImage(L[Math.floor(k * L.length / n)], 0, 0, W, H)); app.emit('structure'); app.emit('frame'); app.requestRender(); await wait(calm ? 0 : 70); } }
    },
    sound() { tell('Putting in the sounds and the music', 'The strongest part of the music goes on the biggest hit'); },
    wave() { }, send() { tell('Sending the film to your chat'); },
    done() { app.quiet = false; app.touched(); app.setFrame(0); tell('Finished. The film with sound is in your chat', 'Here you see the drawings. You can change them in the studio.'); app.play(); setTimeout(() => { bar.hidden = true; }, 9000); },
    fail(o) { app.quiet = false; tell(hash.get('v') ? 'I could not draw this video' : 'The film could not be made', o.why || 'Try again with something shorter.'); },
  };
  // a video: every drawing that the bot makes comes with its own pen strokes
  let Z = null, hist = -1;
  step.open = () => tell('Opening your video');
  step.look = async o => { const k = 1080 / Math.max(o.W, o.H), w = Math.round(o.W * k), h = Math.round(o.H * k); Z = { ...o, w, h }; hist = -1; const p = new Project({ name: 'Bot drawing', w, h, fps: o.rate, paper: '#f2ebee' }); p.layers = [new Layer('Colour'), new Layer('Lines')]; p.frames = Math.max(2, Math.round(o.sec * o.rate)); await app.setProject(p, { fresh: true }); app.quiet = true; app.emit('structure'); app.fit(); tell(`I looked at every picture: ${o.shots.length} ${o.shots.length === 1 ? 'shot' : 'shots'}, ${o.drawings} different drawings`, 'Now I draw them'); await wait(900); };
  step.drawing = async o => { const { w, h } = Z, box = { x0: 0, y0: 0, x1: w, y1: h }, img = await pic(o.clean), first = o.shot !== hist; hist = o.shot; tell(`Drawing ${o.k + 1} of ${o.of}, shot ${o.shot + 1} of ${Z.shots.length}`, first ? `The lines: ${o.S.length} pen strokes` : o.S.length ? `${o.S.length} pen strokes` : 'Only with paint, to save time'); const S = o.S.map(([c, p]) => ({ c: `rgb(${c})`, h: '#' + c.map(v => v.toString(16).padStart(2, '0')).join(''), p: p.map(([x, y], i, z) => [x / 9999 * w, y / 9999 * h, .3 + .5 * Math.sin(Math.PI * (i + .5) / z.length)]) }));
    studio.on('Colour', o.i); studio.on('Lines', o.i); app.emit('structure'); app.emit('frame');
    if (first && !calm) { const per = Math.max(3, Math.ceil(S.length / 80)); for (let i = 0; i < S.length;) { const t = performance.now(); for (let k = 0; k < per && i < S.length && performance.now() - t < 24; k++) { const s = S[i++]; studio.stroke(s.p, { brush: 'pen', color: s.h, size: 3.6 }); } await next(); } }
    else app.paint(box, g => { g.lineCap = g.lineJoin = 'round'; for (const s of S) { g.strokeStyle = s.c; g.lineWidth = s.p.length < 6 ? 1.6 : 2.4; g.beginPath(); s.p.forEach((q, i) => g[i ? 'lineTo' : 'moveTo'](q[0], q[1])); g.stroke(); } });
    studio.on('Colour', o.i); if (first && !calm) { tell(`Drawing ${o.k + 1} of ${o.of}, shot ${o.shot + 1} of ${Z.shots.length}`, 'Putting in the colour'); for (let k = 1; k <= 16; k++) { app.paint(box, g => { g.beginPath(); g.rect(0, 0, w * k / 16, h); g.clip(); g.drawImage(img, 0, 0, w, h); }); await next(); } } else { app.paint(box, g => g.drawImage(img, 0, 0, w, h)); app.requestRender(); await next(); } };
  async function run(story) {
    const r = await fetch(new URL('/api/live', base), { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(hash.get('v') ? { who, video: hash.get('v') } : { who, story, n: Number(hash.get('n')) || undefined }) }).catch(() => { throw new Error('No connection to the bot. Try again in a minute.'); });
    if (!r.ok) throw new Error((await r.json().catch(() => ({}))).error || 'The bot does not answer. Try again in a minute.');
    (async () => { const q = r.body.getReader(), dec = new TextDecoder(); let buf = '', end = false; const todo = []; let more = null, over = false;
      (async () => { try { for (;;) { const { done, value } = await q.read(); if (done) break; buf += dec.decode(value, { stream: true }); let k; while ((k = buf.indexOf('\n')) >= 0) { if (k) todo.push(JSON.parse(buf.slice(0, k))); buf = buf.slice(k + 1); } more?.(); } } catch (e) { console.warn(e); } over = true; more?.(); })();
      for (;;) { while (!todo.length && !over) await new Promise(k => { more = k; }); const o = todo.shift(); if (!o) break; await step[o.do]?.(o); if (o.do === 'done' || o.do === 'fail') end = true; }
      if (!end) { app.quiet = false; tell('The live view was cut off', 'The bot may still be working. Look in your chat in a minute.'); }
    })().catch(e => { console.error(e); app.quiet = false; tell('The live view stopped', 'The film still comes to your chat.'); });
  }
  if (hash.get('v')) {
    const bad = el('p', { class: 'bad', role: 'alert' }), ok = el('button', { type: 'button', class: 'go' }, 'Start drawing');
    ok.onclick = async () => { ok.disabled = true; bad.textContent = ''; try { await run(''); dlg.close(); } catch (e) { bad.textContent = e.message; ok.disabled = false; } };
    dlg.replaceChildren(el('div', { class: 'in' }, el('div', { class: 'head' }, el('h1', {}, 'The bot draws your video')), el('p', { style: 'margin-top:8px' }, 'It looks at every picture, finds the lines and draws them here with its own pen. Keep this page open to watch.'), bad, el('div', { class: 'acts' }, ok))); dlg.canClose = false; dlg.showModal(); return true;
  }
  let first = ''; if (hash.get('s')) try { first = await unpack(hash.get('s')); } catch { /* the box stays empty */ }
  const t = el('textarea', { class: 'txt', 'aria-label': 'Story', maxlength: 4000, style: 'min-height:170px', placeholder: 'The dark one walks slowly over the hill. The blue fighter says "I came back for you." They crash together.' }), bad = el('p', { class: 'bad', role: 'alert' }), ok = el('button', { type: 'button', class: 'go' }, 'Make the film'); t.value = first;
  ok.onclick = async () => { if (!t.value.trim()) { bad.textContent = 'Write a story first.'; return; } ok.disabled = true; bad.textContent = ''; try { await run(t.value.trim()); dlg.close(); } catch (e) { bad.textContent = e.message; ok.disabled = false; } };
  dlg.replaceChildren(el('div', { class: 'in' }, el('div', { class: 'head' }, el('h1', {}, 'Your story for the bot')), el('p', { class: 'tip', style: 'margin:8px 0 10px' }, 'The bot draws it here in your studio while you watch.'), t, bad, el('div', { class: 'acts' }, ok))); dlg.canClose = false; dlg.showModal();
  return true;
}
