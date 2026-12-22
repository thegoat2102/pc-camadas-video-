// RAM no slot certo — Isometric Infographic, vertical 1080x1920.
import { Iso, PAL, tri, pin, inset, ring, haloText, iconGrid, ICON, clamp, lerp, seg, ss, eo, eio, back, TAU, FONT, hash } from './engine.js';

const W = 1080, H = 1920;
// voice line starts (s) and durations come from voices/dur.json
export const L = { l01: .3, l02: 6.6, l03: 13.4, l04: 19.9, l05: 28.2, l06: 37.2, l07: 45.4, l08: 49.5, l09: 56.8 };
export const DUR = 63.6;
let DURS = {}, LEG = {}, LOGO = null, NOSUB = false;

export async function load() {
  DURS = await (await fetch('voices/dur.json')).json();
  LEG = await (await fetch('voices/legenda.json')).json();
  try { NOSUB = (await fetch('nosub.txt')).ok; } catch (e) { NOSUB = false; } // legenda feita no Remotion

  LOGO = new Image(); LOGO.src = 'logo.png'; await LOGO.decode();
}

// ---------- palette (colour = meaning) ----------
const C = {
  pcb: tri('#3E7A5C'), pcbEdge: tri('#C9A36A'), copper: '#C98A4B',
  slot: tri('#3B404C'), stick: tri('#E0715A'), stickTop: tri('#2E3340'),
  cpu: tri('#5A5F6E'), sock: tri('#B8B2A6'), core: tri('#E9BE5C'),
  A: '#3C7FB1', B: '#D9609A', book: tri('#E9BE5C'), ink: PAL.ink,
};
const SX = [8.0, 9.2, 10.4, 11.6];                  // slot x (slot 1 nearest the CPU)
const SY0 = 1.0, SLEN = 10.5;
const CPU = { x: 1.6, y: 2.2, w: 4.4, d: 4.4 };

// routes (board plane): channel A feeds slots 1+2, channel B feeds slots 3+4
const routeA = [[3.2, 6.6], [3.2, 12.6], [SX[1] + .2, 12.6]];
const routeB = [[4.6, 6.6], [4.6, 13.5], [SX[3] + .2, 13.5]];
const dropsA = [SX[0] + .2, SX[1] + .2], dropsB = [SX[2] + .2, SX[3] + .2];

function polyLen(p) { let s = 0; for (let i = 1; i < p.length; i++) s += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); return s; }
function along(p, u) { // point at fraction u of polyline
  const tot = polyLen(p); let d = u * tot;
  for (let i = 1; i < p.length; i++) { const l = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); if (d <= l) { const f = l ? d / l : 0; return [lerp(p[i - 1][0], p[i][0], f), lerp(p[i - 1][1], p[i][1], f)]; } d -= l; }
  return p[p.length - 1];
}
function partial(p, u) { // polyline cut at fraction u
  if (u <= 0) return []; const tot = polyLen(p); let d = u * tot; const out = [p[0]];
  for (let i = 1; i < p.length; i++) { const l = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); if (d >= l) { out.push(p[i]); d -= l; } else { const f = d / l; out.push([lerp(p[i - 1][0], p[i][0], f), lerp(p[i - 1][1], p[i][1], f)]); break; } }
  return out;
}

// ---------- camera: world point at screen centre + log zoom ----------
const KEYS = [ // t, x, y, z, k
  [0, 9.0, 7.0, 0, 52], [5.6, 7.6, 6.2, 0, 37], [6.6, 7.6, 6.2, 0, 37], [8.6, 7.0, 6.0, 0, 31.5], [13.2, 7.0, 6.0, 0, 31.5],
  [14.4, 4.4, 4.8, 0, 46], [16.2, 4.4, 4.8, 0, 46], [17.4, 7.0, 6.0, 0, 31.5], [19.9, 7.0, 6.0, 0, 31.5],
  [21.0, 7.6, 4.6, 0, 35], [27.8, 7.6, 4.6, 0, 35], [28.6, 9.4, 6.6, 0, 44], [33.0, 9.4, 6.6, 0, 44], [34.4, 8.0, 5.0, 0, 34], [36.8, 8.0, 5.0, 0, 34],
  [38.0, 7.0, 6.0, 0, 31.5], [56.6, 7.0, 6.0, 0, 31.5], [57.6, 7.0, 6.0, 0, 29], [DUR, 7.0, 6.0, 0, 29],
];
function cam(t) {
  let i = 0; while (i < KEYS.length - 2 && t > KEYS[i + 1][0]) i++;
  const a = KEYS[i], b = KEYS[i + 1], f = eio(seg(t, a[0], b[0]));
  return { x: lerp(a[1], b[1], f), y: lerp(a[2], b[2], f), z: lerp(a[3], b[3], f), k: Math.exp(lerp(Math.log(a[4]), Math.log(b[4]), f)) * (1 + .025 * Math.sin(t * .45)) };
}

