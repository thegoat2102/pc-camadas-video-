// Shared pieces for "7 erros que roubam FPS" (landscape 1920x1080): text furniture, the PC case, fans, air.
import { Iso, PAL, tri, haloText, ICON, clamp, lerp, seg, ss, eo, eio, back, TAU, FONT, hash } from './engine.js';
export const W = 1080, H = 1920;

export const C = {
  floor: tri('#E4D5B8'), wall: tri('#EFE5D2', .12, .16), base: tri('#CDBB99'),
  shell: tri('#3B404C'), shell2: tri('#4A505E'), psu: tri('#2F333D'),
  pcb: tri('#3E7A5C'), heat: tri('#9AA3B2'), fin: tri('#C3C9D3'), ram: tri('#E0715A'), gpu: tri('#2B2F38'), gpuTop: tri('#6B7384'),
  gold: tri('#E9BE5C'), chip: tri('#2E3340'),
  hot: '#D9452F', warm: '#F08A3C', cool: '#3C7FB1', ok: '#5E9A4A', ink: PAL.ink, A: '#3C7FB1', B: '#D9609A',
};

// ---------- camera from keyframes [t, x, y, z, k] ----------
export function camK(K, t) {
  let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++;
  const a = K[i], b = K[i + 1] || a, f = eio(seg(t, a[0], b[0]));
  return { x: lerp(a[1], b[1], f), y: lerp(a[2], b[2], f), z: lerp(a[3], b[3], f), k: Math.exp(lerp(Math.log(a[4]), Math.log(b[4]), f)) };
}
export function setCam(iso, c, cy = 520) { iso.cam = { x: c.x, y: c.y, z: c.z - (cy - H / 2) / c.k, k: c.k }; }

