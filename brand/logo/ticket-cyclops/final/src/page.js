(() => {
const NS = 'http://www.w3.org/2000/svg';
const RM = matchMedia('(prefers-reduced-motion: reduce)').matches;
const $ = s => document.querySelector(s);
const byId = id => MARKS.find(m => m.id === id);
const padBB = (bb, p) => [bb[0] - p, bb[1] - p, bb[2] + 2 * p, bb[3] + 2 * p];
const vbs = a => a.map(f).join(' ');
const el = (tag, attrs = {}) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); return e; };

// ── тексты ─────────────────────────────────────────────────────────────
const TXT = {
  bilet: {
    tag: 'Мастер-знак',
    line: 'Билет с прямыми углами, двумя круглыми вырезами на каждом торце и одним глазом. Ног нет: в покое это просто билет, характер — во взгляде.',
    lineage: ['26 «С двух концов» — 9', '75 с миндалиной — 8', 'силуэт — эскиз владельца'],
    pros: [
      'Силуэт из эскиза владельца: прямоугольник и круглые вырезы — спокойная форма, которая держится на 16 px и читается без подписи.',
      'Без ног — дальше всех от Dice и спокоен там, где платят: в шапке, у кнопки оплаты, на билете.',
      'Глаз-миндалина продолжает нынешний логотип — узнаваемость не обнуляется.',
      'Билеты встают торец к торцу, вырезы смыкаются в круглые отверстия — из знака растёт лента.',
    ],
    fix: 'Билет 92 × 140, углы прямые. Вырезы — радиус 9 % ширины, делят торец на три равные полки. Миндалина — 62 % ширины, чуть выше центра. Зрачок сплошной и смотрит вправо — на надпись. Для 16 px свой рисунок: вырезы и глаз крупнее.',
    risk: 'Силуэт билета описателен для билетного сервиса — охрану даёт глаз. Нужен поиск по глазам (Венский код 02.09.01).',
    motion: 'Моргает раз в 4 секунды и следит за курсором; без курсора смотрит на надпись.',
    pattern: { name: 'Рулон', text: 'Билеты встают торец к торцу, вырезы смыкаются в круглые отверстия — лента из рулона. Все спят, один открыт и светится цветом жанра. Лента ползёт вверх: фон сторис, лоадер, оборот билета, мерч.' },
  },
  koreshok: {
    tag: 'По референсу',
    line: 'Половина билета после контроля. Прямой край с вырезами — линия отрыва, круглая чаша — нижнее веко; глаз смотрит вверх, на сцену.',
    lineage: ['референс владельца', 'перфорация 26', 'зрачок с бликом'],
    pros: [
      'Самый простой силуэт из финалистов: полукруг, три выреза, зрачок. Держится на 16 px и в вышивке.',
      'Смысл — корешок, который остаётся у зрителя: билет сработал, зритель уже в зале.',
      'Блик оживляет взгляд без миндалины: глаз живой даже в одну краску.',
      'Низкий широкий силуэт ровно встаёт в строку с надписью.',
    ],
    fix: 'Полукруг, три выреза радиусом 6 % ширины через 30 % ширины. Зрачок — круг в 30 % ширины чуть ниже середины чаши, блик — на краю зрачка справа сверху. Для 16 px вырезы и зрачок крупнее.',
    risk: 'Круглый глаз с бликом — частый мотив: охрану даёт сочетание с вырезами линии отрыва. В квадратной иконке полукруг занимает половину высоты.',
    motion: 'Смотрит вверх, на сцену; моргает — зрачок сжимается в щель.',
    pattern: { name: 'Амфитеатр', text: 'Корешки рядами дугой, как места в зале; все спят. Один просыпается, светится цветом жанра и смотрит на сцену — как выбранное место на схеме.' },
  },
  portal: {
    tag: 'Запасной',
    line: 'Ноги не приставлены, а вырезаны из тела аркой — проём сцены внутри билета.',
    lineage: ['119, 120 — оставлены владельцем', '125 — раунд 10'],
    pros: [
      'Ноги — часть силуэта, а не отдельные палочки: от Dice далеко.',
      'Арка читается как портал сцены — театр без маски и занавеса.',
      'Крупный глаз 120 держит характер.',
    ],
    fix: '5 зубцов только сверху, арка 30 % ширины и 40 % высоты, тавров нет. Для 16 px — 3 зубца и широкая арка.',
    risk: 'Низ без зубцов — билет читается слабее. Арка — театральный символ, а такие в первых раундах не прошли.',
    motion: 'Взгляд обходит зал слева направо и останавливается на зрителе; моргает.',
    pattern: { name: 'Анфилада', text: 'Сетка порталов — коридор дверей; все глаза разом следят за курсором. Фон промо и пустых состояний.' },
  },
};

// ── статичная графика ────────────────────────────────────────────────
const pick = (m, h) => (h <= 24 && m.small ? m.small : m);
function svgMark(m, h, color, st, cls = '') {
  const s = pick(m, h);
  return `<svg class="${cls}" viewBox="${vbs(s.bb)}" style="height:${h}px;fill:${color}" aria-hidden="true"><path d="${flat(s, st)}"/></svg>`;
}
function svgLock(m, type, font, h, color, extra = '') {
  const s = h <= 30 && m.small ? m.small : m;
  const L = lockupInner(s, WM, type, font);
  return `<svg viewBox="${vbs(L.vb)}" style="height:${h}px;fill:${color};max-width:100%;overflow:visible" role="img" aria-label="Ticket to Show" ${extra}>${L.inner}</svg>`;
}

