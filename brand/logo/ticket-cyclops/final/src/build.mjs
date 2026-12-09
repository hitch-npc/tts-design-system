// Сборка: надпись в кривых, чистые SVG знаков и связок, страница презентации.
// Запуск: node brand/logo/ticket-cyclops/final/src/build.mjs
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { loadFont, textPath } from './ttf2svg.mjs';

const SRC = path.dirname(fileURLToPath(import.meta.url));
const OUT = path.resolve(SRC, '..');
const FONTS = path.join(process.env.HOME, 'Library/Fonts');
const coreSrc = fs.readFileSync(path.join(SRC, 'core.js'), 'utf8');
const C = new Function(coreSrc + '\nreturn { MARKS, flat, geom, lockupInner, f };')();

// ── надпись ──
function bboxY(d) {
  const nums = d.match(/-?\d+(\.\d+)?/g).map(Number);
  let lo = Infinity, hi = -Infinity;
  for (let i = 1; i < nums.length; i += 2) { lo = Math.min(lo, nums[i]); hi = Math.max(hi, nums[i]); }
  return [lo, hi];
}
function line(font, text, tracking) {
  const r = textPath(font, text, { size: 100, tracking });
  const H = textPath(font, 'H', { size: 100 });
  return { d: r.d, w: +r.width.toFixed(2), cap: +(-bboxY(H.d)[0]).toFixed(2) };
}
const corm = loadFont(path.join(FONTS, 'CormorantGaramond_500Medium.ttf'));
const manr = loadFont(path.join(FONTS, 'Manrope_700Bold.ttf'));
const WM = {
  corm: { one: line(corm, 'TICKET TO SHOW', 0.1), l1: line(corm, 'TICKET TO', 0.1), l2: line(corm, 'SHOW', 0.1) },
  manr: { one: line(manr, 'TICKET TO SHOW', 0.16), l1: line(manr, 'TICKET TO', 0.16), l2: line(manr, 'SHOW', 0.16) },
};
fs.writeFileSync(path.join(SRC, 'wordmark.json'), JSON.stringify(WM));

// ── чистые SVG ──
const INK = '#0D0D0D';
const svg = (vb, inner, fill = INK) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb.map(C.f).join(' ')}"><g fill="${fill}">${inner}</g></svg>\n`;
const pad = (bb, p) => [bb[0] - p, bb[1] - p, bb[2] + 2 * p, bb[3] + 2 * p];
fs.mkdirSync(path.join(OUT, 'svg'), { recursive: true });
// папка svg/ целиком собирается здесь — старые файлы убираются, чтобы не оставались снятые знаки
for (const n of fs.readdirSync(path.join(OUT, 'svg'))) if (n.endsWith('.svg')) fs.unlinkSync(path.join(OUT, 'svg', n));
const files = [];
const put = (name, s) => { fs.writeFileSync(path.join(OUT, 'svg', name), s); files.push(name); };
for (const m of C.MARKS) {
  put(`${m.rank}-${m.id}.svg`, svg(pad(m.bb, 4), `<path d="${C.flat(m)}"/>`));
  put(`${m.rank}-${m.id}-16px.svg`, svg(pad(m.small.bb, 4), `<path d="${C.flat(m.small)}"/>`));
  for (const [t, nm] of [['h', 'line'], ['2', 'two-lines'], ['v', 'stacked']]) {
    const L = C.lockupInner(m, WM, t, 'corm');
    put(`${m.rank}-${m.id}-lockup-${nm}.svg`, svg(pad(L.vb, 4), L.inner));
  }
  if (m.stand) put(`${m.rank}-${m.id}-stand.svg`, svg(pad(m.stand.bb, 4), `<path d="${C.flat(m.stand)}"/>`));
}
const wmOne = WM.corm.one;
put('wordmark-ticket-to-show.svg', svg([0, -wmOne.cap - 4, wmOne.w, wmOne.cap + 8], `<path d="${wmOne.d}"/>`));

// ── страница ──
const tpl = fs.readFileSync(path.join(SRC, 'page.html'), 'utf8');
const html = tpl
  .replace('/*CSS*/', () => fs.readFileSync(path.join(SRC, 'page.css'), 'utf8'))
  .replace('/*CORE*/', () => coreSrc)
  .replace('/*WM*/', () => 'const WM = ' + JSON.stringify(WM) + ';\nconst FILES = ' + JSON.stringify(files) + ';')
  .replace('/*PAGE*/', () => fs.readFileSync(path.join(SRC, 'page.js'), 'utf8'));
fs.writeFileSync(path.join(OUT, 'presentation.html'), html);
console.log('svg:', files.length, '· presentation:', (html.length / 1024).toFixed(0) + ' KB');