// ---------- text furniture ----------
export function title(g, s, x, y, a, size = 72, color = PAL.ink, align = 'center') {
  if (a <= 0) return;
  g.save(); g.globalAlpha = clamp(a * 3);
  g.beginPath(); if (align === 'center') g.rect(x - W / 2 * ss(a), y - size * 1.4, W * ss(a), size * 2); else g.rect(x - 20, y - size * 1.4, W * ss(a), size * 2); g.clip();
  haloText(g, s, x, y, { font: `700 ${size}px ${FONT}`, align, track: size * .05, color, hw: 12 });
  g.restore();
}
export function small(g, s, x, y, a = 1, align = 'center', size = 22, color = '#6A5F55') {
  if (a <= 0) return; g.save(); g.globalAlpha = a; haloText(g, s, x, y, { font: `500 ${size}px ${FONT}`, align, color, hw: 6 }); g.restore();
}
export function panel(g, x, y, w, h, a = 1, fill = '#FFFDF7') {
  if (a <= 0) return; g.save(); g.globalAlpha = a;
  g.beginPath(); g.roundRect(x + 8, y + 10, w, h, 22); g.fillStyle = 'rgba(46,37,34,.14)'; g.fill();
  g.beginPath(); g.roundRect(x, y, w, h, 22); g.fillStyle = fill; g.fill(); g.lineWidth = 4; g.strokeStyle = PAL.ink; g.stroke(); g.restore();
}
export function check(g, x, y, s, on = 1, bad = false) {
  g.save(); g.beginPath(); g.roundRect(x, y - s / 2, s, s, s * .2); g.fillStyle = bad ? C.hot : C.ok; g.globalAlpha *= on; g.fill();
  g.lineWidth = s * .13; g.strokeStyle = '#FFFDF7'; g.lineCap = 'round'; g.lineJoin = 'round'; g.beginPath();
  if (bad) { g.moveTo(x + s * .3, y - s * .2); g.lineTo(x + s * .7, y + s * .2); g.moveTo(x + s * .7, y - s * .2); g.lineTo(x + s * .3, y + s * .2); }
  else { g.moveTo(x + s * .24, y); g.lineTo(x + s * .44, y + s * .2); g.lineTo(x + s * .76, y - s * .2); }
  g.stroke(); g.restore();
}
// horizontal meter: label, fraction, colour
export function meter(g, x, y, w, label, f, col, a = 1, right = '') {
  if (a <= 0) return; g.save(); g.globalAlpha = a;
  haloText(g, label, x, y - 18, { font: `700 30px ${FONT}`, track: 2 });
  if (right) haloText(g, right, x + w, y - 18, { font: `700 30px ${FONT}`, align: 'right', color: col });
  g.beginPath(); g.roundRect(x, y, w, 34, 17); g.fillStyle = '#E9DFCB'; g.fill(); g.lineWidth = 3; g.strokeStyle = PAL.ink; g.stroke();
  g.beginPath(); g.roundRect(x + 5, y + 5, Math.max(0, (w - 10) * clamp(f)), 24, 12); g.fillStyle = col; g.fill();
  g.restore();
}
export function heart(g, x, y, s, col = C.hot) {
  g.save(); g.translate(x, y); g.scale(s / 40, s / 40); g.beginPath(); g.moveTo(0, 12); g.bezierCurveTo(-26, -6, -14, -28, 0, -14); g.bezierCurveTo(14, -28, 26, -6, 0, 12); g.fillStyle = col; g.fill(); g.restore();
}
export function spark(g, x, y, r, t, n = 10, col = '#F2C14E') {
  g.save(); g.strokeStyle = col; g.lineWidth = 4; g.lineCap = 'round';
  for (let i = 0; i < n; i++) { const a = i / n * TAU + t * 3, r0 = r * (.3 + .3 * hash(i + Math.floor(t * 12))), r1 = r * (.7 + .5 * hash(i * 7 + Math.floor(t * 12))); g.beginPath(); g.moveTo(x + Math.cos(a) * r0, y + Math.sin(a) * r0); g.lineTo(x + Math.cos(a) * r1, y + Math.sin(a) * r1); g.stroke(); }
  g.restore();
}
export function smoke(g, x, y, t, a = 1) {
  if (a <= 0) return; g.save();
  for (let i = 0; i < 9; i++) { const u = (t * .5 + i / 9) % 1, px = x + (hash(i) - .5) * 60 + Math.sin(u * 6 + i) * 18, py = y - u * 160, r = 18 + u * 40; g.globalAlpha = a * .35 * (1 - u); g.beginPath(); g.arc(px, py, r, 0, TAU); g.fillStyle = '#6A6460'; g.fill(); }
  g.restore();
}