// ── движение ────────────────────────────────────────────────────────
const ANIMS = [], LOOPS = [], VIS = new Set();
let AID = 0;
const io = new IntersectionObserver(es => es.forEach(e => e.isIntersecting ? VIS.add(e.target) : VIS.delete(e.target)), { rootMargin: '80px' });
const watch = h => { if (!h.__w) { h.__w = 1; io.observe(h); } };
const mouse = { x: 0, y: 0, t: -1e9 };
addEventListener('pointermove', e => { mouse.x = e.clientX; mouse.y = e.clientY; mouse.t = performance.now(); }, { passive: true });

const blink = (t, per, off = 0) => { const p = (((t + off) % per) + per) % per; return p < 0.22 ? Math.abs(Math.cos(p / 0.22 * Math.PI)) : 1; };
const easeIO = x => x < 0.5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2;
const hop = x => (x > 0 && x < 1 ? Math.sin(x * Math.PI) : 0);
let rects = new Map();
const rectOf = h => { let r = rects.get(h); if (!r) { r = h.getBoundingClientRect(); rects.set(h, r); } return r; };
function lookAt(a, idle) {
  if (a.follow && performance.now() - mouse.t < 2600) {
    let cx, cy;
    if (a.center) [cx, cy] = a.center();
    else { const r = rectOf(a.g); cx = r.left + r.width / 2; cy = r.top + r.height * 0.42; }
    const dx = mouse.x - cx, dy = mouse.y - cy, d = Math.hypot(dx, dy) || 1, k = Math.min(1, d / 240);
    return [dx / d * k, dy / d * k];
  }
  return idle;
}
const towards = (a, tg, k = 0.1) => { a.st.lx += (tg[0] - a.st.lx) * k; a.st.ly += (tg[1] - a.st.ly) * k; };
const DRIVE = {
  bilet(a, t) {
    a.st.open = blink(t, 4.2, a.phase);
    const p = (((t + a.phase) % 9) + 9) % 9;
    const idle = p < 3.2 ? [0.75, -0.1] : p < 4.4 ? [0, 0] : p < 6.2 ? [-0.8, 0.15] : p < 7.4 ? [0.2, -0.75] : [0.75, -0.1];
    towards(a, lookAt(a, idle));
  },
  koreshok(a, t) {
    a.st.open = blink(t, 3.8, a.phase + 0.5);
    const p = (((t + a.phase) % 8) + 8) % 8;
    const idle = p < 2.6 ? [0, -1] : p < 3.8 ? [0.9, -0.2] : p < 5 ? [-0.9, -0.2] : p < 6.4 ? [0.2, 0.7] : [0, -1];
    towards(a, lookAt(a, idle), 0.09);
  },
  portal(a, t) {
    a.st.open = blink(t, 5, a.phase + 1.3);
    const p = (((t + a.phase) % 6.4) + 6.4) % 6.4;
    const idle = p < 2.6 ? [-0.9 + 1.8 * easeIO(p / 2.6), 0.15] : p < 3.4 ? [0.9 * (1 - easeIO((p - 2.6) / 0.8)), 0.15 * (1 - easeIO((p - 2.6) / 0.8))] : [0, 0];
    towards(a, lookAt(a, idle), 0.12);
  },
  still() {},
};
function draw(a) {
  const gm = geom(a.m, a.st);
  a.b.setAttribute('d', gm.body);
  a.c.setAttribute('d', gm.clip || 'M0 0Z');
  const p = gm.pupil;
  if (p) { a.p.setAttribute('cx', f(p.cx)); a.p.setAttribute('cy', f(p.cy)); a.p.setAttribute('r', f(p.r)); } else a.p.setAttribute('r', '0');
  a.up.setAttribute('transform', `translate(0 ${f(a.st.bob || 0)})`);
  if (a.m.feetP) a.ft.setAttribute('d', a.m.feetP.map(([x, y, r], i) => humpCW(x, y + ((i ? a.st.fr : a.st.fl) || 0), r)).join(''));
  else a.ft.setAttribute('d', a.m.feet || '');
}
function animInto(parent, m, o = {}) {
  const id = 'ac' + AID++;
  const g = el('g');
  g.innerHTML = `<clipPath id="${id}"><path/></clipPath><g class="up"><path class="b"/><circle class="p" clip-path="url(#${id})"/></g><path class="ft"/>`;
  if (o.fill) g.style.fill = o.fill;
  if (o.transform) g.setAttribute('transform', o.transform);
  parent.appendChild(g);
  const host = o.host || (parent.ownerSVGElement || parent).closest('section, .mock, .hero, .rk') || parent;
  const a = {
    m, g, host, up: g.querySelector('.up'), b: g.querySelector('.b'), p: g.querySelector('.p'),
    c: g.querySelector('clipPath path'), ft: g.querySelector('.ft'),
    st: Object.assign({ open: 1, lx: 0, ly: 0, bob: 0, fl: 0, fr: 0 }, o.state || {}),
    drive: o.drive || DRIVE[o.kind || m.id] || DRIVE.bilet, phase: o.phase || 0,
    follow: o.follow !== false, center: o.center || null, group: o.group || '',
  };
  draw(a);
  if (!RM && !o.static) { ANIMS.push(a); watch(host); }
  return a;
}
function tick(now) {
  rects = new Map();
  const t = now / 1000;
  for (const a of ANIMS) if (VIS.has(a.host)) { a.drive(a, t); draw(a); }
  for (const L of LOOPS) if (VIS.has(L.host)) L.fn(t);
  requestAnimationFrame(tick);
}
const loop = (host, fn) => { if (RM) return; LOOPS.push({ host, fn }); watch(host); };

