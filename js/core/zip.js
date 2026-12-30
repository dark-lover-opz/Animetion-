// Minimal zip files (stored, not compressed: PNGs are already small).
const T = new Uint32Array(256).map((_, i) => { for (let k = 0; k < 8; k++) i = i & 1 ? 0xedb88320 ^ (i >>> 1) : i >>> 1; return i; });
const crc = b => { let c = ~0; for (let i = 0; i < b.length; i++) c = T[(c ^ b[i]) & 255] ^ (c >>> 8); return ~c >>> 0; };
export async function makeZip(files) {
  const parts = [], dir = []; let at = 0;
  for (const f of files) {
    const data = new Uint8Array(await f.blob.arrayBuffer()), name = new TextEncoder().encode(f.name), sum = crc(data);
    const head = (sig, extra) => { const d = new DataView(new ArrayBuffer(extra)); d.setUint32(0, sig, true); return d; };
    const fill = (d, o) => { d.setUint16(o, 20, true); d.setUint16(o + 2, 0x800, true); d.setUint16(o + 8, 0x5c21, true); d.setUint32(o + 10, sum, true); d.setUint32(o + 14, data.length, true); d.setUint32(o + 18, data.length, true); d.setUint16(o + 22, name.length, true); };
    const l = head(0x04034b50, 30); fill(l, 4);
    const c = head(0x02014b50, 46); c.setUint16(4, 20, true); fill(c, 6); c.setUint32(42, at, true);
    parts.push(l.buffer, name, data); dir.push(c.buffer, name); at += 30 + name.length + data.length;
  }
  const size = dir.reduce((s, b) => s + b.byteLength, 0), e = new DataView(new ArrayBuffer(22));
  e.setUint32(0, 0x06054b50, true); e.setUint16(8, files.length, true); e.setUint16(10, files.length, true); e.setUint32(12, size, true); e.setUint32(16, at, true);
  return new Blob([...parts, ...dir, e.buffer], { type: 'application/zip' });
}
export async function readZip(blob) {
  const buf = await blob.arrayBuffer(), d = new DataView(buf), out = {};
  let e = buf.byteLength - 22;
  while (e >= 0 && d.getUint32(e, true) !== 0x06054b50) e--;
  if (e < 0) throw new Error('This is not an Animetion project file');
  let p = d.getUint32(e + 16, true);
  for (let i = d.getUint16(e + 10, true); i > 0; i--) {
    if (d.getUint16(p + 10, true) !== 0) throw new Error('This project file was re-packed by another app. Use the original file.');
    const size = d.getUint32(p + 20, true), nl = d.getUint16(p + 28, true), at = d.getUint32(p + 42, true);
    const name = new TextDecoder().decode(new Uint8Array(buf, p + 46, nl)), start = at + 30 + d.getUint16(at + 26, true) + d.getUint16(at + 28, true);
    out[name] = new Uint8Array(buf, start, size);
    p += 46 + nl + d.getUint16(p + 30, true) + d.getUint16(p + 32, true);
  }
  return out;
}
