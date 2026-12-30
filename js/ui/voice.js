// Voice lines: pick a voice, type the words, put them on the timeline. And adding a new voice.
import { el, btn, icon, slider } from './icons.js';
import { samples, wav, placeLine, RATE } from '../voice/voices.js';
import { store as prefs } from '../core/util.js';

const READ = 'I have walked this road many times. Tonight the wind is loud, but I am not afraid. I will find my friend.';
const save = (blob, name) => { const u = URL.createObjectURL(blob), a = el('a', { href: u, download: name }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(u), 60000); };

export function voiceDialogs(app, { show, shut, choice, onShut, pickFile, safeName }) {
  const V = app.voices; let play = null;
  const hear = (blob, auto) => { const u = URL.createObjectURL(blob), a = el('audio', { class: 'hear', controls: true, src: u, preload: 'auto' }); play?.pause(); play = a; if (auto) a.play().catch(() => {}); return a; };
  const field = (t, on, set) => el('label', { class: 'field' }, el('span', {}, t), el('input', { type: 'checkbox', class: 'switch', ...(on ? { checked: true } : {}), onchange: e => set(e.target.checked) }));
  const go = (t, fn, cls = 'go') => el('button', { type: 'button', class: cls, onclick: fn, html: t });
  const mb = 150;

  // The first time, one reload lets the browser use more than one processor core (about twice as fast).
  async function faster() {
    if (self.crossOriginIsolated || !navigator.serviceWorker?.controller || sessionStorage.voiceTried) return false;
    await app.save(true); if (app.dirtySince) return false;
    sessionStorage.voiceTried = 1; sessionStorage.voiceOpen = app.frame; location.reload(); return true;
  }

  async function line(edit = null, draft = {}) {
    app.pause(); if (!app.project) return; if (!edit && await faster()) return;
    const list = await V.list(), st = { voice: null, text: edit?.text ?? draft.text ?? '', speed: edit?.speed ?? draft.speed ?? .9, steps: prefs.get('voiceSteps', 4), seed: edit?.seed ?? 1, made: null, busy: false };
    st.voice = list.find(v => v.id === (draft.voice || edit?.voice || prefs.get('voice'))) || (edit && list.find(v => v.name === edit.who)) || list[0]; const has = await V.ready();
    const words = el('textarea', { class: 'txt', rows: 3, maxlength: 600, placeholder: 'Type the line in English', 'aria-label': 'What do they say?', oninput: () => { st.text = words.value; paint(); } }); words.value = st.text;
    const who = el('div', { class: 'pickrow voices', role: 'group', 'aria-label': 'Who is speaking?' }), about = el('div', { class: 'acts small' }), res = el('div', { 'aria-live': 'polite' }), make = go('', () => run()); let first = null;
    const pick = v => { st.voice = v; prefs.set('voice', v.id); for (const b of who.children) b.setAttribute?.('aria-pressed', b.v === v.id); play?.pause();
      about.replaceChildren(go(icon('play') + 'Hear this voice', async () => { const a = hear(await V.sound(v), true); res.replaceChildren(a); }, 'line'), ...(v.free ? [] : [go(icon('save') + 'Save voice file', async () => save(await V.toFile([v]), safeName(v.name) + '.voice'), 'line'), go(icon('trash') + 'Remove', async () => { if (!confirm(`Remove the voice “${v.name}” from this browser? Lines already on the timeline stay.`)) return; await V.remove(v.id); line(edit, { text: st.text, speed: st.speed }); }, 'line')])); };
    for (const v of list) { const b = el('button', { type: 'button', onclick: () => pick(v) }, el('b', {}, v.name), el('small', {}, v.note || (v.free ? 'Free voice' : 'My voice'))); b.v = v.id; who.append(b); }
    who.append(el('button', { type: 'button', class: 'addvoice', onclick: () => add(edit, st) }, el('b', { html: icon('plus') + 'Add a voice' }), el('small', {}, 'Record one, or open a file')));
    const paint = () => { make.disabled = st.busy || !st.text.trim(); make.innerHTML = (st.busy ? '' : icon('mic')) + (st.busy ? 'Making the voice' : st.made ? 'Make it again' : edit ? 'Say it again' : 'Make the voice'); make.className = st.made && !st.busy ? 'line' : 'go'; };
    const at = () => app.frame + 1;

    async function run(again) {
      if (st.busy) return; st.busy = true; if (st.made || again) st.seed++; paint(); play?.pause();
      const bar = el('progress', { max: 1, value: 0 }), note = el('p', { class: 'tip' }, 'Getting ready'); res.replaceChildren(el('div', { style: 'margin-top:14px' }, bar), note); note.scrollIntoView({ block: 'nearest' });
      const on = d => { if (d.type === 'load') { bar.value = d.done; note.textContent = d.done >= 1 ? 'Thinking about the words' : has ? 'Opening the voice tool' : `Downloading the voice tool, ${Math.round(d.done * mb)} of ${mb} MB. This happens once.`; } else { first?.remove(); bar.value = d.done; note.textContent = 'Speaking. Longer lines take longer.'; } };
      const mine = st.token = {}, t = st.text.trim();
      try { const r = await V.make(st.voice, t, { speed: st.speed, steps: st.steps, seed: st.seed, on }); if (mine !== st.token) return; st.made = { ...r, text: t, who: st.voice.name, voice: st.voice.id, speed: st.speed, seed: st.seed }; done(); }
      catch (e) { if (mine !== st.token) return; if (e.message !== 'stopped') res.replaceChildren(el('p', { class: 'bad' }, e.message)); else res.replaceChildren(); }
      finally { if (mine === st.token) { st.busy = false; paint(); } }
    }
    function done() {
      const p = app.project, m = st.made, from = edit ? edit.start : app.frame, end = Math.ceil(from + m.dur * p.fps); let fit = true;
      res.replaceChildren(hear(m.blob, true), end > p.frames ? field(`Make the animation longer so the line fits (${p.frames} to ${end} frames)`, true, v => { fit = v; }) : '',
        el('div', { class: 'acts' }, go(icon('check') + (edit ? 'Use this one' : `Put it at frame ${at()}`), () => {
          if (edit) app.edit(q => { const i = q.voices.findIndex(v => v.id === edit.id), v = { ...edit, ...m, id: edit.id + 'x' }; i < 0 ? q.voices.push(v) : q.voices.splice(i, 1, v); if (fit && end > q.frames) q.frames = end; }); else placeLine(app, m, { fit });
          shut(); app.say(edit ? 'Voice line changed.' : `${m.who} speaks from frame ${from + 1}. Press play to hear it.`); })));
      res.scrollIntoView({ block: 'nearest' });
    }

    const kids = [];
    if (edit) { const n = at(); kids.push(hear(edit.blob, false), slider('Loudness', { min: 0, max: 2, step: .05, value: edit.vol ?? 1, fmt: v => Math.round(v * 100) + '%', onchange: x => app.edit(p => { const v = p.voices.find(q => q.id === edit.id); if (v) { v.vol = x; edit.vol = x; } }) }),
      el('div', { class: 'acts small' }, n - 1 !== edit.start ? go(icon('next') + `Move it to frame ${n}`, () => { app.edit(p => { const v = p.voices.find(q => q.id === edit.id); if (v) v.start = app.frame; }); shut(); }, 'line') : null, go(icon('trash') + 'Delete line', () => { app.edit(p => { p.voices = p.voices.filter(v => v.id !== edit.id); }); shut(); app.say('Voice line deleted. Undo brings it back.'); }, 'line'))); }
    kids.push(el('h2', {}, 'Who is speaking?'), who, about, el('h2', {}, 'What do they say?'), words, slider('Speed', { min: .7, max: 1.3, step: .05, value: st.speed, fmt: v => v.toFixed(2) + '×', oninput: v => { st.speed = v; } }),
      choice([[4, 'Quick', 'Good for trying lines'], [8, 'Best', 'Takes twice as long']], st.steps, v => { st.steps = v; prefs.set('voiceSteps', v); }),
      has ? null : first = el('p', { class: 'tip' }, `The first line downloads the voice tool (${mb} MB), so use Wi-Fi. After that it also works without internet. Your voices and words never leave this device.`), res, el('div', { class: 'acts' }, make));
    show(edit ? 'Change voice line' : 'Voice line', kids.filter(Boolean)); onShut(() => { play?.pause(); st.token = null; if (st.busy) V.stop(); });
    if (st.voice) pick(st.voice); paint();
  }

  // ---- a new voice ----
  function add(edit, back) {
    play?.pause(); V.stop(); let how = 'rec', rec = null, stream = null, clip = null, full = null, from = 0, len = 0, agreed = false, own = '';
    const body = el('div'), name = el('input', { class: 'txt', type: 'text', maxlength: 40, placeholder: 'Name, for example Hero', 'aria-label': 'Name of the voice', oninput: () => paint() }), msg = el('p', { class: 'bad' }), words = el('textarea', { class: 'txt', rows: 3, maxlength: 500, placeholder: 'Type exactly the words you hear in it', 'aria-label': 'Words in the recording', oninput: () => { own = words.value; paint(); } });
    const quit = () => { if (rec?.state === 'recording') { rec.onstop = null; rec.stop(); } stream?.getTracks().forEach(t => t.stop()); stream = rec = null; play?.pause(); };
    const ret = v => { quit(); line(edit, { text: back?.text, speed: back?.speed, voice: v }); }, keep = go('Save this voice', async () => {
      try { const v = await V.add({ name: name.value, note: 'My voice', text: how === 'rec' ? READ : own, blob: wav(cut()), agreed }); ret(v.id); } catch (e) { msg.textContent = e.message; } });
    const cut = () => clip.slice(Math.round(from * RATE), Math.round((from + len) * RATE)), paint = () => { keep.disabled = !(clip && agreed && name.value.trim() && (how === 'rec' || own.trim().length > 3)); };
    const player = el('div'), use = a => { clip = a; from = 0; len = Math.min(15, a.length / RATE); const total = a.length / RATE; if (total < 2) { clip = null; msg.textContent = 'That is too short. Speak for about 10 seconds.'; player.replaceChildren(); return paint(); } msg.textContent = '';
      const h = el('div'), again = () => h.replaceChildren(hear(wav(cut()), false)); again();
      player.replaceChildren(h, ...(total > 15 ? [el('p', { class: 'tip' }, `This file is ${Math.round(total)} seconds long. Choose one clear part, 5 to 15 seconds.`), slider('Start at', { min: 0, max: Math.max(1, Math.floor(total - 5)), step: .5, value: 0, fmt: v => v + ' s', oninput: v => { from = v; len = Math.min(len, total - v); }, onchange: again }), slider('Length', { min: 3, max: 15, step: .5, value: 10, fmt: v => v + ' s', oninput: v => { len = Math.min(v, total - from); }, onchange: again })] : [])); if (total > 15) { len = 10; again(); } paint(); };
    async function record(b) {
      if (rec?.state === 'recording') return rec.stop();
      try { stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: true, autoGainControl: true } }); } catch { msg.textContent = 'The microphone is blocked. Allow it for this page in the browser settings, or use a sound file.'; return; }
      msg.textContent = ''; const parts = []; rec = new MediaRecorder(stream); rec.ondataavailable = e => parts.push(e.data); const t0 = Date.now(), tick = setInterval(() => { const s = (Date.now() - t0) / 1000; b.innerHTML = icon('stop') + `Stop (${Math.floor(s)} s)`; if (s > 20) rec?.stop(); }, 250);
      rec.onstop = async () => { clearInterval(tick); stream?.getTracks().forEach(t => t.stop()); b.innerHTML = icon('mic') + 'Record again'; b.className = 'line'; try { use(await samples(new Blob(parts, { type: rec.mimeType }))); } catch { msg.textContent = 'That recording could not be read. Try again.'; } }; rec.start(); b.innerHTML = icon('stop') + 'Stop (0 s)';
    }
    function draw() {
      quit(); clip = null; player.replaceChildren(); msg.textContent = '';
      const b = how === 'rec' ? go(icon('mic') + 'Start recording', () => record(b)) : go(icon('sound') + (how === 'voice' ? 'Choose the voice file' : 'Choose a sound file'), async () => { const f = await pickFile(how === 'voice' ? '.voice,.zip,application/zip,application/octet-stream' : 'audio/*,video/mp4'); if (!f) return;
        if (how === 'voice') { try { const l = await V.fromFile(f); ret(l[0].id); } catch (e) { msg.textContent = e.message; } } else try { use(await samples(f)); } catch { msg.textContent = 'That sound file could not be read. Try MP3, WAV or M4A.'; } });
      body.replaceChildren(...(how === 'voice' ? [el('p', { class: 'tip' }, 'A voice file has one or more ready voices in it. It ends in .voice'), el('div', { class: 'acts' }, b), msg] : [
        how === 'rec' ? el('p', { class: 'tip' }, 'Find a quiet room, hold the phone close, and read this with the feeling you want in your film:') : el('p', { class: 'tip' }, 'About 10 seconds of one person speaking, with no music behind it.'),
        how === 'rec' ? el('blockquote', {}, READ) : null, el('div', { class: 'acts' }, b), msg, player,
        ...(how === 'file' ? [el('h2', {}, 'Words in the recording'), words] : []), el('h2', {}, 'Name'), name, el('div', { style: 'margin-top:10px' }, field('This is my own voice, or this person said yes to me copying it', agreed, v => { agreed = v; paint(); })), el('div', { class: 'acts' }, keep)].filter(Boolean))); paint();
    }
    show('Add a voice', [el('div', { style: 'margin-top:14px' }, choice([['rec', 'Record', 'With the microphone'], ['file', 'Sound file', 'MP3, WAV, M4A'], ['voice', 'Voice file', 'Saved from this studio']], how, v => { how = v; draw(); })), body, el('div', { class: 'acts' }, go('Back', () => ret(back?.voice?.id), 'line'))]); onShut(quit); draw();
  }

  app.on('voice', v => line(v || null));
  let back = sessionStorage.voiceOpen; delete sessionStorage.voiceOpen; // after the one reload, open the window again where it was
  app.on('project', () => { if (back == null) return; const f = +back; back = null; setTimeout(() => { app.setFrame(f); line(); }, 60); });
  return { line };
}