// анимированная связка: знак живой, надпись в кривых
function animLock(box, m, type, font, color, style = '') {
  const L = lockupInner(m, WM, type, font), parts = lockupParts(m, WM, type, font);
  const svg = el('svg', { viewBox: vbs(L.vb), role: 'img', 'aria-label': 'Ticket to Show', style: `fill:${color};overflow:visible;${style}` });
  box.appendChild(svg);
  const a = animInto(svg, m, {});
  for (const p of parts.parts) svg.appendChild(el('path', { d: p.d, transform: `translate(${f(p.x)} ${f(p.y)}) scale(${f(p.s * 1e4) / 1e4})` }));
  return a;
}

// ── построение ──────────────────────────────────────────────────────
function construct(m) {
  const vb = padBB(m.bb, 36), t = m.t, n = t.n, step = (t.x1 - t.x0) / (2 * n);
  const X0 = vb[0], Y0 = vb[1], X1 = vb[0] + vb[2], Y1 = vb[1] + vb[3];
  if (m.kind !== 'eye') return construct2(m, vb);
  const L = (x1, y1, x2, y2, c = 'var(--n800)', w = 0.4, da = '') => `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${c}" stroke-width="${w}" ${da ? `stroke-dasharray="${da}"` : ''}/>`;
  const C = (cx, cy, r, c = 'var(--n500)', w = 0.45, da = '2 1.6') => `<circle cx="${f(cx)}" cy="${f(cy)}" r="${f(r)}" fill="none" stroke="${c}" stroke-width="${w}" ${da ? `stroke-dasharray="${da}"` : ''}/>`;
  const T = (x, y, s, anchor = 'start') => `<text x="${f(x)}" y="${f(y)}" font-size="5" letter-spacing=".4" fill="var(--n400)" text-anchor="${anchor}">${s}</text>`;
  let s = `<svg viewBox="${vbs(vb)}" font-family="Manrope, sans-serif" aria-hidden="true"><defs><clipPath id="cv-${m.id}"><rect x="${X0}" y="${Y0}" width="${vb[2]}" height="${vb[3]}"/></clipPath></defs><g clip-path="url(#cv-${m.id})">`;
  const bx = t.bites ? t.bites.map(v => (t.x0 + t.x1) / 2 + v) : [];
  if (t.bites) { // круглые вырезы
    for (const x of [t.x0, ...bx, t.x1]) s += L(x, Y0, x, Y1);
    s += L(X0, t.y0, X1, t.y0) + L(X0, t.y1, X1, t.y1);
  } else { // зубцы
    for (let k = 0; k <= 2 * n; k++) s += L(t.x0 + k * step, Y0, t.x0 + k * step, Y1);
    s += L(X0, t.y0, X1, t.y0) + L(X0, t.y0 - t.d, X1, t.y0 - t.d);
    if (m.id !== 'portal') s += L(X0, t.y1, X1, t.y1) + L(X0, t.y1 + t.d, X1, t.y1 + t.d);
  }
  s += `<path d="${flat(m)}" fill="var(--n850)" stroke="var(--n300)" stroke-width=".5" stroke-linejoin="round"/>`;
  if (t.rc) for (const [x, y] of [[t.x0, t.y0], [t.x1, t.y0], [t.x1, t.y1], [t.x0, t.y1]]) s += C(x, y, t.rc);
  for (const x of bx) s += C(x, t.y0, t.rb) + C(x, t.y1, t.rb);
  const eye = m.eye, R = almR(eye.a, eye.h), pu = m.pupil;
  s += C(eye.cx, eye.cy - eye.h + R, R) + C(eye.cx, eye.cy + eye.h - R, R);
  s += L(eye.cx - eye.a, eye.cy, eye.cx + eye.a, eye.cy, 'var(--n500)', 0.45);
  s += C(pu.cx, pu.cy, pu.r, 'var(--n100)', 0.5, '');
  if (m.id === 'portal') s += C(100, t.y1 - t.ah + t.aw / 2, t.aw / 2);
  if (m.feetP) for (const [x, y, r] of m.feetP) s += C(x, y, r);
  s += '</g>';
  const w = t.x1 - t.x0;
  if (t.bites) {
    s += T(t.x1 + 4, t.y0 + 12, `R = ${Math.round(t.rb / w * 100)} %`);
    s += T(t.x0 - 4, t.y0 + 12, `${bx.length} выреза`, 'end');
  } else {
    s += T(t.x1 + 4, t.y0 - t.d / 2 + 2, `d = ${Math.round(t.d / w * 100)} %`);
    s += T(t.x0 - 4, t.y0 - t.d / 2 + 2, `${n} зубца`.replace('5 зубца', '5 зубцов'), 'end');
  }
  s += T(eye.cx, eye.cy + eye.h + 9, `глаз ${Math.round(eye.a * 2 / w * 100)} % ширины`, 'middle');
  return s + '</svg>';
}
// построение «Корешка» (полукруг)
function construct2(m, vb) {
  const X0 = vb[0], Y0 = vb[1], X1 = vb[0] + vb[2], Y1 = vb[1] + vb[3];
  const L = (x1, y1, x2, y2, c = 'var(--n800)', w = 0.4, da = '') => `<line x1="${f(x1)}" y1="${f(y1)}" x2="${f(x2)}" y2="${f(y2)}" stroke="${c}" stroke-width="${w}" ${da ? `stroke-dasharray="${da}"` : ''}/>`;
  const C = (cx, cy, r, c = 'var(--n500)', w = 0.45, da = '2 1.6') => `<circle cx="${f(cx)}" cy="${f(cy)}" r="${f(r)}" fill="none" stroke="${c}" stroke-width="${w}" ${da ? `stroke-dasharray="${da}"` : ''}/>`;
  const T = (x, y, s, anchor = 'start') => `<text x="${f(x)}" y="${f(y)}" font-size="5" letter-spacing=".4" fill="var(--n400)" text-anchor="${anchor}">${s}</text>`;
  let s = `<svg viewBox="${vbs(vb)}" font-family="Manrope, sans-serif" aria-hidden="true"><defs><clipPath id="cv-${m.id}"><rect x="${X0}" y="${Y0}" width="${vb[2]}" height="${vb[3]}"/></clipPath></defs><g clip-path="url(#cv-${m.id})">`;
  let lab = '';
  {
    const k = m.s, w = 2 * k.R;
    s += L(X0, k.yc, X1, k.yc) + L(k.cx, Y0, k.cx, Y1);
    for (const v of k.bites) s += L(k.cx + v, Y0, k.cx + v, Y1);
    s += L(X0, k.py, X1, k.py);
    s += `<path d="${flat(m)}" fill="var(--n850)" stroke="var(--n300)" stroke-width=".5" stroke-linejoin="round"/>`;
    s += C(k.cx, k.yc, k.R);
    for (const v of k.bites) s += C(k.cx + v, k.yc, k.rb);
    s += C(k.cx, k.py, k.pr, 'var(--n100)', 0.5, '') + C(k.cx + k.pr * 0.64, k.py - k.pr * 0.77, k.g);
    lab = T(k.cx - k.R - 4, k.yc + 2, `${k.bites.length} выреза`, 'end') + T(k.cx + k.R + 4, k.py + 2, `зрачок ${Math.round(2 * k.pr / w * 100)} %`) +
      T(k.cx, k.yc + k.R + 9, `полукруг R = ${Math.round(k.R / 2)} % поля`, 'middle');
  }
  return s + '</g>' + lab + '</svg>';
}

