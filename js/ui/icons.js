// Line icons, 24 px grid.
const P = {
  home: '<path d="M4 5h7v6H4zM13.5 5H20v6h-6.500zM4 13.500h7V19H4zM13.500 13.500H20V19h-6.500z"/>',
  undo: '<path d="M9 5 4.500 9.500 9 14"/><path d="M5 9.500h9a5.200 5.200 0 0 1 0 10.400h-3"/>',
  redo: '<path d="m15 5 4.500 4.500L15 14"/><path d="M19 9.500h-9a5.200 5.200 0 0 0 0 10.400h3"/>',
  layers: '<path d="m12 4 8.500 4.500L12 13 3.500 8.500z"/><path d="m4 12.500 8 4.200 8-4.200M4 16.300l8 4.200 8-4.200"/>',
  fx: '<path d="M12 3.500v4M12 16.500v4M3.500 12h4M16.500 12h4M6 6l2.700 2.700M15.300 15.300 18 18M18 6l-2.700 2.700M8.700 15.300 6 18"/><circle cx="12" cy="12" r="1.600"/>',
  save: '<path d="M12 4v11M7.500 10.800 12 15.300l4.500-4.500"/><path d="M4.500 15.500v4h15v-4"/>',
  help: '<circle cx="12" cy="12" r="8.500"/><path d="M9.600 9.600a2.500 2.500 0 1 1 3.500 2.300c-.8.400-1.100.9-1.100 1.800"/><path d="M12 16.700v.1"/>',
  brush: '<path d="M20 4c-4 1.500-8 5.500-9.800 9l1.900 1.900C15.500 13 19 8.500 20 4z"/><path d="M9.300 14c-2.400 0-3.300 1.500-3.500 3.200-.1 1-.8 1.800-1.800 2.200 2.900 1 7 .4 7-3.200"/>',
  eraser: '<path d="m4.500 14.500 8.700-9a1.500 1.500 0 0 1 2.100 0l4 4a1.500 1.500 0 0 1 0 2.100L12 19H8.500z"/><path d="m9 10 6 6M8.500 19H20"/>',
  fill: '<path d="m11 4 8 8-6.600 6.600a1.600 1.600 0 0 1-2.300 0L5 13.500a1.600 1.600 0 0 1 0-2.300z"/><path d="M4.700 12.300H19M8 3l3.500 3.500"/><path d="M20.500 15.500s1.300 1.900 1.300 2.900a1.300 1.300 0 0 1-2.600 0c0-1 1.300-2.900 1.300-2.900z"/>',
  lassofill: '<path d="M12 5c4.700 0 8.300 2.200 8.300 5.200S16.500 15.500 12 15.500 3.700 13.200 3.700 10.200 7.300 5 12 5z" fill="currentColor" fill-opacity=".35"/><path d="M7 15c-1.800.4-2.300 2.700-.6 3.200 1.500.5 2.300-1.200 1-3M6.500 18.300c0 1.200-.8 2-2 2.200"/>',
  shape: '<ellipse cx="9.500" cy="9.500" rx="5.700" ry="5.700"/><path d="M12.500 12.500H20V20h-7.500z"/>',
  move: '<path d="M12 3.500v17M3.500 12h17M9.500 6 12 3.500 14.500 6M9.500 18l2.500 2.500 2.500-2.500M6 9.500 3.500 12 6 14.500M18 9.500l2.500 2.500-2.500 2.500"/>',
  pick: '<path d="m13.500 7 3.500 3.500M11 9.500 4.800 15.700c-.8.800-.4 2-1.300 3.300l1.500 1.500c1.300-.9 2.500-.5 3.300-1.300l6.200-6.200"/><path d="M12 6l6 6 .9-.9a4.250 4.250 0 0 0-6-6z"/>',
  hand: '<path d="M8 12.500V6.300a1.400 1.400 0 0 1 2.800 0V11M10.800 11V4.800a1.400 1.400 0 0 1 2.800 0V11M13.600 11V6a1.400 1.400 0 0 1 2.800 0v6"/><path d="M16.400 9.300a1.400 1.400 0 0 1 2.800 0V14c0 4-2.600 6.500-6.200 6.500-3 0-4.600-1.200-6-3.700l-2.300-4a1.400 1.400 0 0 1 2.400-1.400l.9 1.300"/>',
  play: '<path d="M7.500 4.800v14.400L19 12z" fill="currentColor"/>',
  pause: '<path d="M8 5v14M16 5v14" stroke-width="3.400"/>',
  prev: '<path d="M17 5.500 8.500 12l8.500 6.500zM6 5.500v13"/>',
  next: '<path d="M7 5.500 15.500 12 7 18.500zM18 5.500v13"/>',
  plus: '<path d="M12 5v14M5 12h14"/>', minus: '<path d="M5 12h14"/>', close: '<path d="m6 6 12 12M18 6 6 18"/>', check: '<path d="m5 12.500 4.500 4.500L19 7.500"/>',
  copy: '<path d="M8.500 8.500h11v11h-11z"/><path d="M15.500 8.500v-4h-11v11h4"/>',
  paste: '<path d="M8 5H5.500v15h13V5H16"/><path d="M8.500 3.500h7v3.400h-7zM12 10.500v6M9.500 14l2.500 2.500 2.500-2.500"/>',
  trash: '<path d="M4.500 7h15M9.500 7V4.500h5V7M6.500 7l.8 12.500h9.400L17.500 7M10 10.500v5.500M14 10.500v5.500"/>',
  onion: '<circle cx="9" cy="12" r="5.500" stroke-dasharray="2.500 2.500"/><circle cx="14.500" cy="12" r="5.500"/>',
  loop: '<path d="M5 11a6 6 0 0 1 6-5.500h6M14.500 3 17 5.500 14.500 8M19 13a6 6 0 0 1-6 5.500H7M9.500 21 7 18.500 9.500 16"/>',
  more: '<path d="M5.500 12h.1M12 12h.1M18.500 12h.1" stroke-width="3"/>',
  eye: '<path d="M2.800 12S6 5.800 12 5.800 21.200 12 21.200 12 18 18.200 12 18.200 2.800 12 2.800 12z"/><circle cx="12" cy="12" r="2.800"/>',
  eyeoff: '<path d="M4 9.500c2 2.800 4.800 4.300 8 4.300s6-1.500 8-4.300M6.500 13l-1.700 2.500M12 14v3M17.500 13l1.700 2.500"/>',
  lock: '<path d="M6 11h12v9H6z"/><path d="M8.500 11V8a3.500 3.500 0 0 1 7 0v3"/>', unlock: '<path d="M6 11h12v9H6z"/><path d="M8.500 11V7.500a3.500 3.500 0 0 1 6.800-1.200" opacity=".6"/>', up: '<path d="m6 14.500 6-6 6 6"/>', down: '<path d="m6 9.500 6 6 6-6"/>',
  fit: '<path d="M4.500 9V4.500H9M15 4.500h4.500V9M19.500 15v4.500H15M9 19.500H4.500V15"/>',
  fliph: '<path d="M12 3.500v17M9 7 4 17h5zM15 7l5 10h-5z"/>', flipv: '<path d="M3.500 12h17M7 9l10-5v5zM7 15l10 5v-5z"/>',
  image: '<path d="M4 5h16v14H4z"/><path d="m4.500 16 4.500-4.500 4 4 2.500-2.500 4 3.500"/><circle cx="15" cy="9" r="1.300"/>',
  sound: '<path d="M9 17.500V6l10-2v11.500"/><circle cx="6.700" cy="17.500" r="2.300"/><circle cx="16.700" cy="15.500" r="2.300"/>',
  mic: '<path d="M12 3.500a2.800 2.800 0 0 1 2.800 2.800v5a2.800 2.800 0 0 1-5.600 0v-5A2.800 2.800 0 0 1 12 3.500z"/><path d="M5.800 11a6.200 6.200 0 0 0 12.400 0M12 17.200v3.300M9 20.500h6"/>',
  stop: '<path d="M7 7h10v10H7z" fill="currentColor"/>',
  fold: '<path d="M4.500 5.500h15M4.500 18.500h15M12 8.500v7M9.500 13l2.500 2.500L14.500 13"/>',
  line: '<path d="M5 19 19 5"/>', ellipse: '<ellipse cx="12" cy="12" rx="8" ry="6.500"/>', rect: '<path d="M4.500 6.500h15v11h-15z"/>',
  cut: '<path d="M12 4v16M5 8h3.500v8H5M19 8h-3.500v8H19"/>', join: '<path d="M4 8h16v8H4zM10 12h4"/>',
};
export const icon = n => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${P[n] || ''}</svg>`;
export function el(tag, attrs = {}, ...kids) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'html') e.innerHTML = v; else if (k === 'class') e.className = v;
    else if (v === true) e.setAttribute(k, ''); else if (v !== false && v != null) e.setAttribute(k, v);
  }
  e.append(...kids.flat().filter(k => k != null)); return e;
}
export const btn = (name, label, onclick, extra = {}) => el('button', { type: 'button', class: 'ib', title: label, 'aria-label': label, html: icon(name), onclick, ...extra });
export const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
// A slider with its name and value. fmt turns the number into text.
export function slider(label, { min = 0, max = 100, step = 1, value, fmt = v => v, oninput, onchange, curve = 1 }) {
  const out = el('output', {}, String(fmt(value))), to = v => Math.pow((v - min) / (max - min), 1 / curve) * 1000, from = v => { const x = min + Math.pow(v / 1000, curve) * (max - min); return Math.round(x / step) * step; };
  const input = el('input', { type: 'range', min: 0, max: 1000, step: 1, 'aria-label': label });
  const paint = () => input.style.setProperty('--v', input.value / 10 + '%');
  input.value = to(value); paint();
  input.addEventListener('input', () => { const v = from(+input.value); out.textContent = fmt(v); paint(); oninput?.(v); });
  input.addEventListener('change', () => onchange?.(from(+input.value)));
  const root = el('label', { class: 'slider' }, el('span', {}, label), input, out);
  root.set = v => { if (document.activeElement !== input || !input.matches(':active')) { input.value = to(v); paint(); } out.textContent = fmt(v); };
  return root;
}