// ---------- fans ----------
// fan in a YZ plane (axis along x); call inside a queued fn
export function fanYZ(iso, x, cy, cz, r, ang, rim, blade, hub = '#2E2522') {
  const P = (y, z) => iso.P(x, y, z);
  iso.poly([[-r, -r], [r, -r], [r, r], [-r, r]].map(([a, b]) => P(cy + a * 1.08, cz + b * 1.08)), rim);
  const ring = []; for (let i = 0; i < 28; i++) { const a = i / 28 * TAU; ring.push(P(cy + Math.cos(a) * r, cz + Math.sin(a) * r)); }
  iso.poly(ring, '#1E2128');
  { const g = iso.g, lr = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * TAU; lr.push(P(cy + Math.cos(a) * r * .97, cz + Math.sin(a) * r * .97)); }
    g.save(); g.beginPath(); lr.forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.lineWidth = Math.max(1.5, iso.cam.k * r * .07); g.strokeStyle = blade; g.shadowColor = blade; g.shadowBlur = iso.cam.k * r * .5; g.stroke(); g.restore();
    for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const sp = P(cy + u * r * .92, cz + v * r * .92); g.beginPath(); g.arc(sp[0], sp[1], Math.max(1, iso.cam.k * r * .05), 0, TAU); g.fillStyle = '#9AA3B2'; g.fill(); } }
  for (let b = 0; b < 7; b++) {
    const a0 = ang + b / 7 * TAU, pts = [];
    for (let s = 0; s <= 6; s++) { const rr = lerp(r * .28, r * .92, s / 6), aa = a0 + s * .07; pts.push(P(cy + Math.cos(aa) * rr, cz + Math.sin(aa) * rr)); }
    for (let s = 6; s >= 0; s--) { const rr = lerp(r * .28, r * .92, s / 6), aa = a0 + .5 + s * .09; pts.push(P(cy + Math.cos(aa) * rr, cz + Math.sin(aa) * rr)); }
    iso.poly(pts, blade);
  }
  const hb = []; for (let i = 0; i < 16; i++) { const a = i / 16 * TAU; hb.push(P(cy + Math.cos(a) * r * .28, cz + Math.sin(a) * r * .28)); }
  iso.poly(hb, hub);
}
// fan in an XZ plane (axis along y)
export function fanXZ(iso, cx, y, cz, r, ang, rim, blade, hub = '#2E2522') {
  const P = (x, z) => iso.P(x, y, z);
  iso.poly([[-r, -r], [r, -r], [r, r], [-r, r]].map(([a, b]) => P(cx + a * 1.08, cz + b * 1.08)), rim);
  const ring = []; for (let i = 0; i < 28; i++) { const a = i / 28 * TAU; ring.push(P(cx + Math.cos(a) * r, cz + Math.sin(a) * r)); }
  iso.poly(ring, '#1E2128');
  { const g = iso.g, lr = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * TAU; lr.push(P(cx + Math.cos(a) * r * .97, cz + Math.sin(a) * r * .97)); }
    g.save(); g.beginPath(); lr.forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.lineWidth = Math.max(1.5, iso.cam.k * r * .07); g.strokeStyle = blade; g.shadowColor = blade; g.shadowBlur = iso.cam.k * r * .5; g.stroke(); g.restore();
    for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const sp = P(cx + u * r * .92, cz + v * r * .92); g.beginPath(); g.arc(sp[0], sp[1], Math.max(1, iso.cam.k * r * .05), 0, TAU); g.fillStyle = '#9AA3B2'; g.fill(); } }
  for (let b = 0; b < 7; b++) {
    const a0 = ang + b / 7 * TAU, pts = [];
    for (let s = 0; s <= 6; s++) { const rr = lerp(r * .28, r * .92, s / 6), aa = a0 + s * .07; pts.push(P(cx + Math.cos(aa) * rr, cz + Math.sin(aa) * rr)); }
    for (let s = 6; s >= 0; s--) { const rr = lerp(r * .28, r * .92, s / 6), aa = a0 + .5 + s * .09; pts.push(P(cx + Math.cos(aa) * rr, cz + Math.sin(aa) * rr)); }
    iso.poly(pts, blade);
  }
  const hb = []; for (let i = 0; i < 16; i++) { const a = i / 16 * TAU; hb.push(P(cx + Math.cos(a) * r * .28, cz + Math.sin(a) * r * .28)); }
  iso.poly(hb, hub);
}