// ── секции знаков ──────────────────────────────────────────────────
function states(m) {
  const S = [];
  if (m.id === 'bilet') S.push(['открыт', m, {}], ['спит', m, { open: 0.06 }], ['смотрит на надпись', m, { lx: 1, ly: -0.2 }], ['стоит', m.stand, {}]);
  if (m.id === 'koreshok') S.push(['открыт', m, {}], ['спит', m, { open: 0.06 }], ['на сцену', m, { ly: -1 }], ['в сторону', m, { lx: -1, ly: 0.3 }]);
  if (m.id === 'portal') S.push(['открыт', m, {}], ['спит', m, { open: 0.06 }], ['налево', m, { lx: -1, ly: 0.3 }], ['на зрителя', m, { lx: 0.3 }]);
  return S.map(([n, mm, st]) => {
    const g = geom(mm, st), cid = 'sc' + AID++;
    const pu = g.pupil ? `<circle cx="${f(g.pupil.cx)}" cy="${f(g.pupil.cy)}" r="${f(g.pupil.r)}" clip-path="url(#${cid})"/>` : '';
    return `<figure><svg viewBox="${vbs(padBB(mm.bb, 2))}" style="fill:var(--n100)"><clipPath id="${cid}"><path d="${g.clip || 'M0 0Z'}"/></clipPath><path d="${g.body}${g.feet}"/>${pu}</svg><figcaption>${n}</figcaption></figure>`;
  }).join('');
}
function sizes(m) {
  const hs = m.bb[2] > m.bb[3] * 1.5 ? [16, 24, 32, 48] : [16, 24, 32, 48, 72]; // широкому знаку 72 px не помещается в ряд
  const row = (c) => hs.map(h => `<figure>${svgMark(m, h, c)}<figcaption>${h}</figcaption></figure>`).join('');
  return `<div class="sizes"><div class="sd">${row('var(--n100)')}</div><div class="sl">${row('var(--l-n100)')}</div></div>`;
}
function markSection(m) {
  const T = TXT[m.id];
  const sec = document.createElement('section');
  sec.className = 'wrap sec mk'; sec.id = 'm-' + m.id;
  sec.innerHTML = `
  <div class="mk-head">
    <div class="stage"><span class="hint t-caption">Наведите курсор</span></div>
    <div>
      <div class="mk-tagrow"><span class="mk-rank">${m.rank}</span><span class="tagx">${T.tag}</span></div>
      <h2 class="mk-title">${m.name}</h2>
      <p class="mk-line">${T.line}</p>
      <div class="lineage">${T.lineage.map(x => `<span>${x}</span>`).join('')}</div>
      <ul class="list pros">${T.pros.map(x => `<li>${x}</li>`).join('')}</ul>
      <div class="box"><span class="t-caption">Доводка</span><p>${T.fix}</p></div>
      <div class="box"><span class="t-caption">Риск</span><p>${T.risk}</p></div>
    </div>
  </div>
  <div class="grid3">
    <div class="panel construct"><div class="t-caption"><span>Построение</span><span>поле 200 × 200</span></div>${construct(m)}</div>
    <div class="col">
      <div class="panel"><div class="t-caption"><span>Размеры, px</span><span>16 и 24 — свой рисунок</span></div>${sizes(m)}</div>
      <div class="panel"><div class="t-caption"><span>Состояния</span><span>${T.motion}</span></div><div class="poses">${states(m)}</div></div>
    </div>
  </div>
  <div class="locks">
    <div class="lock" data-l="h"><span class="t-caption">Строка</span></div>
    <div class="lock l" data-l="2"><span class="t-caption">Две строки</span></div>
    <div class="lock" data-l="v"><span class="t-caption">Столбик</span></div>
  </div>
  <div class="pattern"><div class="cap"><b>${T.pattern.name}</b><span>${T.pattern.text}</span></div></div>`;
  $('#marks').appendChild(sec);
  // большой живой знак
  const st = sec.querySelector('.stage');
  const svg = el('svg', { class: 'big', viewBox: vbs(padBB(m.bb, 10)), style: 'fill:var(--n100)' });
  st.prepend(svg);
  animInto(svg, m, { host: sec });
  // связки
  sec.querySelector('[data-l="h"]').insertAdjacentHTML('beforeend', '');
  animLock(sec.querySelector('[data-l="h"]'), m, 'h', 'corm', 'var(--n100)', 'height:56px;max-width:100%');
  animLock(sec.querySelector('[data-l="2"]'), m, '2', 'corm', 'var(--l-n100)', 'height:64px;max-width:100%');
  animLock(sec.querySelector('[data-l="v"]'), m, 'v', 'corm', 'var(--n100)', 'height:120px;max-width:100%');
  PATTERNS[m.id](sec.querySelector('.pattern'), m);
}

