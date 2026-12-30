// Quiz de PC para YouTube Shorts (1080x1920): 3 perguntas, 3 opções, contagem, revelação, placar.
import { Iso, PAL, tri, pin, haloText, clamp, lerp, seg, ss, eo, eio, back, TAU, FONT, hash } from './engine.js';
import { C, camK, setCam, CASE, drawCase, caseShadow, along3, dot, glow, panel, check } from './common.js';

const W = 1080, H = 1920;
export let DUR = 70;
let L = {}, D = {}, Q = [], END = 'l08', VB = false, QX = {};
export async function load() {
  L = await (await fetch('voices/L.json')).json(); DUR = L.DUR; delete L.DUR;
  D = await (await fetch('voices/dur.json')).json();
  const QZ = await (await fetch('quiz.json')).json(); VB = QZ.visual === 'bancada'; QX = QZ;
  Q = QZ.perguntas.map((p, k) => ({ ask: 'l' + String(2 + 2 * k).padStart(2, '0'), ans: 'l' + String(3 + 2 * k).padStart(2, '0'), q: p.tela, op: p.opcoes, ok: p.certa, vis: p.visual || { tipo: 'peca', peca: 'gpu' } }));
  END = 'l' + String(2 + 2 * Q.length).padStart(2, '0');
}
const { Y0, WC, LC, HC, ZB } = CASE, X1 = LC, Z1 = ZB + HC;
// pontos das peças no gabinete (para pino e brilho)
const PART = { ram: [4.3, Y0 + .6, ZB + 7.7], cpu: [3.55, Y0 + 1.7, ZB + 6.7], gpu: [3.6, Y0 + 2.3, ZB + 4.3], ssd: [6.3, Y0 + 2.1, ZB + 2.1], fonte: [2.0, Y0 + WC, ZB + 1.0], fanTopo: [2.6, Y0 + WC / 2, Z1], fanFrente: [LC, Y0 + WC / 2, ZB + 5.5], placa: [5.2, Y0 + .3, ZB + 7.2] };
const qi = t => { for (let k = Q.length - 1; k >= 0; k--) if (t >= L[Q[k].ask] - .3) return k; return -1; };
const inEnd = t => t >= L[END] - .3;
const reveal = (q, t) => seg(t, L[q.ans], L[q.ans] + .35);
const cdStart = q => L[q.ask] + D[q.ask] + .1;

// ---------- camera ----------
function cam(t) {
  const WIDE = [4.4, Y0 + 2.2, 5.4, 44], HOT = [4.0, Y0 + 2.2, 6.0, 46], BOARD = [6.0, 5.6, .4, 50];
  const view = q => q.vis.tipo === 'slots' ? BOARD : q.vis.tipo === 'ar' ? HOT : WIDE;
  const K = [[0, ...WIDE]];
  Q.forEach((q, k) => { const t0 = L[q.ask] - .4, v = view(q), prev = K[K.length - 1].slice(1);
    const cut = q.vis.tipo === 'slots' || (k > 0 && Q[k - 1].vis.tipo === 'slots');
    K.push([t0, ...prev]); K.push([t0 + (cut ? .01 : 1), ...v]); });
  K.push([L[END] - .4, ...K[K.length - 1].slice(1)]); K.push([L[END] - .39, ...WIDE]); K.push([DUR + 1, ...WIDE]);
  return camK(K, t);
}
// ---------- pieces ----------
function stream(iso, t, n, paths, sp, col, size, a, seed) {
  if (a <= 0) return; const g = iso.g, k = iso.cam.k; g.save();
  for (let i = 0; i < n; i++) { const u = (t * sp + hash(i + seed)) % 1, path = paths(i);
    for (let s = 3; s >= 0; s--) { const uu = u - s * .02, p = iso.P(...along3(path, uu)); dot(g, p, k * (size - s * size * .17), col, a * (.85 - s * .18) * ss(seg(u, 0, .08)) * (1 - seg(u, .88, 1))); } }
  g.restore();
}
function board(iso, t, r) { // motherboard with 4 DIMM slots; sticks drop into 2 and 4 on reveal
  iso.box(0, 0, 0, 11, 11, .25, C.pcb, { cull: false });
  iso.box(1.2, 3.6, .25, 3.4, 3.4, .35, tri('#B8B2A6')); iso.box(1.7, 4.1, .6, 2.4, 2.4, .12, tri('#5A5F6E'));
  const SX = [5.4, 6.8, 8.2, 9.6];
  SX.forEach((x, i) => {
    iso.box(x, 1.2, .25, .42, 8.6, .32, tri(i % 2 ? '#2E3340' : '#4A505E'));
  });
  const drop = eio(r);
  for (const [k, from, to] of [[0, 5.4, 6.8], [1, 8.2, 9.6]]) {
    const x = lerp(from, to, drop), z = lerp(2.4, .5, drop) + Math.sin(t * 2 + k) * .12 * (1 - drop);
    iso.box(x + .03, 1.6, z, .36, 7.8, 1.9, C.ram); iso.box(x + .03, 1.6, z + 1.9, .36, 7.8, .12, C.gold);
    iso.led([[x + .21, 1.7, z + 2.1], [x + .21, 9.3, z + 2.1]], '#B46BFF', .12);
  }
  if (r > .5) { const p = iso.P(7.5, 1.0, 3.2); haloText(iso.g, 'DUAL CHANNEL', p[0], p[1] - 30, { font: `700 52px ${FONT}`, align: 'center', color: C.ok }); }
}

