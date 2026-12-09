// Геометрия знаков TTS. Поле 200×200, заливка nonzero:
// тело и заливки — по часовой стрелке, отверстия — против.
// Файл работает и в браузере (вставляется в страницу), и в Node (build.mjs).

const f = n => +(+n).toFixed(2);
const P = (x, y) => f(x) + ' ' + f(y);

// миндалина: a — полуширина, h — полувысота; дуги одного радиуса
function almR(a, h) { return (a * a + h * h) / (2 * h); }
function almCW(cx, cy, a, h) { const R = f(almR(a, h)); return `M${P(cx - a, cy)}A${R} ${R} 0 0 1 ${P(cx + a, cy)}A${R} ${R} 0 0 1 ${P(cx - a, cy)}Z`; }
function almCCW(cx, cy, a, h) { const R = f(almR(a, h)); return `M${P(cx + a, cy)}A${R} ${R} 0 0 0 ${P(cx - a, cy)}A${R} ${R} 0 0 0 ${P(cx + a, cy)}Z`; }
function circCW(cx, cy, r) { return `M${P(cx - r, cy)}A${f(r)} ${f(r)} 0 1 1 ${P(cx + r, cy)}A${f(r)} ${f(r)} 0 1 1 ${P(cx - r, cy)}Z`; }

// зубчатый край от (ax,ay) до (bx,by): n зубцов, вершины выдвинуты на d по нормали (nx,ny);
// phase 0 — углы во впадинах, 1 — углы на вершинах (край стыкуется с соседним билетом)
function teeth(ax, ay, bx, by, n, d, nx, ny, phase = 0) {
  let s = '';
  for (let i = 1; i <= 2 * n; i++) {
    const t = i / (2 * n), peak = (i % 2 === 1) !== (phase === 1);
    s += 'L' + P(ax + (bx - ax) * t + (peak ? nx * d : 0), ay + (by - ay) * t + (peak ? ny * d : 0));
  }
  return s;
}
// ступня: полукруг, плоский снизу
function humpCW(cx, y, r) { return `M${P(cx - r, y)}A${f(r)} ${f(r)} 0 0 1 ${P(cx + r, y)}Z`; }

// билет с зубцами только сверху и аркой снизу — «Портал»
function portalBody(t) {
  const { x0, y0, x1, y1, n, d, aw, ah } = t, cx = (x0 + x1) / 2, r = aw / 2;
  return `M${x0} ${y0}` + teeth(x0, y0, x1, y0, n, d, 0, -1, 0) +
    `L${x1} ${y1}H${f(cx + r)}V${f(y1 - ah + r)}A${f(r)} ${f(r)} 0 0 0 ${f(cx - r)} ${f(y1 - ah + r)}V${y1}H${x0}Z`;
}

// замкнутый контур из отрезков и дуг; ccw — тот же контур в обратную сторону (для отверстий)
function closedPath(start, S, ccw) {
  const seg = (s, to, sw) => s.r ? `A${f(s.r)} ${f(s.r)} 0 0 ${sw} ${P(...to)}` : `L${P(...to)}`;
  if (!ccw) return `M${P(...start)}` + S.map(s => seg(s, s.to, 0)).join('') + 'Z';
  const pts = [start, ...S.map(s => s.to)];
  let d = `M${P(...start)}L${P(...pts[pts.length - 1])}`;
  for (let i = S.length - 1; i >= 0; i--) d += seg(S[i], pts[i], 1);
  return d + 'Z';
}
// «Билет»: полукруглые вырезы rb на торцах (bites — смещения от середины); rc — вогнутые углы, 0 — прямые.
// k — отступ внутрь: 0 — внешний контур, k > 0 — внутренний контур на равном расстоянии (дуги концентричны)
function notchTicket(o, k = 0, ccw = false) {
  const { x0, y0, x1, y1, rc, rb, bites } = o, cx = (x0 + x1) / 2;
  const Rc = rc + k, Rb = rb + k, c = Math.sqrt(Rc * Rc - k * k), b = Math.sqrt(Rb * Rb - k * k);
  const X0 = x0 + k, X1 = x1 - k, Y0 = y0 + k, Y1 = y1 - k;
  const bx = bites.map(v => cx + v).sort((p, q) => p - q);
  const S = [], L = (x, y) => S.push({ to: [x, y] }), A = (r, x, y) => S.push(r > 0 ? { r, to: [x, y] } : { to: [x, y] });
  A(Rc, x0 + c, Y0);
  for (const x of bx) { L(x - b, Y0); A(Rb, x + b, Y0); }
  L(x1 - c, Y0); A(Rc, X1, y0 + c);
  L(X1, y1 - c); A(Rc, x1 - c, Y1);
  for (const x of [...bx].reverse()) { L(x + b, Y1); A(Rb, x - b, Y1); }
  L(x0 + c, Y1); A(Rc, X0, y1 - c);
  return closedPath([X0, y0 + c], S, ccw);
}
// «Корешок»: полукруг, по прямому краю — вырезы линии отрыва
function stubBody(s) {
  const { cx, yc, R, bites, rb } = s;
  let d = `M${P(cx - R, yc)}`;
  for (const v of [...bites].sort((p, q) => p - q)) d += `L${P(cx + v - rb, yc)}A${f(rb)} ${f(rb)} 0 0 0 ${P(cx + v + rb, yc)}`;
  return d + `L${P(cx + R, yc)}A${f(R)} ${f(R)} 0 0 1 ${P(cx - R, yc)}Z`;
}
function ellCCW(cx, cy, rx, ry) { return `M${P(cx + rx, cy)}A${f(rx)} ${f(ry)} 0 1 0 ${P(cx - rx, cy)}A${f(rx)} ${f(ry)} 0 1 0 ${P(cx + rx, cy)}Z`; }