// ── паттерны ───────────────────────────────────────────────────────
const GLOWS = ['var(--glow-cool)', 'var(--glow-warm)', 'var(--glow-green)'];
function patSvg(box, W, H) {
  const svg = el('svg', { viewBox: `0 0 ${W} ${H}`, preserveAspectRatio: 'xMidYMid slice', 'aria-hidden': 'true' });
  svg.style.aspectRatio = `${W} / ${H}`;
  svg.innerHTML = `<defs><radialGradient id="gl-${box.parentNode.id}"><stop offset="0" stop-color="currentColor" stop-opacity=".55"/><stop offset="1" stop-color="currentColor" stop-opacity="0"/></radialGradient></defs>`;
  box.prepend(svg);
  return svg;
}
const glowEl = (svg, r) => el('circle', { r, fill: `url(#gl-${svg.parentNode.parentNode.id})` });

const PATTERNS = {
  // рулон: колонны билетов торец к торцу ползут вверх, вырезы смыкаются в отверстия; один открыт
  bilet(box, m) {
    const W = 1200, H = 440, t = m.t, pitchX = 128, pitchY = (t.y1 - t.y0) + 3;
    const R = Math.ceil(H / pitchY) + 1, tileH = R * pitchY, cols = Math.ceil(W / pitchX) + 1;
    const svg = patSvg(box, W, H), sec = box.closest('section');
    const closed = flat(m, { open: 0.07 });
    const colG = [];
    for (let c = 0; c < cols; c++) {
      const g = el('g'); svg.appendChild(g);
      const x = c * pitchX - 40 - t.x0, hero = c === 4;
      for (let r = 0; r < 2 * R; r++) {
        const y = r * pitchY - t.y0;
        if (hero && r % R === 1) {
          const gl = glowEl(svg, 120); gl.setAttribute('cx', x + 100); gl.setAttribute('cy', y + m.eye.cy); gl.style.color = 'var(--glow-cool)'; g.appendChild(gl);
          animInto(g, m, { fill: 'var(--n100)', transform: `translate(${x} ${y})`, host: sec, phase: 0 });
        } else g.appendChild(el('path', { d: closed, transform: `translate(${x} ${y})`, fill: 'var(--n850)' }));
      }
      colG.push({ g, speed: 14 + ((c * 7) % 5) * 3, off: (c * 53) % pitchY });
    }
    const set = (tt) => colG.forEach(C => C.g.setAttribute('transform', `translate(0 ${f(-((tt * C.speed + C.off) % tileH))})`));
    set(0); loop(sec, set);
  },
  // амфитеатр: корешки рядами дугой смотрят на сцену; один просыпается
  koreshok(box, m) {
    const W = 1200, H = 440, sec = box.closest('section'), E = geom(m).eyeC;
    const svg = patSvg(box, W, H);
    const stage = el('rect', { x: 380, y: 0, width: 440, height: 6, fill: 'var(--n700)' }); svg.appendChild(stage);
    const sc = 0.34, seats = [], C = [600, -380];
    const closed = flat(m, { open: 0.07 });
    for (let r = 0; r < 5; r++) {
      const rad = 470 + r * 80, tot = 0.98, n = Math.floor(tot * rad / 56) + 1;
      for (let i = 0; i < n; i++) {
        const ang = Math.PI / 2 + (i / (n - 1) - 0.5) * tot;
        const x = C[0] + Math.cos(ang) * rad, y = C[1] + Math.sin(ang) * rad;
        const rot = (ang - Math.PI / 2) * 180 / Math.PI;
        const tr = `translate(${f(x)} ${f(y)}) rotate(${f(rot)}) scale(${sc}) translate(-100 ${-E.cy})`;
        const p = el('path', { d: closed, transform: tr, fill: 'var(--n850)' }); svg.appendChild(p);
        if (y > 60 && y < H - 70) seats.push({ p, tr, x, y });
      }
    }
    const gl = glowEl(svg, 70); gl.style.transition = 'opacity .8s'; gl.style.opacity = 0; svg.insertBefore(gl, stage.nextSibling);
    const hero = animInto(svg, m, { fill: 'var(--n850)', host: sec, drive: DRIVE.still, follow: false, state: { open: 0.07, ly: -1 } });
    hero.g.style.transition = 'fill .8s';
    let cur = null, t0 = -99, k = 3;
    const next = (tt) => {
      if (cur) cur.p.style.visibility = '';
      cur = seats[(k = (k + 11) % seats.length)]; t0 = tt;
      cur.p.style.visibility = 'hidden'; hero.g.setAttribute('transform', cur.tr);
      gl.setAttribute('cx', f(cur.x)); gl.setAttribute('cy', f(cur.y)); gl.style.color = GLOWS[k % 3];
    };
    next(0);
    loop(sec, tt => {
      if (tt - t0 > 4.4) next(tt);
      const p = tt - t0, on = p > 0.4 && p < 3.9;
      hero.st.open = on ? Math.min(1, (p - 0.4) / 0.3) * blink(tt, 2.2, 0.6) : 0.07;
      hero.st.ly = -1; hero.st.lx = on ? Math.sin(p * 1.4) * 0.5 : 0;
      hero.st.bob = on ? -5 * hop((p - 1.2) / 0.45) : 0;
      hero.g.style.fill = on ? 'var(--n100)' : 'var(--n850)'; gl.style.opacity = on ? 1 : 0;
      draw(hero);
    });
  },
  // анфилада: сетка порталов, все глаза следят за курсором
  portal(box, m) {
    const W = 1200, H = 440, sec = box.closest('section');
    const svg = patSvg(box, W, H), sc = 0.56, px = 138, py = 132;
    const cols = Math.ceil(W / px) + 1, rows = 4;
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const x = c * px + (r % 2 ? px / 2 : 0) - 40, y = r * py - 30;
      const hero = r === 1 && c === 4;
      const tr = `translate(${x} ${y}) scale(${sc})`;
      animInto(svg, m, {
        fill: hero ? 'var(--n100)' : 'var(--n850)', transform: tr, host: sec, phase: (c * 0.13 + r * 0.31),
        center: () => { const R = rectOf(svg), k = R.width / W; return [R.left + (x + 100 * sc) * k, R.top + (y + 84 * sc) * k]; },
      });
    }
  },
};

