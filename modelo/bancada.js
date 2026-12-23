// Visual novo (bancada), aprovado pelo Diogo em 23/12. Uso no render(), antes das peças:
//   import { bancada } from './bancada.js';
//   const iso = new Iso(g, W, H); ...câmera...; bancada(iso, g);   // desenha e desfoca o fundo, liga perspectiva e quinas
// Coordenadas: parede no plano y = Y_PAREDE (atrás), mesa em z = Z_MESA. Ajuste com as opções se a cena for maior.
import { tri, TAU, hash } from './engine.js';
export function bancada(iso, g, o = {}) {
  const W = iso.W, H = iso.H, YP = o.yParede ?? -3.4, ZM = o.zMesa ?? -2.6, X0 = o.x0 ?? -12, LX = o.lx ?? 36;
  iso.persp = o.persp ?? 16; iso.round = o.round ?? 10;
  const bg = g.createLinearGradient(0, 0, 0, H); bg.addColorStop(0, '#3A3F4A'); bg.addColorStop(1, '#22252C'); g.fillStyle = bg; g.fillRect(0, 0, W, H);
  iso.box(X0, YP - .4, ZM, LX, .4, 20, tri('#C9A774', .12, .2), { cull: false, bias: -500 });
  iso.add(-480, () => { for (let i = 0; i < LX; i++) for (let j = 0; j < 19; j++) { const p = iso.P(X0 + .5 + i, YP, ZM + 1 + j * .95); g.beginPath(); g.ellipse(p[0], p[1], 5, 4, 0, 0, TAU); g.fillStyle = 'rgba(70,50,30,.55)'; g.fill(); } });
  iso.box(X0 + 10, YP - .05, ZM + 9, .4, .1, 3.4, tri('#D9483B')); iso.box(X0 + 10.8, YP - .05, ZM + 9, .4, .1, 3.4, tri('#D9483B')); iso.box(X0 + 13, YP - .05, ZM + 10.4, .22, .1, 2.8, tri('#9AA0AA')); iso.box(X0 + 12.84, YP - .05, ZM + 12.8, .54, .1, .9, tri('#E2B23C'));
  iso.box(X0, YP, ZM - .6, LX, 32, .6, tri('#B07A4A', .1, .18), { cull: false, bias: -600 });
  iso.add(-590, () => { g.save(); for (let i = 0; i < 120; i++) { const y0 = YP + i * .26 + hash(i) * .1; g.beginPath(); for (let k = 0; k <= 56; k++) { const p = iso.P(X0 + k * .65, y0 + Math.sin(k * .7 + i) * .05, ZM); k ? g.lineTo(...p) : g.moveTo(...p); } g.strokeStyle = `rgba(90,50,25,${.08 + hash(i + 7) * .12})`; g.lineWidth = 1 + hash(i + 3) * 2; g.stroke(); } g.restore(); });
  const MX = o.matX ?? -3, MY = o.matY ?? -2, ML = o.matL ?? 20, MD = o.matD ?? 20;
  iso.box(MX, MY, ZM, ML, MD, .06, tri('#2F6FB3', .1, .15), { cull: false, bias: -300 });
  iso.add(-290, () => { g.save(); g.strokeStyle = 'rgba(200,225,255,.35)'; g.lineWidth = 1.2; for (let i = 0; i <= ML * 2; i++) { const a = iso.P(MX + i * .5, MY, ZM + .07), b = iso.P(MX + i * .5, MY + MD, ZM + .07); g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke(); } for (let j = 0; j <= MD * 2; j++) { const a = iso.P(MX, MY + j * .5, ZM + .07), b = iso.P(MX + ML, MY + j * .5, ZM + .07); g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.stroke(); } g.restore(); });
  iso.flush();
  const c = document.createElement('canvas'); c.width = W; c.height = H; const cg = c.getContext('2d'); cg.filter = `blur(${o.blur ?? 6}px)`; cg.drawImage(g.canvas, 0, 0);
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.drawImage(c, 0, 0); g.restore();
}