// ── Знаки ────────────────────────────────────────────────────────────
// силуэт по эскизу владельца: прямые углы и по два круглых выреза на торцах; вырезы делят торец на три полки
const T_BILET = { x0: 54, y0: 30, x1: 146, y1: 170, rc: 0, rb: 8.5, bites: [-18, 18], d: 0 };
const T_BILET_S = { x0: 50, y0: 34, x1: 150, y1: 166, rc: 0, rb: 10.5, bites: [-20, 20], d: 0 };
const T_PORT = { x0: 46, y0: 36, x1: 154, y1: 170, n: 5, d: 9, aw: 32, ah: 54 };
const T_PORT_S = { x0: 44, y0: 36, x1: 156, y1: 172, n: 3, d: 13, aw: 40, ah: 56 };
// pr — зрачок, py — его центр, g — блик, gx/gy — ход взгляда
const S_KOR = { cx: 100, yc: 66, R: 62, bites: [-37, 0, 37], rb: 7.5, pr: 18.5, py: 101, g: 5.5, gx: 10, gy: 4 };
const S_KOR_S = { ...S_KOR, bites: [-38, 0, 38], rb: 9.5, pr: 21, py: 102, g: 7 };
const T_KOR = { x0: 38, y0: 66, x1: 162, y1: 128, d: 0 };

const MARKS = [
  {
    id: 'bilet', name: 'Билет', rank: 1, kind: 'eye', t: T_BILET,
    body: notchTicket(T_BILET), eye: { cx: 100, cy: 97, a: 28.5, h: 16.5 }, pupil: { cx: 102, cy: 96.5, r: 10.5 }, feet: '',
    bb: [54, 30, 92, 140],
    small: { kind: 'eye', t: T_BILET_S, body: notchTicket(T_BILET_S), eye: { cx: 100, cy: 98, a: 34, h: 20 }, pupil: { cx: 101, cy: 98, r: 12.5 }, feet: '', bb: [50, 34, 100, 132] },
    stand: { kind: 'eye', body: notchTicket({ ...T_BILET, y0: 20, y1: 160 }), eye: { cx: 100, cy: 87, a: 28.5, h: 16.5 }, pupil: { cx: 102, cy: 86.5, r: 10.5 }, feet: humpCW(78, 190, 14) + humpCW(122, 190, 14), feetP: [[78, 190, 14], [122, 190, 14]], bb: [54, 20, 92, 170] },
  },
  {
    id: 'koreshok', name: 'Корешок', rank: 2, kind: 'stub', s: S_KOR, t: T_KOR, bb: [38, 66, 124, 62],
    small: { kind: 'stub', s: S_KOR_S, t: T_KOR, bb: [38, 66, 124, 62] },
  },
  {
    id: 'portal', name: 'Портал', rank: 3, kind: 'eye', t: T_PORT,
    body: portalBody(T_PORT), eye: { cx: 100, cy: 84, a: 33, h: 18 }, pupil: { cx: 104, cy: 83, r: 11.5 }, feet: '',
    bb: [46, 27, 108, 143],
    small: { kind: 'eye', t: T_PORT_S, body: portalBody(T_PORT_S), eye: { cx: 100, cy: 86, a: 40, h: 22 }, pupil: { cx: 102, cy: 86, r: 14 }, feet: '', bb: [44, 23, 112, 149] },
  },
];

