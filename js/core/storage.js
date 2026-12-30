// Saves projects inside this browser (IndexedDB) and as project files.
import { Project, Layer, Cel, LAYER_PROPS, NO_FX } from './doc.js';
import { makeZip, readZip } from './zip.js';
import { uid } from './util.js';

let dbp;
const db = () => dbp ||= new Promise((ok, no) => {
  const r = indexedDB.open('animetion', 1);
  r.onupgradeneeded = () => { r.result.createObjectStore('projects', { keyPath: 'id' }); r.result.createObjectStore('blobs'); };
  r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error);
});
const req = r => new Promise((ok, no) => { r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
const tx = async (stores, mode) => (await db()).transaction(stores, mode);
const done = t => new Promise((ok, no) => { t.oncomplete = ok; t.onerror = t.onabort = () => no(t.error); });

export const describe = p => ({
  id: p.id, name: p.name, w: p.w, h: p.h, fps: p.fps, paper: p.paper, frames: p.frames, fx: p.fx, created: p.created, updated: p.updated,
  audio: p.audio ? { name: p.audio.name, offset: p.audio.offset || 0, vol: p.audio.vol ?? 1 } : null,
  voices: p.voices.map(({ blob, ...v }) => v),
  layers: p.layers.map(l => ({ ...Object.fromEntries(LAYER_PROPS.map(k => [k, l[k]])), cels: l.cels.map(c => ({ id: c.id, start: c.start, empty: c.empty })) })),
});
const kept = new WeakSet(); // spoken lines that are already stored
function revive(meta, blobOf, audioBlob, voiceOf) {
  const p = new Project(meta);
  Object.assign(p, { id: meta.id, frames: meta.frames, fx: { ...NO_FX, ...meta.fx }, created: meta.created, updated: meta.updated });
  p.layers = meta.layers.map(l => new Layer(l.name, { ...l, cels: l.cels.map(c => {
    const cel = new Cel(c.start, c.id), b = !c.empty && blobOf(c.id);
    if (b) { cel.blob = b; cel.blobVer = cel.savedVer = 0; cel.empty = false; }
    return cel;
  }) }));
  if (meta.audio && audioBlob) p.audio = { ...meta.audio, blob: audioBlob };
  p.voices = (meta.voices || []).map(v => ({ ...v, blob: voiceOf(v.id) })).filter(v => v.blob);
  return p;
}

export async function saveProject(app, thumb) {
  const p = app.project, cels = p.allCels().filter(c => !c.empty && c.savedVer !== c.ver), ready = [];
  for (const c of cels) { const ver = c.ver, blob = await app.cels.pack(c); if (c.blobVer >= ver) ready.push([c, blob, c.blobVer]); }
  const meta = describe(p); if (thumb) meta.thumb = thumb;
  const t = await tx(['projects', 'blobs'], 'readwrite');
  if (!thumb) { const old = await req(t.objectStore('projects').get(p.id)); if (old?.thumb) meta.thumb = old.thumb; }
  for (const [c, blob] of ready) t.objectStore('blobs').put(blob, p.id + '/' + c.id);
  if (p.audio && !p.audio.saved) { t.objectStore('blobs').put(p.audio.blob, p.id + '/audio'); p.audio.saved = true; }
  const lines = p.voices.filter(v => !kept.has(v.blob)); for (const v of lines) t.objectStore('blobs').put(v.blob, p.id + '/voice-' + v.id);
  t.objectStore('projects').put(meta);
  await done(t);
  for (const [c, , v] of ready) c.savedVer = v;
  for (const v of lines) kept.add(v.blob);
}
export async function listProjects() {
  const t = await tx(['projects'], 'readonly');
  return (await req(t.objectStore('projects').getAll())).sort((a, b) => b.updated - a.updated);
}
const range = id => IDBKeyRange.bound(id + '/', id + '/\uffff');
export async function openProject(id) {
  const t = await tx(['projects', 'blobs'], 'readwrite'), B = t.objectStore('blobs');
  const meta = await req(t.objectStore('projects').get(id));
  if (!meta) throw new Error('That project is no longer in this browser');
  const [keys, vals] = await Promise.all([req(B.getAllKeys(range(id))), req(B.getAll(range(id)))]);
  const map = new Map(keys.map((k, i) => [k.slice(id.length + 1), vals[i]]));
  const used = new Set(['audio', ...(meta.voices || []).map(v => 'voice-' + v.id), ...meta.layers.flatMap(l => l.cels.map(c => c.id))]);
  for (const k of map.keys()) if (!used.has(k)) B.delete(id + '/' + k); // drawings deleted last time
  await done(t);
  const p = revive(meta, c => map.get(c), map.get('audio'), id => map.get('voice-' + id));
  if (p.audio) p.audio.saved = true; for (const v of p.voices) kept.add(v.blob);
  return p;
}
export async function deleteProject(id) {
  const t = await tx(['projects', 'blobs'], 'readwrite');
  t.objectStore('projects').delete(id); t.objectStore('blobs').delete(range(id));
  await done(t);
}
export async function projectToFile(app) {
  const p = app.project, files = [{ name: 'project.json', blob: new Blob([JSON.stringify(describe(p))]) }];
  for (const c of p.allCels()) if (!c.empty) { files.push({ name: `drawings/${c.id}.png`, blob: await app.cels.pack(c) }); }
  if (p.audio) files.push({ name: 'audio', blob: p.audio.blob });
  for (const v of p.voices) files.push({ name: `voices/${v.id}.wav`, blob: v.blob });
  return makeZip(files);
}
export async function projectFromFile(file) {
  const z = await readZip(file);
  if (!z['project.json']) throw new Error('This is not an Animetion project file');
  const meta = JSON.parse(new TextDecoder().decode(z['project.json']));
  meta.id = uid(); meta.updated = Date.now();
  const p = revive(meta, id => z[`drawings/${id}.png`] && new Blob([z[`drawings/${id}.png`]], { type: 'image/png' }), z.audio && new Blob([z.audio]), id => z[`voices/${id}.wav`] && new Blob([z[`voices/${id}.wav`]], { type: 'audio/wav' }));
  for (const c of p.allCels()) c.savedVer = -1;
  return p;
}