export function fanXY(iso, cx, cy, z, r, ang, rim, blade, hub = '#2E2522') {
  const P = (x, y) => iso.P(x, y, z);
  iso.poly([[-r, -r], [r, -r], [r, r], [-r, r]].map(([a, b]) => P(cx + a * 1.08, cy + b * 1.08)), rim);
  const ring = []; for (let i = 0; i < 28; i++) { const a = i / 28 * TAU; ring.push(P(cx + Math.cos(a) * r, cy + Math.sin(a) * r)); }
  iso.poly(ring, '#1E2128');
  { const g = iso.g, lr = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * TAU; lr.push(P(cx + Math.cos(a) * r * .97, cy + Math.sin(a) * r * .97)); }
    g.save(); g.beginPath(); lr.forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.lineWidth = Math.max(1.5, iso.cam.k * r * .07); g.strokeStyle = blade; g.shadowColor = blade; g.shadowBlur = iso.cam.k * r * .5; g.stroke(); g.restore();
    for (const [u, v] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const sp = P(cx + u * r * .92, cy + v * r * .92); g.beginPath(); g.arc(sp[0], sp[1], Math.max(1, iso.cam.k * r * .05), 0, TAU); g.fillStyle = '#9AA3B2'; g.fill(); } }
  for (let b = 0; b < 7; b++) { const a0 = ang + b / 7 * TAU, pts = [];
    for (let s = 0; s <= 6; s++) { const rr = lerp(r * .28, r * .92, s / 6), aa = a0 + s * .07; pts.push(P(cx + Math.cos(aa) * rr, cy + Math.sin(aa) * rr)); }
    for (let s = 6; s >= 0; s--) { const rr = lerp(r * .28, r * .92, s / 6), aa = a0 + .5 + s * .09; pts.push(P(cx + Math.cos(aa) * rr, cy + Math.sin(aa) * rr)); }
    iso.poly(pts, blade); }
  const hb = []; for (let i = 0; i < 16; i++) { const a = i / 16 * TAU; hb.push(P(cx + Math.cos(a) * r * .28, cy + Math.sin(a) * r * .28)); }
  iso.poly(hb, hub);
}

// ---------- room ----------
export function drawRoom(iso, wall = true) {
  iso.box(-.8, -6, -.5, 22, 26, .5, C.floor, { bias: -900, cull: false });
  for (let j = 1; j < 12; j++) { const xx = -.8 + j * 1.75; iso.flat([[xx, -6], [xx + .04, -6], [xx + .04, 20], [xx, 20]], 0, '#D6C5A6', { depth: -880, layer: 1 }); }
  if (wall) { iso.box(-.8, -6, 0, .8, 26, 12.5, C.wall, { bias: -850, cull: false }); iso.box(0, -6, 0, .16, 26, .55, C.base, { bias: -840, cull: false }); }
}

