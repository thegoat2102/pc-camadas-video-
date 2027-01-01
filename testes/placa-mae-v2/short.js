// Base dos Shorts do YouTube em formato livre (roteiros do Orion), visual bancada, 1080x1920.
// spec.json: { tag, tela: {lid: [linha1, linha2?, cor?]}, ilustrativo: [lid], virada: lid, pergunta: lid, final: [l1, l2], cam: {lid: [x,y,z,k]} }
import { Iso, PAL, haloText, clamp, lerp, seg, ss, eo, eio, back, TAU, FONT } from './engine.js';
import { setCam, panel, check } from './common.js';
import { bancada } from './bancada.js';
export const W = 1080, H = 1920;
export const S = { L: {}, D: {}, spec: {}, DUR: 40, ids: [] };
export async function loadShort() {
  const L = await (await fetch('voices/L.json')).json(); S.DUR = L.DUR; delete L.DUR; S.L = L;
  S.D = await (await fetch('voices/dur.json')).json(); S.spec = await (await fetch('spec.json')).json();
  S.ids = Object.keys(L).sort((a, b) => L[a] - L[b]);
}
export function at(t) {
  let k = 0; while (k < S.ids.length - 1 && t >= S.L[S.ids[k + 1]] - .25) k++;
  const id = S.ids[k], t0 = S.L[id], t1 = k < S.ids.length - 1 ? S.L[S.ids[k + 1]] : S.DUR;
  return { id, k, lt: t - t0, u: clamp((t - t0) / (t1 - t0)), t0, t1 };
}
// câmera: cada fala tem um alvo; transição suave de 0,9 s; a 1ª fala abre colada e recua (pullback)
export function camAt(t) {
  const C = S.spec.cam, ids = S.ids, def = C.def || [4, 6, 5, 40];
  const tg = id => C[id] || def;
  const cur = at(t), a = tg(ids[Math.max(0, cur.k - 1)]), b = tg(cur.id), f = cur.k ? eio(seg(cur.lt, -.25, .9)) : 1;
  let x = lerp(a[0], b[0], f), y = lerp(a[1], b[1], f), z = lerp(a[2], b[2], f), k = Math.exp(lerp(Math.log(a[3]), Math.log(b[3]), f)), tilt = lerp(a[4] ?? 1, b[4] ?? 1, f);
  if (cur.k === 0) { const p = eio(seg(t, 0, 2.0)), o = C.open || b; x = lerp(o[0], b[0], p); y = lerp(o[1], b[1], p); z = lerp(o[2], b[2], p); k = Math.exp(lerp(Math.log(o[3]), Math.log(b[3]), p)); tilt = lerp(o[4] ?? 1, b[4] ?? 1, p); }
  // câmera que se aproxima devagar durante a fala: cam[id][5] = taxa por segundo
  const zb = (b[5] || 0) * Math.max(0, cur.lt), za = cur.k ? (a[5] || 0) * Math.max(0, t - S.L[ids[cur.k - 1]]) : 0;
  k *= cur.k ? Math.exp(Math.log(1 + za) * (1 - f) + Math.log(1 + zb) * f) : 1 + zb;
  return { x, y, z, k: k * (1 + .02 * Math.sin(t * .5)), tilt };
}
function topBar(g, a) {
  if (a <= 0) return; g.save(); g.globalAlpha = a;
  g.beginPath(); g.roundRect(70, 90, 940, 92, 46); g.fillStyle = PAL.ink; g.fill();
  haloText(g, 'PC EM CAMADAS', 120, 150, { font: `700 38px ${FONT}`, color: '#FFD21F', halo: false, track: 3 });
  if (S.spec.tag) haloText(g, S.spec.tag, 960, 150, { font: `700 36px ${FONT}`, color: '#FFFFFF', halo: false, align: 'right', track: 2 });
  g.restore();
}
const COL = { hot: '#D9452F', ok: '#5E9A4A', cool: '#3C7FB1', ink: PAL.ink, y: '#E2A800' };
function head(g, cur, t) {
  const T = S.spec.tela[cur.id]; if (!T) return;
  const a = (cur.k === 0 ? 1 : eo(seg(cur.lt, -.1, .35))) * (1 - seg(t, cur.t1 - .35, cur.t1 - .1));
  if (a <= 0) return; const big = cur.k === 0, col = COL[T[2]] || (big ? COL.hot : COL.ink);
  g.save(); g.globalAlpha = a; const sc = big ? .9 + .1 * back(seg(t, 0, .45), 1.6) : 1; g.translate(W / 2, 320); g.scale(sc, sc); g.translate(-W / 2, -320);
  const virada = S.spec.virada === cur.id;
  if (virada) { const r = eo(seg(cur.lt, .1, .9)); g.beginPath(); g.rect(0, 0, W, 402); g.clip(); g.translate(0, (1 - r) * 170); }
  const s1 = T[0], f1 = Math.min(big ? 118 : 86, Math.floor((big ? 1420 : 1500) / Math.max(4, s1.length)));
  haloText(g, s1, W / 2, 330, { font: `700 ${f1}px ${FONT}`, align: 'center', color: col, hw: 14 });
  if (T[1]) { const f2 = Math.min(big ? 84 : 64, Math.floor(1450 / Math.max(4, T[1].length))); haloText(g, T[1], W / 2, 330 + f1 * .5 + f2 * .9, { font: `700 ${f2}px ${FONT}`, align: 'center', hw: 12 }); }
  g.restore();
  if (virada) { const r = eo(seg(cur.lt, .1, .9)); g.save(); g.globalAlpha = a; g.fillStyle = '#FFD21F'; g.fillRect(W / 2 - 420 * r, 405, 840 * r, 10); g.restore(); }
}
function finalCard(g, t) {
  const id = S.spec.pergunta; if (!id) return; const t0 = S.L[id], a = seg(t, t0 - .2, t0 + .3); if (a <= 0) return;
  g.save(); g.globalAlpha = a * .78; g.fillStyle = '#1E2127'; g.fillRect(0, 200, W, H); g.restore();
  panel(g, 110, 430, 860, 560, a); g.save(); g.globalAlpha = a;
  const [l1, l2] = S.spec.final, pop = back(seg(t, t0, t0 + .5), 1.8);
  g.translate(W / 2, 640); g.scale(pop, pop); g.translate(-W / 2, -640);
  haloText(g, l1, W / 2, 610, { font: `700 ${Math.min(96, Math.floor(1300 / l1.length))}px ${FONT}`, align: 'center', halo: false });
  haloText(g, l2, W / 2, 730, { font: `700 ${Math.min(110, Math.floor(1300 / l2.length))}px ${FONT}`, align: 'center', color: COL.hot, halo: false });
  g.setTransform(1, 0, 0, 1, 0, 0);
  haloText(g, S.spec.comenta || 'COMENTA SÓ O NÚMERO', W / 2, 890, { font: `700 48px ${FONT}`, align: 'center', color: COL.cool, halo: false, track: 2 });
  const AN = 'ULTRA DIFÍCIL: EPISÓDIO DAS 19H', ab = eo(seg(t, t0 + .4, t0 + .9));
  g.globalAlpha = a * ab; g.beginPath(); g.roundRect(110, 1060, 860, 96, 48); g.fillStyle = '#FFD21F'; g.fill(); haloText(g, AN, W / 2, 1123, { font: `700 40px ${FONT}`, align: 'center', color: '#1E2127', halo: false });
  g.restore();
}
export function smallNote(g, s, x, y, a = 1) { if (a <= 0) return; g.save(); g.globalAlpha = a; haloText(g, s, x, y, { font: `500 26px ${FONT}`, align: 'center', color: '#F2E6D0', halo: false }); g.restore(); }
export function pill(g, s, x, y, a = 1, bg = '#D9452F', fg = '#FFFFFF', fs = 40) {
  if (a <= 0) return; g.save(); g.globalAlpha = a; g.font = `700 ${fs}px ${FONT}`; const w = g.measureText(s).width + fs * 1.1;
  g.beginPath(); g.roundRect(x - w / 2 + 5, y - fs * .95 + 7, w, fs * 1.6, fs * .8); g.fillStyle = 'rgba(0,0,0,.25)'; g.fill();
  g.beginPath(); g.roundRect(x - w / 2, y - fs * .95, w, fs * 1.6, fs * .8); g.fillStyle = bg; g.fill();
  haloText(g, s, x, y + fs * .2, { font: `700 ${fs}px ${FONT}`, align: 'center', color: fg, halo: false }); g.restore();
}
export function bigX(g, x, y, s, a = 1) { if (a <= 0) return; g.save(); g.globalAlpha = a; check(g, x - s / 2, y, s, 1, true); g.restore(); }
export function bigOk(g, x, y, s, a = 1) { if (a <= 0) return; g.save(); g.globalAlpha = a; check(g, x - s / 2, y, s, 1, false); g.restore(); }
export function baseEvents(extra = []) {
  const ev = [{ t: .05, type: 'whoosh' }, { t: .4, type: 'thud' }];
  S.ids.forEach((id, k) => { if (k) ev.push({ t: S.L[id] - .1, type: 'whoosh' }); if (S.spec.tela[id]) ev.push({ t: S.L[id] + .1, type: 'pop' }); });
  if (S.spec.pergunta) { ev.push({ t: S.L[S.spec.pergunta], type: 'chime' }); }
  return ev.concat(extra).sort((a, b) => a.t - b.t);
}
// quadro: fundo da bancada → cena 3D do item → camada 2D (barra, título, cartão final)
export function frame(g, t, scene, over) {
  g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#22252C'; g.fillRect(0, 0, W, H);
  const iso = new Iso(g, W, H), cur = at(t), cc = camAt(t); setCam(iso, cc, 880); iso.tilt = cc.tilt;
  bancada(iso, g, S.spec.bancada || {});
  scene(iso, g, t, cur); iso.flush();
  if (over) over(iso, g, t, cur);
  topBar(g, 1); head(g, cur, t);
  const il = (S.spec.ilustrativo || []).includes(cur.id); if (il) smallNote(g, 'exemplo ilustrativo', W / 2, 1590, seg(cur.lt, .2, .6));
  finalCard(g, t);
}
