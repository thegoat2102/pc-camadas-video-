// Teste 2: por dentro do PC com a placa-mãe de medidas reais (PLACA-REFERENCIA.md). Bob entra pelo teleporte.
import { tri, clamp, seg, eo, TAU, hash } from './engine.js';
import { C, drawCase, caseShadow, glow } from './common.js';
import { S, loadShort, frame, baseEvents, pill } from './short.js';
export let DUR = 12;
let PLACA = null;
export async function load() { await loadShort(); DUR = S.DUR; PLACA = await (await fetch('placa.json')).json(); }
export function texts() { return []; }
export function events() { return baseEvents([{ t: S.L.l02 - .05, type: 'zap' }, { t: S.L.l04 + .12, type: 'snap' }, { t: S.L.l04 + .24, type: 'zap' }]); }
// placa ATX deitada: x = de cima para baixo da placa (12,2), y = da esquerda para a direita (9,8). 1 unidade = 25 mm.
const BX = 9, BY = 6, BZ = -0.34, TOP = BZ + .12;
let CAIXAS = null; // checagem de sobreposição: só pode encostar
function caixa(iso, nome, x, y, dz, lx, ly, h, cor, z0 = TOP) {
  if (CAIXAS) CAIXAS.push([nome, x, y, z0, x + lx, y + ly, z0 + h]);
  iso.box(BX + x, BY + y, z0, lx, ly, h, cor);
}
function checa() {
  const e = 1e-3, err = [];
  for (let i = 0; i < CAIXAS.length; i++) for (let j = i + 1; j < CAIXAS.length; j++) {
    const a = CAIXAS[i], b = CAIXAS[j];
    if (a[1] < b[4] - e && b[1] < a[4] - e && a[2] < b[5] - e && b[2] < a[5] - e && a[3] < b[6] - e && b[3] < a[6] - e) err.push(a[0] + ' x ' + b[0]);
  }
  if (err.length) throw new Error('PEÇAS SE ATRAVESSANDO: ' + err.join(', '));
  // o pé do Bob precisa de folga de 0,7 de qualquer peça (senão ele fica na quina e a sombra sobe na peça)
  for (const [id, p] of Object.entries(S.spec.pe || {})) for (const a of CAIXAS) {
    const x = p[0] - BX, y = p[1] - BY, dx = Math.max(a[1] - x, 0, x - a[4]), dy = Math.max(a[2] - y, 0, y - a[5]);
    if (Math.hypot(dx, dy) < .7) throw new Error('PÉ DO BOB PERTO DEMAIS: ' + id + ' x ' + a[0]);
  }
}
function board(iso, t, cur) {
  const primeira = CAIXAS === null; if (primeira) CAIXAS = [];
  iso.box(BX, BY, BZ, 12.2, 9.8, .12, tri('#1C1F25', .1, .18), { bias: -200 });
  iso.add(-190, () => { const g = iso.g; g.save(); g.lineWidth = Math.max(.8, iso.cam.k * .014); g.strokeStyle = 'rgba(120,128,140,.35)';
    for (let i = 0; i < 40; i++) { const x0 = .4 + hash(i) * 11.2, y0 = .4 + hash(i + 50) * 9, L = .8 + hash(i + 90) * 2.2; g.beginPath(); g.moveTo(...iso.P(BX + x0, BY + y0, TOP + .002)); g.lineTo(...iso.P(BX + x0 + L * .5, BY + y0, TOP + .002)); g.lineTo(...iso.P(BX + x0 + L * .5 + .3, BY + y0 + .3, TOP + .002)); g.stroke(); }
    for (const [hx, hy] of [[.35, .35], [.35, 9.45], [11.85, .35], [11.85, 9.45], [5.9, .35], [5.9, 9.45], [3.0, 6.0]]) { g.beginPath(); const p = iso.P(BX + hx, BY + hy, TOP + .003); g.arc(p[0], p[1], iso.cam.k * .12, 0, TAU); g.strokeStyle = '#B8BEC8'; g.lineWidth = iso.cam.k * .05; g.stroke(); }
    g.restore(); });
  const HL = { soquete: ['l02', '#8FC3EA'], ram: ['l03', '#E8B83A'], pcie: ['l04', '#E8B83A'] };
  for (const q of PLACA.caixas) { const h = q.hl && HL[q.hl] && cur.id === HL[q.hl][0];
    caixa(iso, q.n, q.x, q.y, 0, q.lx, q.ly, q.h, tri(h ? HL[q.hl][1] : q.cor), TOP + (q.z || 0)); }
  iso.add(BX + 4.4 + BY + 4.3 + 3, () => { const g = iso.g; for (let i = 0; i < 11; i++) for (let j = 0; j < 11; j++) { const p = iso.P(BX + 3.75 + i * .12, BY + 3.65 + j * .12, TOP + .155); g.fillStyle = '#D9B45A'; g.fillRect(p[0] - 1.3, p[1] - 1, 2.8, 2.2); } });
  if (CAIXAS) CAIXAS.push(['bateria', 7.6, 3.1, TOP, 8.2, 3.7, TOP + .08]);
  iso.add(BX + 7.9 + BY + 3.4 + TOP, () => { const g = iso.g, c = iso.P(BX + 7.9, BY + 3.4, TOP + .08); g.save(); g.translate(c[0], c[1]); g.scale(1, .55); g.beginPath(); g.arc(0, 0, iso.cam.k * .3, 0, TAU); g.fillStyle = '#D0D4DA'; g.fill(); g.strokeStyle = '#7A808A'; g.lineWidth = 2; g.stroke(); g.restore(); });
  if (primeira) checa();
}
function scene(iso, g, t, cur) {
  if (cur.id === 'l01') { caseShadow(iso, 0); drawCase(iso, t, { three: true, topFan: 1, heat: .2 }); }
  else board(iso, t, cur);
}
function teleport(g, a, r) { const W = g.canvas.width, H = g.canvas.height; if (a <= 0) return; g.save();
  g.globalAlpha = a * .6; g.fillStyle = '#FFF8E6'; g.fillRect(0, 0, W, H);
  g.globalAlpha = Math.min(1, a * 1.6); g.lineWidth = 28 * (1 - r) + 6; g.strokeStyle = '#F2C230'; g.beginPath(); g.arc(W / 2, H / 2, 60 + r * 900, 0, TAU); g.stroke();
  for (let i = 0; i < 4; i++) { const an = i * TAU / 4 + .6, r0 = 120 + r * 700, r1 = r0 + 160; g.beginPath(); g.moveTo(W / 2 + Math.cos(an) * r0, H / 2 + Math.sin(an) * r0); g.lineTo(W / 2 + Math.cos(an) * r1, H / 2 + Math.sin(an) * r1); g.stroke(); }
  g.restore(); }
function over(iso, g, t, cur) {
  if (cur.id === 'l02' && cur.lt < .35) teleport(g, 1 - eo(seg(cur.lt, .05, .35)), .4 + cur.lt * 1.7);
  if (cur.id === 'l01') { const r = seg(t, S.L.l02 - .25, S.L.l02); if (r > 0) teleport(g, eo(r), r * .3); }
  const et = (id, x, y, z, txt, cor) => { if (cur.id !== id) return; const p = iso.P(x, y, z); glow(g, ...p, 240, cor.replace('#', 'rgba(').length ? 'rgba(242,194,48,A)' : '', .3 + .15 * Math.sin(t * 6)); pill(g, txt, p[0], p[1] - 90, eo(seg(cur.lt, .5, .9)), '#3C7FB1'); };
  et('l02', BX + 4.4, BY + 4.3, TOP + .2, 'SOQUETE', '#3C7FB1');
  et('l03', BX + 3.3, BY + 6.85, TOP + .35, 'RAM', '#F2C230');
  et('l04', BX + 6.97, BY + 2.1, TOP + .35, 'PCIe x16', '#F2C230');
}
export function render(g, t) { frame(g, t, scene, over); }