// ---------- the PC case (rear at x = x0, glass on +y) ----------
export const CASE = { Y0: 4.4, WC: 4.2, LC: 8.4, HC: 9.4, ZB: .35 };
// o: {x0, heat, ex (explode 0..1), badFan (0..1 = front-top fan reversed & red), glow}
export function drawCase(iso, t, o = {}) {
  const { Y0, WC, LC, HC, ZB } = CASE, x0 = o.x0 ?? 0, z0 = ZB, X1 = x0 + LC, Y1 = Y0 + WC, Z1 = z0 + HC, ex = o.ex || 0;
  const eTop = ex * 3.2, eGpu = ex * 1.6, eCool = ex * 2.4, eFront = ex * 2.6;
  for (const [fx, fy] of [[.4, .3], [LC - .9, .3], [.4, WC - .8], [LC - .9, WC - .8]]) iso.box(x0 + fx, Y0 + fy, 0, .5, .5, z0, tri('#24272E'), { bias: -400 });
  iso.box(x0, Y0, z0, .14, WC, HC, C.shell, { bias: -300 });
  iso.box(x0, Y0, z0, LC, .14, HC, C.shell, { bias: -300 });
  iso.box(x0, Y0, z0, LC, WC, .14, C.shell, { bias: -300 });
  iso.add(-290, () => fanYZ(iso, x0 + .16, Y0 + 1.5, z0 + 7.7, .95, t * 9, iso.col('#4A505E'), iso.col('#C8CDD6')));
  iso.add(-280, () => { const g = iso.g, q = [[x0 + .14, Y0 + .14, z0 + .14], [X1, Y0 + .14, z0 + .14], [X1, Y0 + .14, Z1], [x0 + .14, Y0 + .14, Z1]].map(p => iso.P(...p)); const top = iso.P(x0 + LC / 2, Y0, Z1), bot = iso.P(x0 + LC / 2, Y0, z0); g.save(); g.beginPath(); q.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); const gr = g.createLinearGradient(top[0], top[1], bot[0], bot[1]); gr.addColorStop(0, 'rgba(10,12,18,.05)'); gr.addColorStop(1, 'rgba(10,12,18,.35)'); g.fillStyle = gr; g.fill(); g.restore(); });
  iso.box(x0 + .14, Y0 + .14, z0 + .14, LC - .28, WC - .28, 1.9, C.psu);
  for (let v = 0; v < 10; v++) iso.box(x0 + .6 + v * .5, Y0 + WC - .15, z0 + .6, .22, .02, .9, tri('#1E2128'));
  iso.box(x0 + 5.5, Y0 + WC - .15, z0 + .5, 2.2, .03, 1.1, tri('#F2E6D0'));
  iso.box(x0 + .5, Y0 + .14, z0 + 2.4, 6.4, .14, 6.6, C.pcb);
  for (let j = 0; j < 7; j++) iso.box(x0 + .9 + j * .8, Y0 + .27, z0 + 2.7, .05, .02, 5.6, tri('#5E9A78'));
  iso.box(x0 + .7, Y0 + .28, z0 + 7.9, 2.6, .4, .5, C.heat); iso.box(x0 + .6, Y0 + .28, z0 + 5.6, .45, .4, 2.6, C.heat);
  iso.box(x0 + 4.6, Y0 + .28, z0 + 3.0, .9, .3, .9, C.heat);
  // motherboard detail: PCIe slots, M.2 heatsink, capacitors, 24-pin + cable, CPU 8-pin, I/O cover, chipset fins
  for (const pz of [3.3, 2.75]) iso.box(x0 + .9, Y0 + .28, z0 + pz, 4.6, .16, .18, tri('#1E2128'));
  iso.box(x0 + 1.0, Y0 + .28, z0 + 4.85, 2.6, .14, .55, tri('#7C8597')); for (let f = 0; f < 8; f++) iso.box(x0 + 1.1 + f * .32, Y0 + .42, z0 + 4.9, .08, .04, .45, tri('#9AA3B2'));
  for (let i = 0; i < 6; i++) iso.box(x0 + 1.25 + i * .28, Y0 + .28, z0 + 7.55, .16, .22, .26, tri(i % 2 ? '#2E3340' : '#B8B2A6'));
  iso.box(x0 + 6.3, Y0 + .28, z0 + 5.0, .35, .45, 1.6, tri('#F2E6D0'));
  iso.line3([[x0 + 6.6, Y0 + .7, z0 + 5.8], [x0 + 7.4, Y0 + .7, z0 + 5.6], [x0 + 7.6, Y0 + .7, z0 + 2.1]], tri('#2A2E37')[1], .38, { world: true, depth: x0 + Y0 + 9 });
  iso.box(x0 + .65, Y0 + .28, z0 + 8.55, .6, .3, .28, tri('#F2E6D0'));
  iso.line3([[x0 + .95, Y0 + .6, z0 + 8.85], [x0 + .95, Y0 + .6, z0 + 9.2], [x0 + .4, Y0 + .6, z0 + 9.2]], tri('#2A2E37')[1], .22, { world: true, depth: x0 + Y0 + 14 });
  iso.box(x0 + .5, Y0 + .28, z0 + 6.3, .75, .7, 1.5, tri('#2E3340')); iso.box(x0 + 1.24, Y0 + .3, z0 + 6.5, .03, .66, 1.1, tri(C.hot));
  for (let f = 0; f < 4; f++) iso.box(x0 + 4.65 + f * .22, Y0 + .58, z0 + 3.05, .1, .12, .8, tri('#C3C9D3'));
  iso.add(x0 + Y0 + 2, () => { const g = iso.g, yy = Y0 + .285; g.save(); g.lineWidth = Math.max(.6, iso.cam.k * .025); g.strokeStyle = 'rgba(160,215,180,.55)';
    for (let i = 0; i < 14; i++) { const zz = z0 + 2.9 + i * .33, xa = x0 + 4.0 + hash(i) * .8, xb = x0 + 6.6 - hash(i + 9) * .5; g.beginPath(); g.moveTo(...iso.P(xa, yy, zz)); g.lineTo(...iso.P(xa + .3, yy, zz + .2)); g.lineTo(...iso.P(xb, yy, zz + .2)); g.stroke(); }
    for (let i = 0; i < 26; i++) { const p = iso.P(x0 + .9 + hash(i * 3) * 5.4, yy, z0 + 2.6 + hash(i * 5) * 6.0); g.fillStyle = i % 3 ? '#1E2128' : '#C8B27A'; g.fillRect(p[0] - 1.5, p[1] - 1, 3.4, 2.2); }
    g.restore(); });
  // SSD on the shroud
  iso.box(x0 + 5.4, Y0 + 1.5, z0 + 2.04, 1.8, 1.3, .14, tri('#3C7FB1')); iso.box(x0 + 5.6, Y0 + 1.7, z0 + 2.18, 1.0, .6, .03, tri('#F2E6D0'));
  // CPU cooler (floats up when exploded)
  iso.box(x0 + 1.9, Y0 + .28, z0 + 6.0 + eCool * .3, 1.3, .5, 1.3, tri('#B8B2A6'));
  for (let k = 0; k < 9; k++) iso.box(x0 + 1.5 + k * .22, Y0 + .78 + eCool * .5, z0 + 5.2 + eCool, .1, 1.7, 2.9, C.fin);
  iso.add(X1 + Y0 + z0 + eCool, () => fanYZ(iso, x0 + 3.55, Y0 + 1.63 + eCool * .5, z0 + 6.65 + eCool, .95, -t * 7, iso.col('#3B404C'), iso.col('#8A93A3')));
  for (const dx of [4.05, 4.4]) { iso.box(x0 + dx, Y0 + .28, z0 + 5.3, .16, .62, 2.3, C.ram); iso.box(x0 + dx, Y0 + .28, z0 + 7.6, .16, .62, .12, C.gold); glowSeg(iso, [[x0 + dx + .08, Y0 + .3, z0 + 7.75], [x0 + dx + .08, Y0 + .88, z0 + 7.75]], '#B46BFF', .1, x0 + Y0 + 16); }
  // GPU (slides out towards the glass when exploded)
  if (o.sag == null) {
  iso.box(x0 + .16, Y0 + .28 + eGpu, z0 + 3.7, 6.6, 2.0, .75, C.gpu);
  iso.box(x0 + .5, Y0 + .38 + eGpu, z0 + 4.45, 6.0, 1.8, .12, C.gpuTop);
  } else {
    const sag = o.sag, segs = 12;
    for (let k = 0; k < segs; k++) { const f = k / segs, dz = -sag * 1.9 * f * f; iso.box(x0 + .16 + f * 6.6, Y0 + .28, z0 + 3.7 + dz, 6.6 / segs + .01, 2.0, .75, tri(sag > .3 ? '#3A2B2B' : '#2B2F38')); iso.box(x0 + .5 + f * 6.0, Y0 + .38, z0 + 4.45 + dz, 6.0 / segs + .01, 1.8, .12, C.gpuTop); }
    if (o.support > 0) iso.box(x0 + 6.2, Y0 + .6, z0 + 2.04, .35, .35, 1.66 * o.support, tri('#7FB3DA'));
  }
  for (let f = 0; f < 18; f++) iso.box(x0 + .5 + f * .33, Y0 + 2.29 + eGpu, z0 + 3.8, .08, .02, .5, tri('#4A505E'));
  iso.box(x0 + .5, Y0 + 2.29 + eGpu, z0 + 4.35, 5.9, .03, .07, tri(C.hot));
  glowSeg(iso, [[x0 + .5, Y0 + 2.33 + eGpu, z0 + 4.39], [x0 + 6.4, Y0 + 2.33 + eGpu, z0 + 4.39]], '#FF6A4D', .07, x0 + Y0 + 20);
  iso.box(x0 + 5.6, Y0 + 1.0 + eGpu, z0 + 4.57, .7, .5, .3, tri('#1E2128'));
  iso.line3([[x0 + 5.95, Y0 + 1.25 + eGpu, z0 + 4.9], [x0 + 6.6, Y0 + 1.25, z0 + 5.4], [x0 + 7.4, Y0 + 1.25, z0 + 5.0], [x0 + 7.6, Y0 + 1.25, z0 + 2.1]], tri('#2A2E37')[1], .26, { world: true, depth: x0 + Y0 + 13 });
  // front panel + intake fans
  iso.box(X1 - .14 + eFront, Y0, z0, .14, WC, HC, C.shell2, { bias: 300 });
  iso.add(900, () => {
    const g = iso.g; g.save(); g.fillStyle = 'rgba(20,22,28,.35)';
    for (let zz = z0 + .5; zz < Z1 - .3; zz += .32) for (let yy = Y0 + .3; yy < Y1 - .2; yy += .32) { const p = iso.P(X1 + .01 + eFront, yy + ((zz * 3 | 0) % 2) * .16, zz); g.beginPath(); g.arc(p[0], p[1], iso.cam.k * .05, 0, TAU); g.fill(); }
    g.restore();
    const bad = o.badFan || 0;
    if (o.noFront) { const q = [[X1 + .02 + eFront, Y0 + .2, z0 + .3], [X1 + .02 + eFront, Y1 - .2, z0 + .3], [X1 + .02 + eFront, Y1 - .2, Z1 - .3], [X1 + .02 + eFront, Y0 + .2, Z1 - .3]].map(p => iso.P(...p)); iso.poly(q, `rgba(217,69,47,${.35 * (o.noFront)})`); }
    else if (o.three) { [2.0, 4.8, 7.6].forEach((fz, k) => { const isBad = k === 2 && bad > .5; fanYZ(iso, X1 + .02 + eFront, Y0 + WC / 2, z0 + fz, 1.2, (isBad ? 1 : -1) * t * 8 + k, iso.col('#2E333D'), iso.col(isBad ? '#E86A50' : '#7FB3DA'), isBad ? '#5A1E18' : '#2E2522'); }); }
    else {
    fanYZ(iso, X1 + .02 + eFront, Y0 + WC / 2, z0 + 3.0, 1.3, -t * 8, iso.col('#2E333D'), iso.col('#7FB3DA'));
    const bc = bad > .5 ? '#E86A50' : '#7FB3DA';
    fanYZ(iso, X1 + .02 + eFront, Y0 + WC / 2, z0 + 6.2, 1.3, (bad > .5 ? 1 : -1) * t * 8, iso.col('#2E333D'), iso.col(bc), bad > .5 ? '#5A1E18' : '#2E2522'); }
  });
  iso.box(x0, Y0, Z1 - .14 + eTop, LC, WC, .14, C.shell2, { bias: 300 });
  if (o.topFan) iso.add(910, () => { const bad = o.topFan < 0; fanXY(iso, x0 + 2.6, Y0 + WC / 2, Z1 + .01, 1.35, (bad ? 1 : -1) * t * 8, iso.col('#2E333D'), iso.col(bad ? '#E86A50' : '#C8CDD6'), bad ? '#5A1E18' : '#2E2522'); });
  iso.add(950, () => {
    const g = iso.g, gy = Y1 + ex * 3.0, q = [[x0, gy, z0], [X1, gy, z0], [X1, gy, Z1], [x0, gy, Z1]].map(p => iso.P(...p));
    g.save(); g.beginPath(); q.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath();
    g.fillStyle = `rgba(170,205,230,${.14 + .06 * (o.heat || 0)})`; g.fill();
    g.lineWidth = iso.cam.k * .12; g.strokeStyle = iso.col('#2A2E37'); g.stroke();
    const a = iso.P(x0 + 1.2, gy, Z1 - .4), b = iso.P(x0 + 3.0, gy, Z1 - .4), c = iso.P(x0 + .4, gy, z0 + 3.0), d = iso.P(x0 + .1, gy, z0 + 4.4);
    g.beginPath(); g.moveTo(...a); g.lineTo(...b); g.lineTo(...c); g.lineTo(...d); g.closePath(); g.fillStyle = 'rgba(255,255,255,.10)'; g.fill();
    g.restore();
  });
}
export function caseShadow(iso, x0 = 0) {
  const { Y0, WC, LC } = CASE, g = iso.g;
  const sh = [[0, 0], [LC, 0], [LC, WC], [0, WC]].map(p => iso.P(x0 + p[0] + .5, Y0 + p[1] + .5, 0));
  g.save(); g.filter = 'blur(14px)'; g.beginPath(); sh.forEach((p, i) => i ? g.lineTo(...p) : g.moveTo(...p)); g.closePath(); g.fillStyle = 'rgba(46,37,34,.22)'; g.fill(); g.restore();
}