// ── рейтинг ────────────────────────────────────────────────────────
function rank() {
  const box = $('#rank');
  for (const m of MARKS) {
    const T = TXT[m.id];
    const a = document.createElement('a');
    a.className = 'rk' + (m.rank === 1 ? ' first' : ''); a.href = '#m-' + m.id;
    a.innerHTML = `<div class="rk-top"><span class="rk-n">${m.rank}</span><span class="tagx">${T.tag}</span></div><div class="rk-mark"></div><div class="rk-name">${m.name}</div><div class="rk-line">${T.line}</div>`;
    box.appendChild(a);
    const svg = el('svg', { viewBox: vbs(padBB(m.bb, 6)), style: 'fill:var(--n100);overflow:visible' });
    a.querySelector('.rk-mark').appendChild(svg);
    animInto(svg, m, { host: box.closest('section'), phase: m.rank * 1.7 });
  }
}

// ── надпись ────────────────────────────────────────────────────────
function wordmark() {
  const m = MARKS[0];
  const hdr = (font, light) => `<div class="hdr${light ? ' light' : ''}">${svgLock(m, 'h', font, 36, light ? 'var(--l-n100)' : 'var(--n100)')}<nav><span>Афиша</span><span>Театр</span></nav><span class="grow"></span><span class="btnx">Купить</span></div>`;
  $('#cmp').innerHTML = `
    <div class="cmp-row"><span class="t-caption">Cormorant Garamond Medium — основной</span>${hdr('corm')}</div>
    <div class="cmp-row"><span class="t-caption">Manrope Bold — сливается с меню и кнопкой</span>${hdr('manr')}</div>
    <div class="cmp-row"><span class="t-caption">Cormorant, светлая тема</span>${hdr('corm', true)}</div>`;
  const one = (font, h) => { const w = WM[font].one; return `<svg viewBox="0 ${f(-w.cap - 6)} ${f(w.w)} ${f(w.cap + 12)}" style="height:${h}px;max-width:100%;fill:var(--n100)"><path d="${w.d}"/></svg>`; };
  $('#spec').innerHTML = `
    <div><span class="t-caption">Cormorant Garamond 500 · .1em</span>${one('corm', 64)}</div>
    <div><span class="t-caption">Manrope 700 · .16em — запасной</span>${one('manr', 64)}</div>
    <div><span class="t-caption">Связки · Cormorant</span>${svgLock(m, 'h', 'corm', 44, 'var(--n100)')}${svgLock(m, '2', 'corm', 52, 'var(--n100)')}</div>
    <div><span class="t-caption">Связки · Manrope</span>${svgLock(m, 'h', 'manr', 44, 'var(--n100)')}${svgLock(m, '2', 'manr', 52, 'var(--n100)')}</div>`;
}