// ---------- 2D furniture ----------
function topBar(g, i, a) {
  if (a <= 0) return; g.save(); g.globalAlpha = a;
  g.beginPath(); g.roundRect(70, 90, 940, 92, 46); g.fillStyle = PAL.ink; g.fill();
  haloText(g, QX.selo || 'QUIZ PC EM CAMADAS', 120, 150, { font: `700 38px ${FONT}`, color: '#FFD21F', halo: false, track: 3 });
  if (i >= 0 && Q.length > 1) haloText(g, `${i + 1}/${Q.length}`, 960, 150, { font: `700 42px ${FONT}`, color: '#FFFFFF', halo: false, align: 'right' });
  g.restore();
}
function question(g, q, a) {
  if (a <= 0) return; g.save(); g.globalAlpha = a;
  q.q.forEach((s, k) => haloText(g, s, W / 2, 290 + k * 86, { font: `700 ${Math.min(76, Math.floor(1500 / s.length))}px ${FONT}`, align: 'center', hw: 12 }));
  g.restore();
}
function options(g, q, t, a) {
  if (a <= 0) return; const r = reveal(q, t);
  q.op.forEach((s, k) => {
    const ap = a * eo(seg(t, L[q.ask] + .4 + k * .25, L[q.ask] + .8 + k * .25)); if (ap <= 0) return;
    const y = 1190 + k * 140, good = k === q.ok, bg = r > 0 ? (good ? C.ok : '#E9DFCB') : '#FFFDF7';
    g.save(); g.globalAlpha = ap;
    const sc = good ? 1 + .06 * Math.sin(Math.PI * clamp(r * 1.4)) : 1; g.translate(W / 2, y + 55); g.scale(sc, sc); g.translate(-W / 2, -(y + 55));
    g.beginPath(); g.roundRect(118, y + 8, 844, 110, 26); g.fillStyle = 'rgba(46,37,34,.16)'; g.fill();
    g.beginPath(); g.roundRect(110, y, 844, 110, 26); g.fillStyle = bg; g.fill(); g.lineWidth = 5; g.strokeStyle = PAL.ink; g.stroke();
    g.beginPath(); g.arc(178, y + 55, 38, 0, TAU); g.fillStyle = r > 0 && good ? '#FFFDF7' : PAL.ink; g.fill();
    haloText(g, 'ABC'[k], 178, y + 70, { font: `700 44px ${FONT}`, align: 'center', color: r > 0 && good ? C.ok : '#FFD21F', halo: false });
    haloText(g, s, 250, y + 72, { font: `700 50px ${FONT}`, color: r > 0 && good ? '#FFFFFF' : (r > .5 ? '#9A8F82' : PAL.ink), halo: false });
    if (r > .5) { if (good) check(g, 870, y + 55, 64, 1); else check(g, 870, y + 55, 56, (r - .5) * 2, true); }
    g.restore();
  });
}
function countdown(g, q, t) {
  const t0 = cdStart(q), t1 = L[q.ans], a = seg(t, t0 - .2, t0) * (1 - seg(t, t1, t1 + .3)); if (a <= 0) return;
  const left = Math.max(0, t1 - t), n = Math.ceil(left * 4 / (t1 - t0)), f = left / (t1 - t0), x = W / 2, y = 1085;
  g.save(); g.globalAlpha = a;
  g.beginPath(); g.arc(x, y, 70, 0, TAU); g.fillStyle = PAL.ink; g.fill();
  g.beginPath(); g.arc(x, y, 60, -Math.PI / 2, -Math.PI / 2 + TAU * f); g.lineWidth = 14; g.strokeStyle = '#FFD21F'; g.lineCap = 'round'; g.stroke();
  haloText(g, String(Math.max(1, n)), x, y + 24, { font: `700 68px ${FONT}`, align: 'center', color: '#FFFFFF', halo: false });
  g.restore();
}
function scoreCard(g, t, a) {
  if (a <= 0) return; g.save(); g.globalAlpha = a * (VB ? .75 : 1); g.fillStyle = VB ? '#1E2127' : PAL.bg; g.fillRect(0, 200, W, H); g.restore();
  panel(g, 110, 420, 860, 640, a); g.save(); g.globalAlpha = a;
  if (QX.fim_tela) { const [l1, l2, l3] = QX.fim_tela;
    haloText(g, l1, W / 2, 580, { font: `700 ${Math.min(76, Math.floor(1250 / l1.length))}px ${FONT}`, align: 'center', halo: false });
    haloText(g, l2, W / 2, 690, { font: `700 ${Math.min(90, Math.floor(1250 / l2.length))}px ${FONT}`, align: 'center', color: C.hot, halo: false });
    if (l3) haloText(g, l3, W / 2, 830, { font: `700 ${Math.min(100, Math.floor(1150 / l3.length))}px ${FONT}`, align: 'center', color: C.cool, halo: false });
    haloText(g, 'COMENTA O NÚMERO', W / 2, 990, { font: `700 48px ${FONT}`, align: 'center', color: C.cool, halo: false, track: 2 }); g.restore(); return; }
  haloText(g, 'QUANTAS VOCÊ', W / 2, 560, { font: `700 72px ${FONT}`, align: 'center', halo: false });
  haloText(g, 'ACERTOU?', W / 2, 650, { font: `700 84px ${FONT}`, align: 'center', color: C.hot, halo: false });
  Array.from({ length: Q.length + 1 }, (_, k) => String(k)).forEach((s, k) => { const r = eo(seg(t, L[END] + .4 + k * .18, L[END] + .75 + k * .18)), x = W / 2 + (k - Q.length / 2) * 197; if (r <= 0) return;
    g.save(); g.translate(x, 820); g.scale(r, r); g.beginPath(); g.roundRect(-70, -70, 140, 140, 30); g.fillStyle = k === Q.length ? '#FFD21F' : '#FFFDF7'; g.fill(); g.lineWidth = 5; g.strokeStyle = PAL.ink; g.stroke();
    haloText(g, s, 0, 32, { font: `700 90px ${FONT}`, align: 'center', halo: false }); g.restore(); });
  haloText(g, 'COMENTA O NÚMERO', W / 2, 990, { font: `700 48px ${FONT}`, align: 'center', color: C.cool, halo: false, track: 2 });
  const AN = QX.anuncio === undefined ? 'ULTRA DIFÍCIL: EPISÓDIO DAS 19H' : QX.anuncio;
  if (AN) { g.beginPath(); g.roundRect(110, 1100, 860, 96, 48); g.fillStyle = '#FFD21F'; g.fill(); haloText(g, AN, W / 2, 1163, { font: `700 ${Math.min(42, Math.floor(1200 / AN.length))}px ${FONT}`, align: 'center', color: '#1E2127', halo: false }); }
  g.restore();
}

