// Teste: por dentro do PC. Câmera "entra" no gabinete (teleporte) e a placa-mãe deitada enche a tela.
import { tri, clamp, seg, eo, TAU, hash } from './engine.js';
import { C, drawCase, caseShadow, glow } from './common.js';
import { S, loadShort, frame, baseEvents, pill } from './short.js';
export let DUR = 12;
export async function load() { await loadShort(); DUR = S.DUR; }
export function texts() { return []; }
export function events() { return baseEvents([]); }
// placa ATX deitada na manta: x 9..21.2 (topo da placa = x menor), y 6..15.8
const BX = 9, BY = 6, BL = 12.2, BW = 9.8, BZ = -0.34, TOP = BZ + .12;
function board(iso, t, cur) {
  iso.box(BX, BY, BZ, BL, BW, .12, tri('#1F5A3E', .12, .2), { bias: -200 });
  iso.add(-190, () => { const g = iso.g; g.save(); g.lineWidth = Math.max(.8, iso.cam.k * .018); g.strokeStyle = 'rgba(150,215,170,.45)';
    for (let i = 0; i < 46; i++) { const x0 = BX + .4 + hash(i) * 11.2, y0 = BY + .4 + hash(i + 50) * 9, L = .8 + hash(i + 90) * 2.2; g.beginPath(); g.moveTo(...iso.P(x0, y0, TOP + .002)); g.lineTo(...iso.P(x0 + L * .5, y0, TOP + .002)); g.lineTo(...iso.P(x0 + L * .5 + .3, y0 + .3, TOP + .002)); g.lineTo(...iso.P(x0 + L, y0 + .3, TOP + .002)); g.stroke(); }
    for (let i = 0; i < 70; i++) { const p = iso.P(BX + .3 + hash(i * 7) * 11.6, BY + .3 + hash(i * 11) * 9.2, TOP + .002); g.fillStyle = i % 3 ? '#14171C' : '#C8B27A'; g.fillRect(p[0] - 2, p[1] - 1.2, 4.5, 2.6); }
    g.restore(); });
  const dark = tri('#23262D'), grey = tri('#8E97A6'), steel = tri('#C3C9D3');
  iso.box(BX + .1, BY + .1, TOP, 3.6, .9, 1.1, tri('#3A3F4A'));                    // tampa do I/O
  iso.box(BX + .3, BY + 1.6, TOP, .8, 1.0, .45, tri('#2A2D34'));                   // EPS 8 pinos
  iso.box(BX + .6, BY + 2.0, TOP, .8, 4.2, .6, grey); for (let f = 0; f < 10; f++) iso.box(BX + .62, BY + 2.1 + f * .4, TOP + .6, .76, .12, .14, steel); // VRM esquerda
  iso.box(BX + 1.4, BY + 1.2, TOP, 3.0, .8, .6, grey); for (let f = 0; f < 8; f++) iso.box(BX + 1.5 + f * .36, BY + 1.22, TOP + .6, .12, .76, .14, steel); // VRM de cima
  // soquete (moldura prateada, área de pinos, alavanca)
  const sx = BX + 2.0, sy = BY + 3.0, hl = cur.id === 'l02' ? .5 + .5 * Math.sin(t * 6) : 0;
  iso.box(sx, sy, TOP, 3.2, 3.2, .14, tri('#B9BEC8'));
  iso.box(sx + .35, sy + .35, TOP + .14, 2.5, 2.5, .02, tri('#2A2420'));
  iso.add(sx + sy + TOP + 3, () => { const g = iso.g; for (let i = 0; i < 14; i++) for (let j = 0; j < 14; j++) { const p = iso.P(sx + .5 + i * .16, sy + .5 + j * .16, TOP + .17); g.fillStyle = '#D9B45A'; g.fillRect(p[0] - 1.2, p[1] - 1, 2.6, 2.2); } });
  iso.box(sx + 3.25, sy + .2, TOP, .12, 2.8, .2, steel);
  // 4 slots de RAM ao lado
  for (let k = 0; k < 4; k++) { const yy = BY + 6.9 + k * .55, on = cur.id === 'l03';
    iso.box(BX + 1.2, yy, TOP, 7.6, .28, .3, tri(on ? (k % 2 ? '#B8902A' : '#D9AE3A') : (k % 2 ? '#2E3340' : '#4A5060')));
    iso.box(BX + 1.0, yy - .02, TOP, .22, .32, .42, tri(on ? '#5E9A4A' : '#9AA3B2')); iso.box(BX + 8.8, yy - .02, TOP, .22, .32, .42, tri(on ? '#5E9A4A' : '#9AA3B2')); }
  iso.box(BX + 6.0, BY + 9.2, TOP, 2.4, .5, .6, tri('#EDE6D6'));                  // 24 pinos
  iso.box(BX + 6.1, BY + 1.0, TOP, .3, 6.2, .3, steel); iso.box(BX + 6.12, BY + 1.0, TOP + .3, .26, 6.2, .02, dark); // PCIe x16
  iso.box(BX + 7.4, BY + 1.0, TOP, .22, 1.6, .25, dark);                            // PCIe x1
  iso.box(BX + 9.4, BY + 1.0, TOP, .3, 6.2, .3, dark);                              // PCIe x16 (2º)
  iso.box(BX + 5.2, BY + 1.4, TOP, .6, 4.6, .12, tri('#5A6070'));                   // M.2 dissipador
  iso.box(BX + 8.0, BY + 6.0, TOP, 2.0, 2.0, .35, tri('#5A6070'));                  // chipset
  for (let k = 0; k < 4; k++) iso.box(BX + 10.4, BY + 7.2 + k * .6, TOP, .6, .4, .4, dark); // SATA
  for (let k = 0; k < 6; k++) iso.box(BX + 1.6 + k * .4, BY + 6.3, TOP, .22, .22, .32, tri(k % 2 ? '#2E3340' : '#B8B2A6')); // capacitores
}
function scene(iso, g, t, cur) {
  if (cur.id === 'l01') { caseShadow(iso, 0); drawCase(iso, t, { three: true, topFan: 1, heat: .2 }); }
  else board(iso, t, cur);
}
function teleport(g, a, r) { const W = g.canvas.width, H = g.canvas.height; if (a <= 0) return; g.save();
  g.globalAlpha = a * .85; g.fillStyle = '#FFF8E6'; g.fillRect(0, 0, W, H);
  g.globalAlpha = Math.min(1, a * 1.6); g.lineWidth = 28 * (1 - r) + 6; g.strokeStyle = '#F2C230'; g.beginPath(); g.arc(W / 2, H / 2, 60 + r * 900, 0, TAU); g.stroke();
  for (let i = 0; i < 4; i++) { const an = i * TAU / 4 + .6, r0 = 120 + r * 700, r1 = r0 + 160; g.beginPath(); g.moveTo(W / 2 + Math.cos(an) * r0, H / 2 + Math.sin(an) * r0); g.lineTo(W / 2 + Math.cos(an) * r1, H / 2 + Math.sin(an) * r1); g.stroke(); }
  g.restore(); }
function over(iso, g, t, cur) {
  if (cur.id === 'l02' && cur.lt < .9) { const r = seg(cur.lt, 0, .9); teleport(g, 1 - eo(seg(cur.lt, .35, .9)), .3 + r * .7); }
  if (cur.id === 'l01') { const t1 = S.L.l02; const r = seg(t, t1 - .3, t1); if (r > 0) teleport(g, eo(r), r * .3); }
  if (cur.id === 'l02') { const p = iso.P(BX + 3.6, BY + 4.6, TOP + .2); glow(g, ...p, 260, 'rgba(60,127,177,A)', .35 + .2 * Math.sin(t * 6)); pill(g, 'SOQUETE', p[0], p[1] - 110, eo(seg(cur.lt, .7, 1.1)), '#3C7FB1'); }
  if (cur.id === 'l03') { const p = iso.P(BX + 5.8, BY + 7.7, TOP + .3); glow(g, ...p, 300, 'rgba(242,194,48,A)', .35 + .2 * Math.sin(t * 6)); pill(g, 'RAM', p[0] + 130, p[1] - 100, eo(seg(cur.lt, .5, .9)), '#3C7FB1'); }
}
export function render(g, t) { frame(g, t, scene, over); }