// геометрия знака в состоянии st: open — раскрытие глаза 0…1, lx/ly — взгляд −1…1
function geom(m, st = {}) {
  const open = st.open ?? 1, lx = st.lx || 0, ly = st.ly || 0;
  if (m.kind === 'stub') {
    const s = m.s, ry = Math.max(1.6, s.pr * Math.max(0, open)), hx = s.cx + lx * s.gx, hy = s.py + ly * s.gy;
    const gr = s.g * Math.max(0, Math.min(1, (open - 0.45) / 0.3));
    return {
      body: stubBody(s) + ellCCW(hx, hy, s.pr, ry) + (gr > 0.3 ? circCW(hx + s.pr * 0.64, hy - ry * 0.77, gr) : ''), feet: '',
      clip: '', pupil: null, fit: false, eyeC: { cx: s.cx, cy: s.py },
    };
  }
  const e = m.eye, h = e.h * open, pu = m.pupil;
  return {
    body: m.body + (h > 0.6 ? almCCW(e.cx, e.cy, e.a, h) : ''), feet: m.feet || '',
    clip: h > 0.6 ? almCW(e.cx, e.cy, e.a, h) : '',
    pupil: h > 0.6 ? { cx: pu.cx + lx * (e.a - pu.r) * 0.6, cy: pu.cy + ly * (e.h - pu.r) * 0.7, r: pu.r } : null,
    fit: h >= pu.r, eyeC: { cx: e.cx, cy: e.cy },
  };
}
// цельный контур знака одним path
// (зрачок рисуется, только если целиком помещается в раскрытый глаз — иначе нужен clipPath, см. geom)
function flat(m, st = {}) {
  const g = geom(m, st);
  return g.body + (g.pupil && g.fit ? circCW(g.pupil.cx, g.pupil.cy, g.pupil.r) : '') + g.feet;
}

// ── Связки знака с надписью ────────────────────────────────────────────
// WM: { corm|manr: { one, l1, l2 } }, у каждой строки { d, w, cap } — путь в кегле 100, базовая линия y = 0
function lockupParts(m, WM, type = 'h', font = 'corm') {
  const [bx, by, bw, bh] = m.bb, H = bh, W = WM[font];
  const eyeY = geom(m).eyeC.cy;
  const parts = [], mark = { x: 0, y: 0 };
  let vb;
  if (type === 'h') {
    const s = (0.28 * H) / W.one.cap, gap = 0.3 * H;
    const tx = bx + bw + gap, base = eyeY + (0.28 * H) / 2;
    parts.push({ d: W.one.d, x: tx, y: base, s });
    vb = [bx, by, bw + gap + W.one.w * s, bh];
  } else if (type === '2') {
    const cap = 0.22 * H, s = cap / W.l1.cap, gap = 0.28 * H, lead = cap * 1.95;
    const tx = bx + bw + gap, b1 = eyeY - lead / 2 + cap / 2;
    parts.push({ d: W.l1.d, x: tx, y: b1, s }, { d: W.l2.d, x: tx, y: b1 + lead, s });
    vb = [bx, by, bw + gap + Math.max(W.l1.w, W.l2.w) * s, bh];
  } else {
    const cap = 0.17 * H, s = cap / W.one.cap, tw = W.one.w * s, gap = 0.26 * H;
    const cx = bx + bw / 2, base = by + bh + gap + cap;
    parts.push({ d: W.one.d, x: cx - tw / 2, y: base, s });
    const left = Math.min(bx, cx - tw / 2), right = Math.max(bx + bw, cx + tw / 2);
    vb = [left, by, right - left, bh + gap + cap];
  }
  return { vb, parts, mark };
}
function lockupInner(m, WM, type, font, st) {
  const L = lockupParts(m, WM, type, font);
  let s = `<path d="${flat(m, st)}"/>`;
  for (const p of L.parts) s += `<path transform="translate(${f(p.x)} ${f(p.y)}) scale(${f(p.s * 1e4) / 1e4})" d="${p.d}"/>`;
  return { vb: L.vb, inner: s };
}
