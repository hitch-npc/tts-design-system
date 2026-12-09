// Minimal TrueType → SVG path: cmap 4/12, hmtx, loca/glyf (simple + composite).
// Usage: import { loadFont, textPath } from './ttf2svg.mjs'
import fs from 'node:fs';

export function loadFont(file) {
  const b = fs.readFileSync(file), dv = new DataView(b.buffer, b.byteOffset, b.byteLength);
  const n = dv.getUint16(4), T = {};
  for (let i = 0; i < n; i++) {
    const o = 12 + i * 16, tag = b.toString('latin1', o, o + 4);
    T[tag] = { off: dv.getUint32(o + 8), len: dv.getUint32(o + 12) };
  }
  const upm = dv.getUint16(T.head.off + 18), locFmt = dv.getInt16(T.head.off + 50);
  const numH = dv.getUint16(T.hhea.off + 34), numG = dv.getUint16(T.maxp.off + 4);
  const adv = i => dv.getUint16(T.hmtx.off + 4 * Math.min(i, numH - 1));
  const loca = i => locFmt ? dv.getUint32(T.loca.off + 4 * i) : 2 * dv.getUint16(T.loca.off + 2 * i);
  // cmap
  let cmapFn = null;
  const nt = dv.getUint16(T.cmap.off + 2);
  for (let i = 0; i < nt; i++) {
    const so = T.cmap.off + dv.getUint32(T.cmap.off + 8 + i * 8), fmt = dv.getUint16(so);
    if (fmt === 12) {
      const ng = dv.getUint32(so + 12);
      cmapFn = c => { for (let g = 0; g < ng; g++) { const o = so + 16 + g * 12, s = dv.getUint32(o), e = dv.getUint32(o + 4); if (c >= s && c <= e) return dv.getUint32(o + 8) + c - s; } return 0; };
      break;
    }
    if (fmt === 4 && !cmapFn) {
      const seg = dv.getUint16(so + 6) / 2, ends = so + 14, starts = ends + 2 * seg + 2, deltas = starts + 2 * seg, ranges = deltas + 2 * seg;
      cmapFn = c => {
        for (let s = 0; s < seg; s++) {
          const e = dv.getUint16(ends + 2 * s); if (c > e) continue;
          const st = dv.getUint16(starts + 2 * s); if (c < st) return 0;
          const d = dv.getInt16(deltas + 2 * s), ro = dv.getUint16(ranges + 2 * s);
          if (!ro) return (c + d) & 0xffff;
          const g = dv.getUint16(ranges + 2 * s + ro + 2 * (c - st));
          return g ? (g + d) & 0xffff : 0;
        }
        return 0;
      };
    }
  }
  function contours(gi) {
    const o = loca(gi), e = loca(gi + 1);
    if (o === e) return [];
    const g = T.glyf.off + o, nc = dv.getInt16(g);
    if (nc < 0) { // composite
      let p = g + 10, out = [], more = true;
      while (more) {
        const fl = dv.getUint16(p), idx = dv.getUint16(p + 2); p += 4;
        let dx, dy;
        if (fl & 1) { dx = dv.getInt16(p); dy = dv.getInt16(p + 2); p += 4; } else { dx = dv.getInt8(p); dy = dv.getInt8(p + 1); p += 2; }
        let a = 1, bb = 0, c = 0, d = 1;
        if (fl & 8) { a = d = dv.getInt16(p) / 16384; p += 2; }
        else if (fl & 0x40) { a = dv.getInt16(p) / 16384; d = dv.getInt16(p + 2) / 16384; p += 4; }
        else if (fl & 0x80) { a = dv.getInt16(p) / 16384; bb = dv.getInt16(p + 2) / 16384; c = dv.getInt16(p + 4) / 16384; d = dv.getInt16(p + 6) / 16384; p += 8; }
        for (const ct of contours(idx)) out.push(ct.map(q => ({ x: a * q.x + c * q.y + dx, y: bb * q.x + d * q.y + dy, on: q.on })));
        more = !!(fl & 0x20);
      }
      return out;
    }
    const endPts = []; for (let i = 0; i < nc; i++) endPts.push(dv.getUint16(g + 10 + 2 * i));
    const np = endPts[nc - 1] + 1, il = dv.getUint16(g + 10 + 2 * nc);
    let p = g + 12 + 2 * nc + il; const flags = [];
    while (flags.length < np) { const f = b[p++]; flags.push(f); if (f & 8) { let r = b[p++]; while (r--) flags.push(f); } }
    const xs = [], ys = []; let v = 0;
    for (const f of flags) { if (f & 2) { const d = b[p++]; v += (f & 16) ? d : -d; } else if (!(f & 16)) { v += dv.getInt16(p); p += 2; } xs.push(v); }
    v = 0;
    for (const f of flags) { if (f & 4) { const d = b[p++]; v += (f & 32) ? d : -d; } else if (!(f & 32)) { v += dv.getInt16(p); p += 2; } ys.push(v); }
    const out = []; let s = 0;
    for (const ep of endPts) { const ct = []; for (let i = s; i <= ep; i++) ct.push({ x: xs[i], y: ys[i], on: !!(flags[i] & 1) }); out.push(ct); s = ep + 1; }
    return out;
  }
  return { upm, glyph: c => cmapFn(c), adv, contours };
}

const f2 = n => +n.toFixed(2);
// путь текста: size — кегль (em в единицах SVG), tracking — разрядка в долях em, kern — {"AB": em}
export function textPath(font, text, { size = 100, x = 0, y = 0, tracking = 0, kern = {} } = {}) {
  const k = size / font.upm; let cx = x, d = '';
  const chars = [...text];
  chars.forEach((ch, i) => {
    const gi = font.glyph(ch.codePointAt(0));
    for (const ct of font.contours(gi)) {
      const P = ct.map(q => ({ x: cx + q.x * k, y: y - q.y * k, on: q.on }));
      let start = P.findIndex(q => q.on), pts;
      if (start < 0) { pts = [{ x: (P[0].x + P[1].x) / 2, y: (P[0].y + P[1].y) / 2, on: true }, ...P]; start = 0; }
      else pts = [...P.slice(start), ...P.slice(0, start)];
      d += 'M' + f2(pts[0].x) + ' ' + f2(pts[0].y);
      for (let j = 1; j <= pts.length; j++) {
        const q = pts[j % pts.length];
        if (q.on) { if (j < pts.length || true) d += 'L' + f2(q.x) + ' ' + f2(q.y); continue; }
        const nq = pts[(j + 1) % pts.length];
        const end = nq.on ? nq : { x: (q.x + nq.x) / 2, y: (q.y + nq.y) / 2 };
        d += 'Q' + f2(q.x) + ' ' + f2(q.y) + ' ' + f2(end.x) + ' ' + f2(end.y);
        if (nq.on) j++;
      }
      d += 'Z';
    }
    cx += font.adv(gi) * k;
    if (i < chars.length - 1) cx += (tracking + (kern[ch + chars[i + 1]] || 0)) * size;
  });
  return { d, width: cx - x };
}