// ---------- state over time ----------
const T1 = L.l05 + .4, T2 = T1 + .8, T3 = T2 + 1.6, T4 = T3 + .3; // lift, slide, drop, settle
function stickPos(i, t) { // stick 0 starts in slot 1, stick 1 in slot 2
  const drop0 = [.5, .85][i], fall = eo(seg(t, drop0, drop0 + .45)), land = seg(t, drop0 + .45, drop0 + .7);
  let x = SX[i], z = .55 + 6 * (1 - fall), sq = 1 - .18 * Math.sin(Math.PI * land) * (land > 0 && land < 1);
  if (i === 0) {
    const up = eo(seg(t, T1, T2)), sl = eio(seg(t, T2, T3)), dn = seg(t, T3, T4), land2 = seg(t, T4, T4 + .25);
    x = lerp(SX[0], SX[3], sl); z += 2.4 * up - 2.4 * eo(dn);
    if (land2 > 0 && land2 < 1) sq = 1 - .18 * Math.sin(Math.PI * land2);
  }
  return { x, z, sq };
}

// ---------- the board ----------
function drawBoard(iso, t) {
  // strata: fibreglass under the green solder mask
  iso.box(-.6, -2.2, -2.0, 15.2, 16.4, .9, C.pcbEdge, { bias: -101 });
  iso.box(-.6, -2.2, -1.1, 15.2, 16.4, 1.1, C.pcb, { bias: -100 });
  // copper traces on the board (flat decals)
  for (let j = 0; j < 9; j++) { const yy = 7.5 + j * .62; iso.flat([[.4, yy], [5.6, yy], [5.6, yy + .1], [.4, yy + .1]], 0, '#5E9A78', { depth: -50, layer: 1 }); }
  for (let j = 0; j < 6; j++) { const xx = .6 + j * .8; iso.flat([[xx, -1.6], [xx + .1, -1.6], [xx + .1, 1.6], [xx, 1.6]], 0, '#5E9A78', { depth: -50, layer: 1 }); }
  // VRM heatsinks with fins around the CPU
  const hs = tri('#7C8597'), fin = tri('#9AA3B2');
  iso.box(CPU.x - 1.5, CPU.y - .2, 0, 1.0, 4.8, .7, hs); for (let k = 0; k < 8; k++) iso.box(CPU.x - 1.45, CPU.y - .1 + k * .6, .7, .9, .22, .5, fin);
  iso.box(CPU.x - .2, CPU.y - 1.7, 0, 4.8, 1.0, .7, hs); for (let k = 0; k < 8; k++) iso.box(CPU.x - .1 + k * .6, CPU.y - 1.65, .7, .22, .9, .5, fin);
  // rear I/O block
  iso.box(-.3, -2.0, 0, 1.2, 3.2, 1.6, tri('#8A93A3')); iso.box(-.25, -1.7, 1.6, 1.1, .5, .2, tri('#5A5F6E'));
  // chipset heatsink, M.2 SSD, PCIe x16 slot
  iso.box(.4, 12.3, 0, 2.2, 1.5, .5, tri('#5A6274')); iso.box(.7, 12.6, .5, 1.6, .9, .06, tri('#E9BE5C'));
  iso.box(.3, 10.4, 0, 2.6, .9, .1, tri('#2E3340')); iso.box(.5, 10.5, .1, 1.0, .7, .05, tri('#3C7FB1')); iso.box(1.7, 10.5, .1, .5, .7, .06, tri('#22252E'));
  iso.box(.2, 8.6, 0, 2.7, .45, .4, tri('#3B404C')); iso.box(2.75, 8.55, 0, .25, .55, .5, tri('#D9D3C7'));
  // 24-pin power connector
  iso.box(13.3, 5.0, 0, .7, 2.6, .9, tri('#E9E5DA'));
  for (let j = 0; j < 12; j++) for (let q = 0; q < 2; q++) iso.flat([[13.38 + q * .32, 5.12 + j * .2], [13.58 + q * .32, 5.12 + j * .2], [13.58 + q * .32, 5.26 + j * .2], [13.38 + q * .32, 5.26 + j * .2]], .9, '#2E3340', { depth: 50, layer: 1 });
  // small SMD parts scattered on free board areas
  for (let n = 0; n < 46; n++) { const hx = hash(n * 3.1), hy = hash(n * 7.7); const zone = n % 2 ? [12.2, 14.2, -1.6, 4.4] : [6.4, 7.4, -1.6, 0.4]; const x = lerp(zone[0], zone[1], hx), y = lerp(zone[2], zone[3], hy); iso.box(x, y, 0, .22, .34, .12, n % 3 ? tri('#2E3340') : tri('#C9A46A')); }
  // silkscreen slot labels
  ['A1', 'A2', 'B1', 'B2'].forEach((l, i) => iso.text3(l, SX[i] - .05, SY0 - 1.05, .01, { plane: 'xy', size: .55, tri: ['#CFE3D6', '#CFE3D6', '#CFE3D6'], face: '#CFE3D6', depth: -40, weight: 700 }));
  // CPU socket + chip
  iso.box(CPU.x, CPU.y, 0, CPU.w, CPU.d, .3, C.sock);
  const glow = seg(t, L.l03 + .3, L.l03 + 1) * (1 - seg(t, L.l09, L.l09 + 1));
  iso.box(CPU.x + .55, CPU.y + .55, .3, CPU.w - 1.1, CPU.d - 1.1, .38, C.cpu);
  iso.box(CPU.x + 1.3, CPU.y + 1.3, .68, CPU.w - 2.6, CPU.d - 2.6, .08, glow > 0 ? tri(mixHex('#7A7F8C', '#E9BE5C', glow)) : C.cpu);
  // 4 DIMM slots with latches
  for (let i = 0; i < 4; i++) {
    iso.box(SX[i] - .05, SY0, 0, .5, SLEN, .55, C.slot);
    iso.box(SX[i] - .1, SY0 - .45, 0, .6, .45, .9, tri('#D9D3C7'));
    iso.box(SX[i] - .1, SY0 + SLEN, 0, .6, .45, .9, tri('#D9D3C7'));
  }
  // a few capacitors as texture
  for (const [x, y] of [[1.2, 11.5], [2.4, 11.5], [3.6, 11.5], [12.9, 2], [12.9, 3.4], [12.9, 4.8]]) iso.cyl(x, y, 0, .35, .8, tri('#9AA3B2'));
}
function mixHex(a, b, f) { const p = s => [1, 3, 5].map(i => parseInt(s.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(lerp(v, B[i], f)).toString(16).padStart(2, '0')).join(''); }

function drawSticks(iso, t) {
  for (let i = 0; i < 2; i++) {
    const { x, z, sq } = stickPos(i, t);
    if (t < [.5, .85][i]) continue;
    const h = 3.0 * sq;
    iso.keep = true;
    iso.box(x + .07, SY0 + .35, z, .26, SLEN - .7, .22, tri('#D4A640'));
    iso.box(x + .05, SY0 + .25, z + .22, .3, SLEN - .5, h - .22, C.stick);
    for (let k = 0; k < 8; k++) iso.box(x + .35, SY0 + .75 + k * 1.15, z + .75 * sq, .08, .85, 1.25 * sq, tri('#22252E'));
    iso.box(x + .35, SY0 + .5, z + 2.15 * sq, .05, SLEN - 1.0, .35 * sq, tri('#F2E6D0'));
    const lit = dual => dual ? (i === 0 ? C.B : C.A) : C.A;
    iso.box(x + .02, SY0 + .2, z + h, .36, SLEN - .4, .22, C.stickTop);
    iso.box(x + .1, SY0 + .4, z + h + .22, .16, SLEN - .8, .06, tri(t >= T4 ? lit(true) : (t > L.l04 ? C.A : '#9AA3B2')));
    iso.keep = false;
  }
}

// channel plates under slot pairs
function drawPlates(iso, t) {
  const a = eo(seg(t, L.l03 + 1.2, L.l03 + 2.2)) * (1 - seg(t, L.l09 - .2, L.l09 + .6));
  if (a <= 0) return;
  const pl = (x0, x1, col) => { iso.flat([[x0, SY0 - .9], [x1, SY0 - .9], [x1, SY0 + SLEN + .9], [x0, SY0 + SLEN + .9]], .002, col, { a: a * .55, depth: -49, layer: 1 }); };
  iso.keep = true; pl(SX[0] - .45, SX[1] + .85, C.A); pl(SX[2] - .45, SX[3] + .85, C.B); iso.keep = false;
}

// routes with packets
function drawRoute(iso, t, pts, drops, col, grow, alpha, nPk, speed, endDrop) {
  if (grow <= 0 || alpha <= 0) return;
  const p3 = partial(pts, grow).map(p => [p[0], p[1], .03]);
  iso.keep = true;
  if (p3.length > 1) iso.line3(p3, col, .26, { world: true, a: alpha, layer: 1, depth: -48 });
  if (grow >= 1) for (const dx of drops) iso.line3([[dx, pts[pts.length - 1][1], .03], [dx, SY0 + SLEN + .5, .03]], col, .26, { world: true, a: alpha, depth: -48 });
  // packets
  if (grow >= 1 && nPk) {
    const path = pts.concat([[endDrop, pts[pts.length - 1][1]], [endDrop, SY0 + SLEN + .5]]);
    for (let i = 0; i < nPk; i++) {
      const u = ((t * speed + i / nPk) % 1 + 1) % 1, [x, y] = along(path, u);
      const pop = seg(u, 0, .06) * (1 - seg(u, .94, 1));
      if (pop > 0) {
        iso.box(x - .22, y - .22, .06, .44, .44, .44 * pop, tri(col));
        for (let k = 1; k <= 3; k++) { const [tx, ty] = along(path, Math.max(0, u - k * .018)); const s2 = .3 - k * .06; iso.alpha = .55 - k * .14; iso.box(tx - s2 / 2, ty - s2 / 2, .06, s2, s2, s2 * pop, tri(col)); iso.alpha = 1; }
      }
    }
  }
  iso.keep = false;
}

// ---------- screen-space furniture ----------
function title(g, s, y, a, size = 84, color = PAL.ink) {
  if (a <= 0) return;
  g.save(); g.beginPath(); g.rect(0, y - size * 1.4, W * ss(a), size * 2); g.clip();
  haloText(g, s, W / 2, y, { font: `700 ${size}px ${FONT}`, align: 'center', track: size * .1, color, hw: 10 });
  g.restore();
}
function isoBar(g, y, m, label, value, a) {
  if (a <= 0) return;
  g.save(); g.globalAlpha = a;
  haloText(g, label, W / 2, y - 64, { font: `600 30px ${FONT}`, align: 'center', track: 3.5 });
  iconGrid(g, W / 2 - 8 * 96 / 2, y - 48, 8, m, 8, 96, (g, x, yy, s, lit, i) => ICON.box(g, x, yy, s * 1.05, i < 4 ? tri(C.A) : tri(C.B), lit));
  haloText(g, value, W / 2, y + 110, { font: `400 64px ${FONT}`, align: 'center', track: 1 });
  g.restore();
}

// subtitles: map-label card, groups ≤ 22 chars, spoken word highlighted
function groups() {
  const out = [];
  for (const id of Object.keys(L)) {
    const ws = LEG[id] || [], t0 = L[id]; let cur = [];
    const push = () => { if (cur.length) out.push({ id, words: cur.map(w => ({ s: w[0], a: t0 + w[1], b: t0 + w[2] })) }); cur = []; };
    for (const w of ws) { const len = cur.map(c => c[0]).join(' ').length; if (cur.length && len + 1 + w[0].length > 22) push(); cur.push(w); }
    push();
  }
  for (let i = 0; i < out.length; i++) { const gp = out[i]; gp.t0 = gp.words[0].a; const nx = out[i + 1]; const lineEnd = L[gp.id] + (DURS[gp.id] || 0); gp.t1 = nx && nx.id === gp.id ? nx.words[0].a : Math.max(gp.words[gp.words.length - 1].b + .35, lineEnd + .25); }
  return out;
}
let GROUPS = null;
function subtitle(g, t) {
  if (NOSUB) return null;
  GROUPS ??= groups();
  const gp = GROUPS.find(x => t >= x.t0 && t < x.t1); if (!gp) return null;
  const fs = 58, y = 1350; g.save(); g.font = `600 ${fs}px ${FONT}`;
  const text = gp.words.map(w => w.s).join(' '), tw = g.measureText(text).width, pad = 34, bw = tw + pad * 2 + 46, bh = fs + 44;
  const x0 = W / 2 - bw / 2, y0 = y - bh / 2, k = eo(seg(t, gp.t0, gp.t0 + .12));
  g.globalAlpha = k; g.beginPath(); g.roundRect(x0 + 6, y0 + 8, bw, bh, 14); g.fillStyle = 'rgba(46,37,34,.14)'; g.fill();
  g.beginPath(); g.roundRect(x0, y0, bw, bh, 14); g.fillStyle = PAL.paper; g.fill(); g.lineWidth = 3; g.strokeStyle = PAL.ink; g.stroke();
  ICON.box(g, x0 + 36, y + 2, 34, tri('#E0715A'), 1);
  let x = x0 + pad + 46; g.textBaseline = 'middle';
  for (const w of gp.words) { const on = t >= w.a - .03 && t < w.b + .05; g.fillStyle = on ? '#C9453A' : PAL.ink; g.fillText(w.s, x, y + 3); x += g.measureText(w.s + ' ').width; }
  g.restore();
  return { id: 'sub', text, x0, y0, x1: x0 + bw, y1: y0 + bh, pass: true };
}

// ---------- insets ----------
function insetFPS(g, cx, cy, R, c, t) {
  const I = new Iso(g, W, H); I.cam = { x: 0, y: 0, z: 1.2, k: R / 3.2 };
  g.save(); g.translate(cx - W / 2, cy - H / 2);
  I.box(-2.4, -.6, 0, 4.8, 1.2, .3, tri('#B8B2A6'));            // stand base
  I.box(-.3, -.2, .3, .6, .4, 1.2, tri('#5A5F6E'));             // neck
  I.box(-3, -.35, 1.4, 6, .5, 3.4, tri('#2E3340'), { decal: (J, b) => {
    // screen on the +y face: bars rising (frames)
    const f = eo(seg(t, L.l06 + 1.2, L.l06 + 4.5));
    for (let i = 0; i < 5; i++) {
      const hh = (.6 + i * .45) * lerp(.35, 1, f), x0 = -2.4 + i * 1.0;
      J.face3([[x0, .16, 1.75], [x0 + .7, .16, 1.75], [x0 + .7, .16, 1.75 + hh], [x0, .16, 1.75 + hh]], tri(i < 2 ? C.A : '#7BA75F'), { both: true, color: i % 2 ? '#7BA75F' : '#5A9BCB' });
    }
  } });
  I.flush(); g.restore();
  haloText(g, 'VÍDEO INTEGRADO', cx, cy + R * .72, { font: `600 30px ${FONT}`, align: 'center', track: 3 });
}
function insetStick(g, cx, cy, R, c, t) {
  const I = new Iso(g, W, H); I.cam = { x: 0, y: 0, z: 1.6, k: R / 3.0 };
  g.save(); g.translate(cx - W / 2, cy - H / 2);
  const op = eo(seg(t, L.l02 + 1.6, L.l02 + 2.4));                       // heat spreader slides away
  I.box(-.2, -3.2, 0, .3, 6.4, .3, tri('#D4A640'));
  I.box(-.2, -3.2, .3, .25, 6.4, 3.0, tri('#2F6B4F'));
  for (let k = 0; k < 4; k++) I.box(.05, -2.8 + k * 1.55, .9, .25, 1.2, 1.6, tri('#22252E'));
  I.box(.35 + op * 2.2, -3.3, .25, .12, 6.6, 3.1, tri('#E0715A'));
  I.flush(); g.restore();
  haloText(g, 'CHIPS DE MEMÓRIA', cx, cy + R * .78, { font: `600 30px ${FONT}`, align: 'center', track: 3 });
}
function insetBIOS(g, cx, cy, R, c, t) {
  g.save(); g.fillStyle = '#26304A'; g.fillRect(cx - R, cy - R, 2 * R, 2 * R);
  g.textBaseline = 'middle';
  haloText(g, 'BIOS', cx, cy - R * .5, { font: `700 54px ${FONT}`, align: 'center', track: 6, color: '#F2E6D0', halo: false });
  const rows = ['XMP / EXPO', 'MEMÓRIA'], on = eo(seg(t, L.l08 + 3.0, L.l08 + 3.5));
  // toggle row
  const y = cy - 10; haloText(g, rows[0], cx - R * .62, y, { font: `600 36px ${FONT}`, color: '#F2E6D0', halo: false, track: 2 });
  const sx = cx + R * .32, sw = 110, sh = 54;
  g.beginPath(); g.roundRect(sx, y - sh / 2, sw, sh, sh / 2); g.fillStyle = mixHex('#59607A', '#5E9A4A', on); g.fill();
  g.beginPath(); g.arc(sx + sh / 2 + (sw - sh) * on, y, sh / 2 - 6, 0, TAU); g.fillStyle = '#FBF4E6'; g.fill();
  haloText(g, on > .5 ? 'LIGADO' : 'DESLIGADO', cx, cy + R * .38, { font: `600 32px ${FONT}`, align: 'center', color: on > .5 ? '#9BD27A' : '#B8B2A6', halo: false, track: 3 });
  g.restore();
}

// ---------- events (sound cues) ----------
export function events() {
  const ev = [{ t: .5 + .45, type: 'thud' }, { t: .85 + .45, type: 'thud' }, { t: T1, type: 'lift' }, { t: T4, type: 'click' },
    { t: L.l03 + 1.2, type: 'pop' }, { t: L.l04 + .6, type: 'whoosh' }, { t: T4 + .4, type: 'whoosh' }, { t: L.l06 + .3, type: 'pop' },
    { t: L.l07 + .4, type: 'pop' }, { t: L.l08 + .3, type: 'pop' }, { t: L.l08 + 3.0, type: 'click' }, { t: L.l09 + .2, type: 'chime' }];
  for (let i = 0; i < 4; i++) ev.push({ t: L.l01 + 3.4 + i * .15, type: 'tick' });
  for (let i = 4; i < 8; i++) ev.push({ t: L.l05 + 5.4 + (i - 4) * .15, type: 'tick' });
  return ev.sort((a, b) => a.t - b.t);
}

let _texts = [];
export function texts() { return _texts; }

// ---------- frame ----------
export function render(g, t) {
  _texts = [];
  g.fillStyle = PAL.bg; g.fillRect(0, 0, W, H);
  // faint iso dot lattice
  g.fillStyle = 'rgba(46,37,34,.07)';
  for (let y = 0; y < H; y += 34) for (let x = (y / 34 % 2) * 29; x < W; x += 58) { g.beginPath(); g.arc(x, y, 2, 0, TAU); g.fill(); }

  const iso = new Iso(g, W, H), c = cam(t);
  iso.cam = { x: c.x, y: c.y, z: c.z, k: c.k };
  // vertical framing: board centre at screen y ≈ 760
  iso.cam.z = c.z - (900 - H / 2) / c.k;

  // focus + context during the single-channel explanation and on the end card
  iso.desat = Math.max(ss(seg(t, L.l04 + .3, L.l04 + 1.2)) * (1 - ss(seg(t, L.l05, L.l05 + .8))), ss(seg(t, L.l09, L.l09 + 1)) * .9);

  // board shadow
  const sh = [[-.6, -2.2], [14.6, -2.2], [14.6, 14.2], [-.6, 14.2]].map(p => iso.P(p[0] + .9, p[1] + .9, -2.6));
  g.save(); g.filter = 'blur(18px)'; g.beginPath(); sh.forEach((p, i) => i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); g.fillStyle = 'rgba(46,37,34,.16)'; g.fill(); g.restore();

  drawBoard(iso, t);
  drawPlates(iso, t);
  // routes: single channel (both sticks on A) until the move, then A→slot 2 and B→slot 4
  const dual = t >= T4;
  const gA = eo(seg(t, L.l04 + .5, L.l04 + 1.6)), aA = 1 - seg(t, L.l09, L.l09 + .8);
  if (!dual) drawRoute(iso, t, routeA, dropsA, C.A, gA, aA * (1 - seg(t, T1, T1 + .3) * .6), 6, .45, SX[0] + .2);
  else drawRoute(iso, t, routeA, [SX[1] + .2], C.A, 1, aA, 6, .45, SX[1] + .2);
  const gB = eo(seg(t, T4 + .4, T4 + 1.5));
  drawRoute(iso, t, routeB, [SX[3] + .2], C.B, gB, aA, 6, .45, SX[3] + .2);
  drawSticks(iso, t);
  // manual (book) on the board corner
  const bk = back(seg(t, L.l07 + .3, L.l07 + .8), 1.6) * (1 - seg(t, L.l09, L.l09 + .6));
  if (bk > 0) { iso.box(.6, 8.6, 0, 3.6 * bk, 2.6, .5, tri('#FBF4E6')); iso.box(.55, 8.55, .5, 3.7 * bk, 2.7, .14, C.book); }
  iso.flush();

  // ---- labels (screen space) ----
  const P = (x, y, z) => iso.P(x, y, z);
  // opening title + Isotype half
  title(g, 'SLOT ERRADO?', 330, seg(t, .2, .9) * (1 - seg(t, L.l02 - .3, L.l02)), 92, '#C9453A');
  if (t < L.l02) _texts.push({ id: 'title', text: 'SLOT ERRADO?', x0: 100, y0: 250, x1: 980, y1: 360 });
  const bar1 = seg(t, L.l01 + 2.6, L.l01 + 3.2) * (1 - seg(t, L.l02 - .3, L.l02));
  isoBar(g, 500, clamp((t - (L.l01 + 3.4)) / .15, 0, 4), 'BANDA DE MEMÓRIA', '50%', bar1);
  // slots + channels
  pin(iso, SX[3] + .2, SY0 + SLEN + .2, .9, { title: '4 SLOTS', dir: 1, up: 90, len: 40, a: seg(t, L.l02 + 1.2, L.l02 + 2.4) * (1 - seg(t, L.l04, L.l04 + .4)) });
  title(g, 'CANAL A · CANAL B', 330, seg(t, L.l02 + 3.8, L.l02 + 4.6) * (1 - seg(t, L.l04 - .3, L.l04)), 64);
  pin(iso, SX[0] + .2, SY0 - .7, .1, { title: 'CANAL A', dir: -1, up: 120, len: 60, dot: C.A, a: seg(t, L.l02 + 4.2, L.l02 + 5.4) * (1 - seg(t, L.l04, L.l04 + .4)) });
  pin(iso, SX[3] + .2, SY0 - .7, .1, { title: 'CANAL B', dir: 1, up: 200, len: 40, dot: C.B, a: seg(t, L.l02 + 4.6, L.l02 + 5.8) * (1 - seg(t, L.l04, L.l04 + .4)) });
  pin(iso, CPU.x + CPU.w / 2, CPU.y + CPU.d / 2, .8, { title: 'CPU', dir: -1, up: 110, len: 50, a: seg(t, L.l03 + .3, L.l03 + 1.3) * (1 - seg(t, L.l09, L.l09 + .5)) });
  pin(iso, SX[0] + .2, SY0 + SLEN * .75, 3.6, { title: 'MAIS PERTO DA CPU', dir: -1, up: 300, len: 40, a: seg(t, L.l03 + 2.4, L.l03 + 3.6) * (1 - seg(t, L.l04, L.l04 + .4)) });
  if (t > L.l02 + 4 && t < L.l04) _texts.push({ id: 'canais', text: 'CANAL A · CANAL B', x0: 150, y0: 270, x1: 930, y1: 350 });
  // single channel
  title(g, '1 CANAL · 1 CAMINHO', 330, seg(t, L.l04 + 1.8, L.l04 + 2.6) * (1 - seg(t, L.l05 - .3, L.l05)), 64);
  isoBar(g, 500, 4, 'BANDA DE MEMÓRIA', '50%', seg(t, L.l04 + 4, L.l04 + 4.6) * (1 - seg(t, L.l05 - .3, L.l05)));
  if (t > L.l04 + 2 && t < L.l05) _texts.push({ id: 'single', text: '1 CANAL · 1 CAMINHO', x0: 130, y0: 270, x1: 950, y1: 350 });
  // dual channel
  title(g, 'DUAL CHANNEL', 330, seg(t, T4 + .3, T4 + 1.0) * (1 - seg(t, L.l06 - .3, L.l06)), 92, C.A);
  isoBar(g, 500, clamp((t - (L.l05 + 5.4)) / .15 + 4, 4, 8) * (t > L.l05 + 5.2 ? 1 : 0) || 4, 'BANDA DE MEMÓRIA', t > L.l05 + 6 ? '2×' : '50%', seg(t, L.l05 + 4.6, L.l05 + 5.2) * (1 - seg(t, L.l06 - .3, L.l06)));
  if (t > T4 && t < L.l06) _texts.push({ id: 'dual', text: 'DUAL CHANNEL', x0: 150, y0: 250, x1: 930, y1: 360 });
  // inside the stick: heat spreader slides off, chips revealed
  const sa = seg(t, L.l02 + .6, L.l02 + 1.4) * (1 - seg(t, L.l02 + 3.4, L.l02 + 3.9));
  if (sa > 0) { const sp = P(SX[1] + .2, SY0 + SLEN * .5, 2.0); inset(iso, sp[0], sp[1], 540, 640, 250, sa, (g, cx, cy, R, c) => insetStick(g, cx, cy, R, c, t)); }
  // iGPU inset
  const cp = P(CPU.x + CPU.w / 2, CPU.y + CPU.d / 2, .8);
  const ia = seg(t, L.l06 + .3, L.l06 + 1.3) * (1 - seg(t, L.l07 - .4, L.l07));
  if (ia > 0) { title(g, 'MAIS QUADROS POR SEGUNDO', 330, seg(t, L.l06 + 1.5, L.l06 + 2.2) * (1 - seg(t, L.l07 - .4, L.l07)), 50); inset(iso, cp[0], cp[1], 540, 640, 250, ia, (g, cx, cy, R, c) => insetFPS(g, cx, cy, R, c, t)); }
  // manual + rings on slots 2 and 4
  pin(iso, 2.4, 9.9, .64, { title: 'MANUAL DA PLACA', dir: 1, up: 170, len: 30, a: seg(t, L.l07 + .7, L.l07 + 1.7) * (1 - seg(t, L.l08, L.l08 + .4)) });
  const ra = seg(t, L.l07 + 1.2, L.l07 + 2.0) * (1 - seg(t, L.l08, L.l08 + .4));
  if (ra > 0) for (const [i, tag] of [[1, '2'], [3, '4']]) { const p = P(SX[i] + .2, SY0 + SLEN + .4, 1.2); ring(g, p[0], p[1], 52, ra, t, tag, { color: i === 1 ? C.A : C.B, lw: 5, ts: 44, ang: -.5 }); }
  title(g, 'SLOTS 2 E 4', 330, ra, 80);
  // BIOS inset
  const ba = seg(t, L.l08 + .3, L.l08 + 1.3) * (1 - seg(t, L.l09 - .4, L.l09));
  if (ba > 0) { title(g, 'ATIVE O XMP / EXPO', 330, seg(t, L.l08 + 1.0, L.l08 + 1.8) * (1 - seg(t, L.l09 - .4, L.l09)), 60); inset(iso, cp[0], cp[1], 540, 640, 250, ba, (g, cx, cy, R, c) => insetBIOS(g, cx, cy, R, c, t), { bg: '#26304A' }); }

  // end card: the legend
  const ea = seg(t, L.l09 + .2, L.l09 + 1.0);
  if (ea > 0) {
    g.save(); g.globalAlpha = ea * .92; g.fillStyle = PAL.paper; g.fillRect(0, 0, W, H); g.restore();
    g.save(); g.globalAlpha = ea; const s = 300 * back(seg(t, L.l09 + .3, L.l09 + 1.1), 1.5);
    g.save(); g.beginPath(); g.arc(W / 2, 560, s / 2, 0, TAU); g.clip(); g.drawImage(LOGO, W / 2 - s / 2, 560 - s / 2, s, s); g.restore();
    haloText(g, 'COMENTA', W / 2, 860, { font: `700 110px ${FONT}`, align: 'center', track: 10 });
    haloText(g, 'RAM', W / 2, 1010, { font: `700 150px ${FONT}`, align: 'center', track: 14, color: '#C9453A' });
    haloText(g, 'CHECKLIST DE UPGRADE', W / 2, 1090, { font: `600 34px ${FONT}`, align: 'center', track: 4 });
    haloText(g, 'PC EM CAMADAS', W / 2, 1190, { font: `600 30px ${FONT}`, align: 'center', track: 6, color: '#3C7FB1' });
    g.restore();
    _texts.push({ id: 'end', text: 'COMENTA RAM CHECKLIST DE UPGRADE PC EM CAMADAS', x0: 100, y0: 380, x1: 980, y1: 1200 });
  }
  const st = subtitle(g, t); if (st) _texts.push(st);
}