// ── айдентика ──────────────────────────────────────────────────────
function barcode(seed = 7) {
  let x = 0, s = '', r = seed;
  const rnd = () => (r = (r * 9301 + 49297) % 233280) / 233280;
  while (x < 300) { const w = 1 + Math.floor(rnd() * 3.2); if (rnd() > 0.38) s += `<rect x="${x}" y="0" width="${w}" height="48"/>`; x += w + 1; }
  return `<svg viewBox="0 0 300 48" preserveAspectRatio="none" style="fill:var(--premium-ink)">${s}</svg>`;
}
function perf(m) { // линия отрыва — круглые отверстия, как вырезы знака
  let s = '';
  for (let x = 5; x < 380; x += 10) s += `<circle cx="${x}" cy="5" r="2"/>`;
  return `<svg viewBox="0 0 380 10" preserveAspectRatio="xMidYMid slice" style="fill:var(--l-n700)">${s}</svg>`;
}
function miniPattern(m) {
  const t = m.t, px = (t.x1 - t.x0) + 26, py = (t.y1 - t.y0) + t.d + 8, ey = geom(m).eyeC.cy;
  let s = '';
  const closed = flat(m, { open: 0.07 });
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
    const x = c * px - t.x0 - 30, y = r * py - t.y0 - 40 + (c % 2 ? py / 2 : 0), hero = c === 1 && r === 1;
    s += (hero ? `<circle cx="${x + 100}" cy="${f(y + ey)}" r="110" fill="url(#mg)"/>` : '') + `<path d="${hero ? flat(m) : closed}" transform="translate(${f(x)} ${f(y)})" fill="${hero ? 'var(--n100)' : 'var(--n850)'}"/>`;
  }
  return `<svg viewBox="0 0 ${4 * px - 60} ${3.4 * py}" preserveAspectRatio="xMidYMin slice"><defs><radialGradient id="mg"><stop offset="0" stop-color="var(--glow-cool)" stop-opacity=".5"/><stop offset="1" stop-color="var(--glow-cool)" stop-opacity="0"/></radialGradient></defs>${s}</svg>`;
}
let MOCK_ANIMS = [];
function mocks(m) {
  // убрать старые живые знаки макетов
  for (const a of MOCK_ANIMS) { const i = ANIMS.indexOf(a); if (i >= 0) ANIMS.splice(i, 1); }
  MOCK_ANIMS = [];
  const stand = m.stand || m;
  $('#mocks').innerHTML = `
  <div class="mock w8"><span class="t-caption">Шапка сайта · обе темы</span><div class="area" style="flex-direction:column;align-items:stretch;gap:12px">
    <div class="hdr">${svgLock(m, 'h', 'corm', 38, 'var(--n100)')}<nav><span>Афиша</span><span>Театр</span><span>Концерты</span></nav><span class="grow"></span><span class="srch">Поиск</span><span class="ico">☾</span></div>
    <div class="hdr light">${svgLock(m, 'h', 'corm', 38, 'var(--l-n100)')}<nav><span>Афиша</span><span>Театр</span><span>Концерты</span></nav><span class="grow"></span><span class="srch">Поиск</span><span class="ico">☀</span></div>
  </div></div>
  <div class="mock"><span class="t-caption">Иконка, вкладка, аватар</span><div class="area" style="flex-direction:column;gap:14px">
    <div style="display:flex;gap:14px;align-items:flex-end">
      <div class="apps"><div class="appicon">${svgMark(m, 48, 'var(--n100)')}</div>Ticket to Show</div>
      <div class="apps"><div class="appicon l">${svgMark(m, 48, 'var(--l-n100)')}</div>светлая</div>
      <div class="apps"><div class="appicon s">${svgMark(m, 24, 'var(--n100)')}</div>24</div>
    </div>
    <div class="tab">${svgMark(m, 16, 'var(--n100)')}<span>Ticket to Show — афиша</span><span class="x">×</span></div>
    <div class="tab l">${svgMark(m, 16, 'var(--l-n100)')}<span>Ticket to Show — афиша</span><span class="x">×</span></div>
    <div style="display:flex;gap:12px;align-items:center"><div class="ava">${svgMark(m, 48, 'var(--n100)')}</div><div class="ava s">${svgMark(m, 22, 'var(--n100)')}</div></div>
  </div></div>
  <div class="mock"><span class="t-caption">Электронный билет · stone на ivory</span><div class="area">
    <div class="eticket"><div class="et-top">${svgLock(m, 'h', 'corm', 30, 'var(--stone)')}<span class="et-no">№ 004 512</span></div>
      <div class="et-title">ВИШНЁВЫЙ САД</div><div class="et-venue">Театр на набережной · Большая сцена</div>
      <div class="et-grid"><div><span>Дата</span><b>14.11</b></div><div><span>Время</span><b>19:00</b></div><div><span>Ряд</span><b>7</b></div><div><span>Место</span><b>12</b></div></div>
      <div class="et-perf">${perf(m)}</div><div class="bar">${barcode()}</div></div>
  </div></div>
  <div class="mock"><span class="t-caption">Термобилет · одна краска</span><div class="area">
    <div class="thermal">${svgLock(m, 'h', 'corm', 26, 'var(--thermal)')}<div class="ln"></div>
      <div class="ttl">ВИШНЁВЫЙ САД</div><div>Театр на набережной · Большая сцена</div>
      <div class="row"><span>14.11 · 19:00</span><span>РЯД 7 · МЕСТО 12</span></div><div class="ln"></div>
      <div style="height:34px">${barcode(13).replace('var(--premium-ink)', 'var(--thermal)')}</div></div>
  </div></div>
  <div class="mock"><span class="t-caption">Пост 4:5 · решение №34</span><div class="area">
    <div class="post" style="--g1:color-mix(in srgb, var(--glow-warm) 38%, transparent)"><div class="glow"></div>
      <div class="lg">${svgLock(m, 'h', 'corm', 26, 'var(--n100)')}</div>
      <div class="ey">Спектакль</div><div class="tt">Вишнёвый сад</div><div class="mt">14 ноября, 19:00 · Театр на набережной</div></div>
  </div></div>
  <div class="mock"><span class="t-caption">Сторис 9:16 · паттерн</span><div class="area">
    <div class="story"><div class="pat">${miniPattern(m)}</div><div class="fade"></div>
      <div class="ey">Концерт</div><div class="tt">Ночь органа</div><div class="mt">21 ноября, 20:00</div>${svgLock(m, 'h', 'corm', 22, 'var(--n100)')}</div>
  </div></div>
  <div class="mock"><span class="t-caption">Письмо · светлая тема</span><div class="area">
    <div class="mail"><div class="mh">${svgLock(m, 'h', 'corm', 32, 'var(--l-n100)')}</div>
      <div class="mb"><div class="t-caption" style="color:var(--l-n500)">Заказ оплачен</div><div class="tt">Билеты у вас</div><p>Вишнёвый сад · 14 ноября, 19:00 · ряд 7, место 12</p></div></div>
  </div></div>
  <div class="mock"><span class="t-caption">Мерч · шопер, значок, стикер</span><div class="area">
    <div class="tote">${svgMark(m, 84, 'var(--n100)', {}, 'm')}<svg viewBox="0 ${f(-WM.corm.one.cap - 4)} ${f(WM.corm.one.w)} ${f(WM.corm.one.cap + 8)}" style="width:128px;fill:var(--n100)"><path d="${WM.corm.one.d}"/></svg></div>
    <div style="display:flex;flex-direction:column;gap:18px;align-items:center"><div class="pin">${svgMark(m, 52, 'var(--stone)')}</div>
    <div class="sticker"><svg viewBox="${vbs(stand.bb)}" style="height:96px;fill:var(--n850)"><path d="${flat(stand)}"/></svg></div></div>
  </div></div>
  <div class="mock w8"><span class="t-caption">Футер сайта · «Рампа»</span><div class="area">
    <div class="foothdr"><div class="rampa"></div>
      <div class="fcols"><div>${svgLock(m, '2', 'corm', 46, 'var(--n100)')}</div>
        <div><span class="t-caption">Документы</span><a>Оферта</a><a>Политика</a><a>Правила</a></div>
        <div><span class="t-caption">Помощь</span><a>Возврат</a><a>Поддержка</a><a>Проверка билета</a></div>
        <div><span class="t-caption">Соцсети</span><a>Telegram</a><a>ВКонтакте</a><a>Дзен</a></div></div>
      <div class="fbot t-caption"><span>© Ticket to Show</span><span>Афиша Москвы</span></div></div>
  </div></div>
  <div class="mock"><span class="t-caption">Telegram и загрузка</span><div class="area" style="flex-direction:column">
    <div class="chat"><div class="bub">Билеты на «Вишнёвый сад» уже в профиле</div><div class="bub me"><span class="em" data-em></span></div></div>
    <div class="loader"><div class="lm" data-ld></div><span class="t-caption">Загрузка афиши</span></div>
  </div></div>`;
  const em = $('#mocks [data-em]'), ld = $('#mocks [data-ld]');
  for (const [box, phase] of [[em, 0.3], [ld, 2.1]]) {
    const svg = el('svg', { viewBox: vbs(padBB(m.bb, 4)), style: 'fill:var(--n100)' });
    box.appendChild(svg);
    MOCK_ANIMS.push(animInto(svg, m, { host: $('#identity'), phase }));
  }
}
function chips() {
  const box = $('#chips');
  for (const m of MARKS) {
    const b = document.createElement('button');
    b.className = 'chip' + (m.rank === 1 ? ' on' : ''); b.type = 'button';
    b.innerHTML = `${svgMark(m, 16, 'currentColor')}<span>${m.rank} · ${m.name}</span>`;
    b.onclick = () => { box.querySelectorAll('.chip').forEach(x => x.classList.toggle('on', x === b)); mocks(m); };
    box.appendChild(b);
  }
  mocks(MARKS[0]);
}