// ---------- frame ----------
let _texts = []; export function texts() { return _texts; }
export function events() {
  const ev = [{ t: .05, type: 'whoosh' }, { t: .9, type: 'lift' }];
  for (const q of Q) {
    ev.push({ t: L[q.ask] + .1, type: 'whoosh' });
    for (let k = 0; k < 3; k++) ev.push({ t: L[q.ask] + .45 + k * .25, type: 'pop' });
    const t0 = cdStart(q), t1 = L[q.ans]; for (let s = 0; s < 4; s++) ev.push({ t: t0 + s * (t1 - t0) / 4, type: 'tick' });
    ev.push({ t: L[q.ans] + .02, type: 'chime' });
  }
  ev.push({ t: L[END] + .1, type: 'whoosh' }); for (let k = 0; k < 4; k++) ev.push({ t: L[END] + .45 + k * .18, type: 'tick' });
  return ev.sort((a, b) => a.t - b.t);
}
// visual novo (bancada): parede de painel perfurado, mesa de madeira, tapete de corte; desenhado e desfocado antes das peças
function bench(iso, g) {
  const bg = g.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#3A3F4A'); bg.addColorStop(1, '#22252C'); g.fillStyle = bg; g.fillRect(0, 0, W, H);
  iso.box(-10, -1.4, -.4, 30, .4, 18, tri('#C9A774', .12, .2), { cull: false, bias: -500 });
  iso.add(-480, () => { for (let i = 0; i < 30; i++) for (let j = 0; j < 17; j++) { const p = iso.P(-9.5 + i, -1.0, .6 + j * .95); g.beginPath(); g.ellipse(p[0], p[1], 5, 4, 0, 0, TAU); g.fillStyle = 'rgba(70,50,30,.55)'; g.fill(); } });
  iso.box(-1.6, -1.05, 9.0, .4, .1, 3.4, tri('#D9483B')); iso.box(-.8, -1.05, 9.0, .4, .1, 3.4, tri('#D9483B')); iso.box(1.4, -1.05, 10.4, .22, .1, 2.8, tri('#9AA0AA')); iso.box(1.24, -1.05, 12.8, .54, .1, .9, tri('#E2B23C'));
  iso.box(-10, -1, -1.0, 30, 26, .6, tri('#B07A4A', .1, .18), { cull: false, bias: -600 });
  iso.add(-590, () => { g.save(); for (let i = 0; i < 100; i++) { const y0 = -1 + i * .26 + hash(i) * .1; g.beginPath(); for (let k = 0; k <= 46; k++) { const p = iso.P(-10 + k * .65, y0 + Math.sin(k * .7 + i) * .05, -.4); k ? g.lineTo(...p) : g.moveTo(...p); } g.strokeStyle = `rgba(90,50,25,${.08 + hash(i + 7) * .12})`; g.lineWidth = 1 + hash(i + 3) * 2; g.stroke(); } g.restore(); });
  iso.box(-2.5, .5, -.4, 15, 14, .06, tri('#2F6FB3', .1, .15), { cull: false, bias: -300 });
  iso.add(-290, () => { g.save(); g.strokeStyle = 'rgba(200,225,255,.35)'; g.lineWidth = 1.2; for (let i = 0; i <= 30; i++) { const a = iso.P(-2.5 + i * .5, .5, -.33), b = iso.P(-2.5 + i * .5, 14.5, -.33); g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke(); } for (let j = 0; j <= 28; j++) { const a = iso.P(-2.5, .5 + j * .5, -.33), b = iso.P(12.5, .5 + j * .5, -.33); g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke(); } g.restore(); });
  iso.flush();
  const c = document.createElement('canvas'); c.width = W; c.height = H; const cg = c.getContext('2d'); cg.filter = 'blur(6px)'; cg.drawImage(g.canvas, 0, 0); g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(c, 0, 0); g.restore();
}
export function render(g, t) {
  _texts = [];
  g.fillStyle = PAL.bg; g.fillRect(0, 0, W, H);
  const iso = new Iso(g, W, H); const cc = cam(t); if (VB) cc.k *= .85; setCam(iso, cc, 1180); if (VB) { iso.persp = 16; iso.round = 10; bench(iso, g); }
  const end = inEnd(t), i = end ? Q.length : qi(t), q = Q[Math.max(0, Math.min(Q.length - 1, i))], vis = q.vis, r = reveal(q, t);
  const lit = seg(t, .5, 1.3); // PC começa apagado e acende (gancho)
  if (!end && i >= 0 && vis.tipo === 'slots') { board(iso, t, r); iso.flush(); [5.4, 6.8, 8.2, 9.6].forEach((x, k) => { const p = iso.P(x + .2, 10.6, .3); haloText(g, String(k + 1), p[0], p[1] + 44, { font: `700 44px ${FONT}`, align: 'center' }); }); }
  else {
    if (!VB) { iso.box(-4, -4, -.5, 22, 22, .5, C.floor, { bias: -900, cull: false });
    for (let j = 1; j < 12; j++) { const xx = -4 + j * 1.75; iso.flat([[xx, -4], [xx + .04, -4], [xx + .04, 18], [xx, 18]], 0, '#D6C5A6', { depth: -880, layer: 1 }); } }
    iso.flush(); caseShadow(iso, 0);
    const sagQ = i >= 0 && !end && vis.tipo === 'sag';
    iso.desat = 1 - lit; drawCase(iso, t * lit, { three: true, topFan: 1, heat: vis.tipo === 'ar' && i >= 0 ? .6 : .2, ...(sagQ ? { sag: lerp(.7, 0, r), support: r } : {}) }); iso.flush(); iso.desat = 0;
    if (lit < 1) { g.save(); g.fillStyle = `rgba(20,16,24,${.5 * (1 - lit)})`; g.fillRect(0, 0, W, H); g.restore(); }
    if (i >= 0 && !end && vis.tipo === 'ar') {
      stream(iso, t, 22, k => [[1 + hash(k) * 6, Y0 + .8 + hash(k + 1) * 2.4, ZB + 2.6], [1.5 + hash(k) * 5, Y0 + 1.5, ZB + 6.5], [2.6 + (hash(k + 2) - .5) * 2, Y0 + WC / 2, Z1 + 2.4]], .3, C.hot, .12, r, 11);
      stream(iso, t, 14, k => [[3 + hash(k) * 3, Y0 + 1 + hash(k + 4) * 2, ZB + 3 + hash(k + 5) * 4], [3.2 + hash(k + 6) * 3, Y0 + 1.4, ZB + 3.2 + hash(k + 7) * 4]], .25, '#B8AE9E', .1, (1 - r) * seg(t, L[q.ask], L[q.ask] + .6), 33);
      if (r > 0) { const p = iso.P(4.2, Y0 + WC / 2, Z1 + 2.2); g.save(); g.globalAlpha = r; g.fillStyle = C.hot; g.beginPath(); g.moveTo(p[0], p[1] - 60); g.lineTo(p[0] - 46, p[1]); g.lineTo(p[0] + 46, p[1]); g.closePath(); g.fill(); g.fillRect(p[0] - 16, p[1], 32, 70); g.restore(); }
    }
    if (i >= 0 && !end && (vis.tipo === 'peca' || vis.tipo === 'sag')) { const P3 = PART[vis.peca] || PART.gpu, pulse = .5 + .5 * Math.sin(t * 6);
      const a0 = seg(t, L[q.ask] + .6, L[q.ask] + 1.2); glow(g, ...iso.P(...P3), iso.cam.k * 1.4, r > 0 ? 'rgba(94,154,74,A)' : 'rgba(255,210,31,A)', a0 * (r > 0 ? .75 : .35 + .25 * pulse));
      if (r > 0 && vis.rotulo) pin(iso, ...P3, { title: vis.rotulo, ts: 46, dir: P3[0] > 3.5 ? 1 : -1, up: P3[2] > ZB + 5 ? 10 : 60, len: 90, dot: C.ok, a: 1, fade: r });
    }
  }
  const ia = seg(t, .2, .6) * (1 - seg(t, L[Q[0].ask] - .4, L[Q[0].ask] - .1));
  if (ia > 0) { g.save(); g.globalAlpha = ia; const T1 = QX.titulo || 'QUIZ DE PC'; haloText(g, T1, W / 2, 300, { font: `700 ${Math.min(120, Math.floor(1450 / T1.length))}px ${FONT}`, align: 'center', color: C.hot, hw: 14 });
    const T2 = QX.subtitulo || `${Q.length} PERGUNTAS. ACERTA TODAS?`; haloText(g, T2, W / 2, 375, { font: `700 ${Math.min(54, Math.floor(1300 / T2.length))}px ${FONT}`, align: 'center', hw: 10 }); g.restore(); }
  topBar(g, end ? -1 : i, seg(t, .1, .5));
  if (i >= 0 && !end) {
    const nxt = Q[i + 1] ? L[Q[i + 1].ask] : L[END], qa = seg(t, L[q.ask] - .1, L[q.ask] + .3) * (1 - seg(t, nxt - .4, nxt - .1));
    question(g, q, qa); options(g, q, t, qa); countdown(g, q, t);
  }
  scoreCard(g, t, seg(t, L[END] - .2, L[END] + .3));
}
