// Drawing tools shared by every shot
import { fox, pose, BAND } from '../../foxes.js';
export { fox, pose, BAND };
export const W = 1920, H = 1080, T = Math.PI * 2;
export const R = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7 + 74.7) * 43758.5453; return x - Math.floor(x); };
export const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k, at = (t, a, b) => clamp((t - a) / (b - a));
export const ease = (k) => k * k * (3 - 2 * k), out = (k) => 1 - Math.pow(1 - k, 3), into = (k) => k * k * k, spring = (k) => 1 - Math.exp(-6 * k) * Math.cos(9 * k);
export const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
export const lin = (g, y0, y1, ...c) => { const l = g.createLinearGradient(0, y0, 0, y1); c.forEach((x, i) => l.addColorStop(i / (c.length - 1), x)); return l; };
export const rad = (g, x, y, r, ...c) => { const l = g.createRadialGradient(x, y, 0, x, y, r); c.forEach((v, i) => l.addColorStop(i / (c.length - 1), v)); return l; };
export const glow = (g, x, y, r, c, a = 1) => { g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha *= a; g.fillStyle = rad(g, x, y, r, c, c + '55', c + '00'); g.fillRect(x - r, y - r, r * 2, r * 2); g.restore(); };
export const dot = (g, c, x, y, r, ry = r, a = 0) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, Math.max(0, r), Math.max(0, ry), a, 0, T); g.fill(); };
export const wob = (x, s = 0) => Math.sin(x * 1.3 + s * 5.1) * 0.5 + Math.sin(x * 2.7 + s * 2.3) * 0.3 + Math.sin(x * 5.9 + s * 9.7) * 0.2;
export function stars(g, t, n = 420, h = H, seed = 0, a = 1) { g.save(); for (let i = 0; i < n; i++) { const x = R(i, 1 + seed) * W, y = Math.pow(R(i, 2 + seed), 1.25) * h, s = 0.5 + Math.pow(R(i, 3 + seed), 6) * 2.6; g.globalAlpha = a * (0.35 + 0.65 * R(i, 4)) * (0.75 + 0.25 * Math.sin(t * (2 + R(i, 5) * 4) + i)); dot(g, ['#fff', '#cfe6ff', '#fff2d8'][i % 3], x, y, s); if (s > 2.2) glow(g, x, y, s * 8, '#bfe0ff', 0.4); } g.restore(); }
// northern lights: thin upright strips that follow three wandering ribbons, drawn small and softened
const [ac, ag] = canvas(480, 270), strip = ['#3dff6e', '#12d8b0', '#8a4dff', '#ff3f9c'].map((c) => { const [k, g] = canvas(1, 128); g.fillStyle = lin(g, 0, 128, c + '00', c + '22', c + '88', c + 'ff', c + '00'); g.fillRect(0, 0, 1, 128); return k; });
export function aurora(g, t, { power = 1, y = 0.5, h = 0.45, burst = 1, a = 1, spread = 1 } = {}) {
  ag.globalCompositeOperation = 'source-over'; ag.clearRect(0, 0, 480, 270); ag.globalCompositeOperation = 'lighter';
  for (let k = 0; k < 5; k++) for (let x = 0; x < 480; x += 2) { const u = x / 480 * 4 * spread, f = wob(u + t * 0.16 + k * 1.7, k), base = (y + (k - 2) * 0.05 + f * 0.09) * 270, fold = Math.pow(0.5 + 0.5 * Math.sin(u * 5 + t * (0.9 + k * 0.2) + f * 6 + k), 1.6), up = (h * (0.55 + 0.6 * fold) * (0.75 + 0.35 * power)) * 270 * burst; ag.globalAlpha = clamp((0.035 + 0.2 * fold) * (0.45 + 0.75 * power) * (k > 2 ? 0.8 : 1)); ag.drawImage(strip[[0, 1, 2, 0, 3][k]], x, base - up, 2, up * 1.12); }
  g.save(); g.globalCompositeOperation = 'lighter'; g.globalAlpha = a; g.filter = 'blur(7px)'; g.drawImage(ac, -20, -12, W + 40, H + 24); g.filter = 'none'; g.globalAlpha = a * 0.25; g.filter = 'blur(26px)'; g.drawImage(ac, 0, 0, W, H); g.filter = 'none'; g.restore();
}
export function ridge(g, seed, y, amp, freq, c, shift = 0, bottom = H) { g.fillStyle = c; g.beginPath(); g.moveTo(0, bottom); for (let x = 0; x <= W; x += 12) g.lineTo(x, y + wob((x + shift) / 1000 * freq, seed) * amp); g.lineTo(W, bottom); g.fill(); }
export function pine(g, x, y, h, c, sway = 0, edge) { const w = h * 0.36; g.save(); g.translate(x, y); g.fillStyle = c; g.fillRect(-h * 0.02, -h * 0.2, h * 0.04, h * 0.2); for (let i = 0; i < 6; i++) { const k = i / 6, yy = -h * (0.1 + k * 0.72), ww = w * (1 - k * 0.84) * (0.92 + 0.16 * R(i, 77)), hh = h * 0.27, s = sway * k * h; g.beginPath(); g.moveTo(s * 1.25, yy - hh); g.quadraticCurveTo(ww * 0.25 + s, yy - hh * 0.35, ww * 0.5 + s, yy + h * 0.03); g.quadraticCurveTo(s, yy - h * 0.035, -ww * 0.5 + s, yy + h * 0.03); g.quadraticCurveTo(-ww * 0.25 + s, yy - hh * 0.35, s * 1.25, yy - hh); g.fill(); if (edge) { g.strokeStyle = edge; g.lineWidth = Math.max(1, h * 0.006); g.beginPath(); g.moveTo(s * 1.25, yy - hh); g.quadraticCurveTo(ww * 0.25 + s, yy - hh * 0.35, ww * 0.5 + s, yy + h * 0.03); g.stroke(); } } g.restore(); }
// a fox drawn on its own layer, then lit: darkened by the night, with coloured light from above, the side or below
const [fc, fg] = canvas(W, H);
export function lit(g, draw, { night = '#0a1a3c', dark = 0.4, top = '#7dffb0', topA = 0.45, y0 = 0, y1 = H, warm = 0, warmX = W / 2, warmY = H, warmR = 900, warmC = '#ffc27a', rim = 0 } = {}) {
  fg.setTransform(1, 0, 0, 1, 0, 0); fg.globalCompositeOperation = 'source-over'; fg.globalAlpha = 1; fg.clearRect(0, 0, W, H); fg.setTransform(g.getTransform()); draw(fg); // drawn where g would draw it, so the light stays put when the camera moves
  fg.setTransform(1, 0, 0, 1, 0, 0);
  fg.globalCompositeOperation = 'source-atop'; fg.globalAlpha = dark; fg.fillStyle = night; fg.fillRect(0, 0, W, H); fg.globalAlpha = topA; fg.fillStyle = lin(fg, y0, y1, top, top + '30', top + '00'); fg.globalCompositeOperation = 'source-atop'; fg.fillRect(0, 0, W, H);
  if (warm) { fg.globalAlpha = warm; fg.fillStyle = rad(fg, warmX, warmY, warmR, warmC, warmC + '66', warmC + '00'); fg.fillRect(0, 0, W, H); } fg.globalAlpha = 1;
  g.save(); g.setTransform(1, 0, 0, 1, 0, 0); if (rim) { g.save(); g.filter = `drop-shadow(0 ${-rim}px 0 ${top})`; g.drawImage(fc, 0, 0); g.restore(); } else g.drawImage(fc, 0, 0); g.restore();
}
export const put = (g, who, x, y, s, p, o) => { g.save(); g.translate(x, y); g.scale(s, s); fox(g, who, p, o); g.restore(); };
const round = (g, c, x, y, w, h, r) => { g.fillStyle = c; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill(); };
export { round };
const INK = '#0d0a18', RED = '#ff4d55', DEEP = '#a81f3a', CREAM = '#fff0d6', CHROME = '#dfe8f5';
const inked = (g, c, w, path) => { g.beginPath(); path(); g.closePath(); g.lineJoin = 'round'; g.lineWidth = w; g.strokeStyle = INK; g.stroke(); g.fillStyle = c; g.fill(); };
/** The car from the side, driving right. Wheels touch 0,0 and it is 4.4 long. people(g) draws who is inside */
export function carSide(g, spin, people, lamp = 1) {
  inked(g, '#3a1020', 0.06, () => { g.moveTo(-1.05, -1.02); g.lineTo(0.85, -1.02); g.lineTo(0.8, -0.6); g.lineTo(-1, -0.6); });
  g.strokeStyle = INK; g.lineCap = 'round'; g.lineWidth = 0.13; g.beginPath(); g.moveTo(0.92, -0.95); g.lineTo(0.62, -1.62); g.stroke(); if (people) { g.save(); g.beginPath(); g.rect(-3, -6, 6, 5.3); g.clip(); people(g); g.restore(); } g.strokeStyle = INK; g.lineWidth = 0.13; g.beginPath(); g.moveTo(0.92, -0.95); g.lineTo(0.62, -1.62); g.stroke(); g.strokeStyle = CHROME; g.lineWidth = 0.06; g.stroke(); g.fillStyle = '#bfefff2a'; g.beginPath(); g.moveTo(0.9, -0.98); g.lineTo(0.62, -1.6); g.lineTo(0.5, -1.55); g.lineTo(0.6, -0.98); g.fill();
  inked(g, RED, 0.07, () => { g.moveTo(-2.15, -0.42); g.quadraticCurveTo(-2.22, -0.98, -1.95, -1.04); g.lineTo(-1.1, -1.06); g.quadraticCurveTo(-0.9, -0.88, -0.6, -0.88); g.lineTo(0.55, -0.88); g.quadraticCurveTo(0.8, -0.9, 0.95, -1); g.lineTo(1.75, -0.92); g.quadraticCurveTo(2.2, -0.86, 2.2, -0.45); g.lineTo(2.16, -0.28); g.lineTo(-2.1, -0.28); });
  g.fillStyle = CREAM; g.beginPath(); g.moveTo(-2.15, -0.62); g.quadraticCurveTo(0, -0.72, 2.18, -0.6); g.lineTo(2.19, -0.44); g.quadraticCurveTo(0, -0.54, -2.16, -0.44); g.fill(); g.strokeStyle = DEEP; g.lineWidth = 0.025; g.beginPath(); g.moveTo(0.45, -0.86); g.lineTo(0.42, -0.34); g.moveTo(-0.62, -0.86); g.lineTo(-0.6, -0.34); g.stroke(); g.fillStyle = CHROME; g.fillRect(0.16, -0.78, 0.2, 0.045);
  round(g, CHROME, -2.24, -0.34, 0.5, 0.12, 0.05); round(g, CHROME, 1.8, -0.34, 0.48, 0.12, 0.05); dot(g, '#ff2038', -2.12, -0.76, 0.07, 0.1); dot(g, lamp ? '#fff6d0' : '#998', 2.12, -0.68, 0.08, 0.12);
  for (const x of [-1.38, 1.38]) { dot(g, INK, x, -0.36, 0.45); dot(g, '#1c1a2c', x, -0.36, 0.38); dot(g, CHROME, x, -0.36, 0.22); dot(g, '#7c86a0', x, -0.36, 0.16); g.save(); g.translate(x, -0.36); g.rotate(spin); g.strokeStyle = CHROME; g.lineWidth = 0.05; for (let i = 0; i < 5; i++) { g.rotate(T / 5); g.beginPath(); g.moveTo(0, 0); g.lineTo(0, 0.19); g.stroke(); } g.restore(); dot(g, RED, x, -0.36, 0.05); }
}
/** The car from the front. It is 3 wide and stands on 0,0 */
export function carFront(g, behind, inside, { lamp = 1, wheel = 0 } = {}) {
  behind?.(g); inked(g, '#4a1526', 0.06, () => { g.moveTo(-1.18, -1.3); g.lineTo(1.18, -1.3); g.lineTo(1.25, -0.9); g.lineTo(-1.25, -0.9); }); inside?.(g);
  g.save(); g.fillStyle = lin(g, -1.95, -1.1, '#c8f6ff30', '#c8f6ff0a'); g.beginPath(); g.moveTo(-1.02, -1.95); g.lineTo(1.02, -1.95); g.lineTo(1.24, -1.14); g.lineTo(-1.24, -1.14); g.fill(); g.fillStyle = '#ffffff1c'; g.beginPath(); g.moveTo(-0.6, -1.95); g.lineTo(-0.2, -1.95); g.lineTo(-0.72, -1.14); g.lineTo(-1.1, -1.14); g.fill(); g.lineJoin = 'round'; for (const [c, w] of [[INK, 0.13], [CHROME, 0.065]]) { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); g.moveTo(-1.26, -1.12); g.lineTo(-1.03, -1.95); g.lineTo(1.03, -1.95); g.lineTo(1.26, -1.12); g.stroke(); } g.restore();
  for (const s of [-1, 1]) { inked(g, INK, 0.02, () => g.roundRect(s * 1.2 - 0.2, -0.36, 0.4, 0.4, 0.08)); inked(g, RED, 0.06, () => g.ellipse(s * 1.44, -1.22, 0.14, 0.1, 0, 0, T)); }
  inked(g, RED, 0.07, () => { g.moveTo(-1.3, -1.14); g.quadraticCurveTo(0, -1.3, 1.3, -1.14); g.quadraticCurveTo(1.55, -0.95, 1.52, -0.6); g.lineTo(1.48, -0.22); g.lineTo(-1.48, -0.22); g.lineTo(-1.52, -0.6); g.quadraticCurveTo(-1.55, -0.95, -1.3, -1.14); });
  g.fillStyle = '#ff7f7c'; g.beginPath(); g.moveTo(-1.16, -1.1); g.quadraticCurveTo(0, -1.24, 1.16, -1.1); g.quadraticCurveTo(0, -1.12, -1.16, -1.04); g.fill(); g.fillStyle = CREAM; g.beginPath(); g.moveTo(-0.2, -1.2); g.lineTo(0.2, -1.2); g.lineTo(0.26, -0.72); g.lineTo(-0.26, -0.72); g.fill();
  inked(g, '#1a1426', 0.05, () => g.roundRect(-0.72, -0.72, 1.44, 0.34, 0.1)); g.strokeStyle = CHROME; g.lineWidth = 0.03; for (let i = 0; i < 9; i++) { g.beginPath(); g.moveTo(-0.62 + i * 0.155, -0.68); g.lineTo(-0.62 + i * 0.155, -0.42); g.stroke(); }
  for (const s of [-1, 1]) { dot(g, INK, s * 1.08, -0.68, 0.27); dot(g, CHROME, s * 1.08, -0.68, 0.235); dot(g, lamp ? '#fffbe6' : '#8d93a8', s * 1.08, -0.68, 0.19); }
  inked(g, CHROME, 0.05, () => g.roundRect(-1.55, -0.33, 3.1, 0.17, 0.08)); round(g, '#ffe9a8', -0.36, -0.31, 0.72, 0.2, 0.03); g.fillStyle = INK; g.font = '700 0.13px G'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('0FF GR1D', 0, -0.205);
}
export const beams = (g, x, y, s, a = 1) => { for (const k of [-1, 1]) { glow(g, x + k * s * 1.08, y - s * 0.68, s * 1.3, '#ffe2a6', a); glow(g, x + k * s * 1.08, y - s * 0.68, s * 0.42, '#ffffff', a); } };
const [nc, ng] = canvas(512, 512); { const d = ng.createImageData(512, 512); for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (R(i / 4, 9) - 0.5) * 150; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; } ng.putImageData(d, 0, 0); }
export function finish(g, f, vig = 0.5) { g.save(); g.fillStyle = rad(g, W / 2, H * 0.48, W * 0.66, '#00000000', '#00000000', `rgba(2,3,14,${vig})`); g.fillRect(0, 0, W, H); g.globalCompositeOperation = 'overlay'; g.globalAlpha = 0.085; const x = -R(f, 1) * 512 | 0, y = -R(f, 2) * 512 | 0; for (let i = x; i < W; i += 512) for (let j = y; j < H; j += 512) g.drawImage(nc, i, j); g.restore(); }
export const cam = (g, x, y, z, rot = 0, sx = 0, sy = 0) => { g.translate(W / 2 + sx, H / 2 + sy); g.rotate(rot); g.scale(z, z); g.translate(-x, -y); };
