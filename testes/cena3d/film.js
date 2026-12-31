// 104: Ache o erro — cabo de 8 pinos: EPS (CPU) x PCIe (placa de vídeo). Visual bancada.
import { tri, clamp, lerp, seg, eo, eio, TAU, FONT, haloText, inset, PAL } from './engine.js';
import { C, CASE, drawCase, caseShadow, glow, spark } from './common.js';
import { S, loadShort, frame, baseEvents, pill, bigX, bigOk } from './short.js';
export let DUR = 40;
export async function load() { await loadShort(); DUR = S.DUR; }
export function texts() { return []; }
export function events() { return baseEvents([]); }
const { Y0, ZB } = CASE;
const CPU8 = [0.95, Y0 + .45, ZB + 8.7], GPU8 = [5.95, Y0 + 1.25, ZB + 4.85];
// padrões das cavidades (q = quadrada, c = chanfrada), fileira da frente e de trás
const PAT = { eps: [['c', 'q', 'q', 'c'], ['q', 'c', 'c', 'q']], pcie: [['q', 'c', 'q', 'q'], ['c', 'q', 'c', 'c']] };
const WIRE = { eps: [['#F2C230', '#F2C230', '#F2C230', '#F2C230'], ['#1E1E22', '#1E1E22', '#1E1E22', '#1E1E22']], pcie: [['#1E1E22', '#1E1E22', '#1E1E22', '#1E1E22'], ['#F2C230', '#F2C230', '#F2C230', '#1E1E22']] };
function socket2d(g, p, k, cor) { const w = k * 1.1, h = k * .55; g.save(); g.translate(p[0], p[1]); g.beginPath(); g.roundRect(-w / 2, -h / 2, w, h, k * .08); g.fillStyle = '#15171C'; g.fill(); g.lineWidth = Math.max(3, k * .06); g.strokeStyle = cor; g.stroke(); for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) { g.beginPath(); g.rect(-w / 2 + w * (.12 + i * .21), -h / 2 + h * (.18 + r * .42), w * .14, h * .26); g.fillStyle = '#3A3F4A'; g.fill(); } g.restore(); }
function plug(iso, x, y, z, kind, o = {}) {
  const w = 2.2, d = 1.15, h = 1.3, body = o.bad ? tri('#3A2B2B') : tri('#2A2D34');
  // fios saindo pela esquerda e deitando na mesa
  for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) {
    const yy = y + .3 + r * .55, zz = z + .35 + i * .2, col = WIRE[kind][r][i];
    iso.line3([[x + .1, yy, zz], [x - 1.2, yy, zz - .1], [x - 2.4, yy + i * .05, z + .1], [x - 5, yy + i * .08, z + .08]], tri(col)[1], .13, { world: true });
  }
  iso.box(x, y, z, w, d, h, body);
  iso.box(x + .3, y + d, z + .35, 1.6, .12, .5, body); // trava
  iso.add(x + y + z + h + 2, () => {
    const g = iso.g, top = z + h + .005;
    for (let r = 0; r < 2; r++) for (let i = 0; i < 4; i++) {
      const cx = x + .3 + i * .53, cy = y + .3 + r * .55, s = .19, sh = PAT[kind][r][i];
      const pts = sh === 'q' ? [[-s, -s], [s, -s], [s, s], [-s, s]] : [[-s, -s], [s * .2, -s], [s, -s * .2], [s, s], [-s, s]];
      g.beginPath(); pts.forEach(([a, b], k) => { const p = iso.P(cx + a, cy + b, top); k ? g.lineTo(...p) : g.moveTo(...p); }); g.closePath();
      g.fillStyle = '#0B0C10'; g.fill(); g.lineWidth = Math.max(1, iso.cam.k * .02); g.strokeStyle = o.hl ? o.hl : '#5A606C'; g.stroke();
    }
  });
}
function scene(iso, g, t, cur) {
  const id = cur.id, lt = cur.lt;
  caseShadow(iso, 0);
  drawCase(iso, t, { three: true, topFan: 1, heat: .2 });
  const bz = -.4, flashB = (id === 'l01' || id === 'l04') ? .5 + .5 * Math.sin(t * 10) : 0;
  const okA = id === 'l05' && lt > 5.4, badB = id === 'l05' && lt > 2.8;
  const lift = id === 'l04' ? eio(seg(lt, .3, 1.6)) * .6 : 0;
  plug(iso, 11.0, 2.0, bz + lift, 'eps', { hl: okA ? '#5E9A4A' : null });
  plug(iso, 14.6, 2.0, bz + lift, 'pcie', { bad: badB, hl: badB ? '#D9452F' : null });
}
function over(iso, g, t, cur) {
  const id = cur.id, lt = cur.lt, PA = iso.P(12.1, 2.6, .9), PB = iso.P(15.7, 2.6, .9);
  if (id === 'l01') { { const Q = Math.sin(t * 5) > 0 ? PA : PB; glow(g, ...PA, 200, 'rgba(242,194,48,A)', .3); glow(g, ...PB, 200, 'rgba(242,194,48,A)', .3); spark(g, Q[0] + 40, Q[1] - 80, 90, t, 12); } pill(g, '8 PINOS', PA[0], PA[1] - 190, eo(seg(lt, .4, .8)), '#2E2522'); pill(g, '8 PINOS', PB[0], PB[1] - 190, eo(seg(lt, .6, 1)), '#2E2522'); }
  if (id === 'l02') { const p = iso.P(CPU8[0] + .4, CPU8[1], CPU8[2] - .9); socket2d(g, p, iso.cam.k * 1.8, '#3C7FB1'); glow(g, ...p, 170, 'rgba(60,127,177,A)', .55 + .25 * Math.sin(t * 6)); { const a = eo(seg(lt, .5, .9)); if (a > 0) { g.save(); g.globalAlpha = a; g.strokeStyle = '#3C7FB1'; g.lineWidth = 6; g.beginPath(); g.moveTo(p[0] + 40, p[1] - 130); g.lineTo(p[0], p[1]); g.stroke(); g.beginPath(); g.arc(p[0], p[1], 12, 0, TAU); g.fillStyle = '#3C7FB1'; g.fill(); g.restore(); } } pill(g, 'EPS 4+4', p[0] + 40, p[1] - 160, eo(seg(lt, .5, .9)), '#3C7FB1'); }
  if (id === 'l03') { const p = iso.P(...GPU8); socket2d(g, p, iso.cam.k * 1.8, '#D9452F'); glow(g, ...p, 170, 'rgba(217,69,47,A)', .55 + .25 * Math.sin(t * 6)); { const a = eo(seg(lt, .4, .8)); if (a > 0) { g.save(); g.globalAlpha = a; g.strokeStyle = '#D9452F'; g.lineWidth = 6; g.beginPath(); g.moveTo(p[0] - 40, p[1] - 120); g.lineTo(p[0], p[1]); g.stroke(); g.beginPath(); g.arc(p[0], p[1], 12, 0, TAU); g.fillStyle = '#D9452F'; g.fill(); g.restore(); } } pill(g, 'PCIe 6+2', p[0] - 40, p[1] - 150, eo(seg(lt, .4, .8)));
    inset(iso, p[0], p[1], 790, 1360, 190, seg(lt, 1.6, 2.6), (g2, cx, cy, R) => {
      g2.fillStyle = '#F2E6D0'; g2.fillRect(cx - R, cy - R, 2 * R, 2 * R);
      const row = (y, cols, lab) => { haloText(g2, lab, cx - 150, y + 12, { font: `700 30px ${FONT}`, halo: false }); cols.forEach((c, i) => { g2.beginPath(); g2.roundRect(cx - 30 + i * 46, y - 18, 38, 38, 6); g2.fillStyle = c; g2.fill(); }); };
      haloText(g2, 'EPS', cx, cy - 100, { font: `700 34px ${FONT}`, align: 'center', color: '#3C7FB1', halo: false });
      row(cy - 60, ['#1E1E22', '#1E1E22', '#1E1E22', '#1E1E22'], ''); row(cy - 14, ['#F2C230', '#F2C230', '#F2C230', '#F2C230'], '12V');
      haloText(g2, 'PCIe', cx, cy + 60, { font: `700 34px ${FONT}`, align: 'center', color: '#D9452F', halo: false });
      row(cy + 92, ['#F2C230', '#F2C230', '#F2C230', '#1E1E22'], '12V'); row(cy + 138, ['#1E1E22', '#1E1E22', '#1E1E22', '#1E1E22'], '');
    });
  }
  if (id === 'l05') { bigX(g, PB[0], PB[1] - 230, 130, eo(seg(lt, 2.8, 3.3))); bigOk(g, PA[0], PA[1] - 230, 130, eo(seg(lt, 5.4, 5.9))); pill(g, 'QUADRADO', PA[0] - 20, PA[1] + 250, eo(seg(lt, .8, 1.2)) * (1 - seg(lt, 2.6, 2.9)), '#2E2522', '#FFFFFF', 34); pill(g, 'CHANFRADO', PB[0], PB[1] + 250, eo(seg(lt, 1.4, 1.8)) * (1 - seg(lt, 2.6, 2.9)), '#2E2522', '#FFFFFF', 34); }
  if (id === 'l06') { for (const [P3, c] of [[CPU8, 'rgba(94,154,74,A)'], [GPU8, 'rgba(94,154,74,A)']]) { const p = iso.P(...P3); glow(g, ...p, 150, c, .6); } }
}
export function render(g, t) { frame(g, t, scene, over); }