// ---------- air ----------
export function along3(p, u) {
  let tot = 0; const d = []; for (let i = 1; i < p.length; i++) { const l = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1], p[i][2] - p[i - 1][2]); d.push(l); tot += l; }
  let s = clamp(u) * tot;
  for (let i = 1; i < p.length; i++) { const l = d[i - 1]; if (s <= l) { const f = l ? s / l : 0; return [0, 1, 2].map(j => lerp(p[i - 1][j], p[i][j], f)); } s -= l; }
  return p[p.length - 1];
}
export function dot(g, p, r, col, a) { if (a <= 0) return; g.globalAlpha = a; g.beginPath(); g.arc(p[0], p[1], Math.max(.5, r), 0, TAU); g.fillStyle = col; g.fill(); }
// generic particle stream along paths(i) → [pts]; color(i,u)
export function stream(iso, t, n, paths, speed, col, size = .12, a = 1, seed = 0) {
  if (a <= 0) return; const g = iso.g, k = iso.cam.k; g.save();
  for (let i = 0; i < n; i++) {
    const u = (t * speed + hash(i + seed)) % 1, path = paths(i);
    for (let s = 3; s >= 0; s--) { const uu = u - s * .02, p = iso.P(...along3(path, uu)); dot(g, p, k * (size - s * size * .17), typeof col === 'function' ? col(i, uu) : col, a * (.85 - s * .18) * ss(seg(u, 0, .08)) * (1 - seg(u, .88, 1))); }
  }
  g.restore();
}
export function glow(g, x, y, r, col, a) { if (a <= 0) return; const gr = g.createRadialGradient(x, y, 0, x, y, r); gr.addColorStop(0, col.replace('A', a)); gr.addColorStop(1, col.replace('A', 0)); g.save(); g.fillStyle = gr; g.fillRect(x - r, y - r, 2 * r, 2 * r); g.restore(); }

export function glowSeg(iso, pts, col, w, depth) { iso.add(depth, () => { const g = iso.g; g.save(); g.beginPath(); pts.map(p => iso.P(...p)).forEach((q, i) => i ? g.lineTo(...q) : g.moveTo(...q)); g.lineCap = 'round'; g.lineWidth = Math.max(1.5, iso.cam.k * w); g.strokeStyle = col; g.shadowColor = col; g.shadowBlur = iso.cam.k * .6; g.stroke(); g.stroke(); g.restore(); }); }