// ── цвет ───────────────────────────────────────────────────────────
function swatches() {
  const m = MARKS[0];
  const S = [
    ['Тёмная тема', '--n100 · #D6D6D2', 'var(--ink)', 'var(--n100)', 'var(--n500)', ''],
    ['Светлая тема', '--n100 · #0D0D0D · решение №35', 'var(--white)', 'var(--l-n100)', 'var(--l-n500)', ''],
    ['Билет, ivory', 'stone · #808174', 'var(--premium-bg)', 'var(--stone)', 'var(--l-n500)', ''],
    ['SMM, свечение жанра', 'знак плоский, свет — за ним', 'var(--ink)', 'var(--n100)', 'var(--n500)', 'background-image:radial-gradient(50% 45% at 50% 45%, color-mix(in srgb, var(--glow-cool) 45%, transparent), transparent 70%)'],
  ];
  $('#swatches').innerHTML = S.map(([n, h, bg, fg, cap, extra]) => `<div class="sw" style="background:${bg};${extra}"><span class="t-caption" style="color:${cap}">${n}</span><div class="mm">${svgMark(m, 120, fg)}</div><span class="hex" style="color:${fg}">${h}</span></div>`).join('');
}

// ── запуск ─────────────────────────────────────────────────────────
const hero = $('#hero');
animLock(hero, MARKS[0], 'h', 'corm', 'var(--n100)', 'width:100%;height:auto;max-height:260px');
rank();
MARKS.forEach(markSection);
wordmark();
chips();
swatches();
$('#files').innerHTML = FILES.map(n => `<a href="svg/${n}" target="_blank" rel="noopener">${n}</a>`).join('');
if (!RM) requestAnimationFrame(tick);
})();
