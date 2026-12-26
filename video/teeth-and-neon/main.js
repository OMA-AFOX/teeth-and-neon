// Teeth & Neon, the music video. draw(t) paints any moment of it, so a frame always comes out the same.
// This is the 30-second cut: bars 30 to 48 of the song, in one piece. One bar is 1.65534 seconds, and shots start on bar lines.
import { W, H, finish } from '../no-signal/kit.js';
import { BAR, OFF } from './tools.js';
import * as F from './film.js';
export const FROM = 30 * BAR + OFF, CUT30 = [[0, F.shotUnder], [2, F.shotStreet], [4, F.shotTitle], [6, F.shotGate], [8, F.shotPair], [9, F.shotOver], [10, F.shotDrop], [11, F.shotJaws], [12, F.shotFlash], [13, F.shotHens], [14, (g, t, L, f) => F.shotDrop(g, t, L, f, { dance: 'chorus', order: ['kit', 'juno', 'ash', 'vex'], z: [1.0, 1.16], rot: 0.02 })], [15, F.shotLight]];
const END = 18 * BAR, SHOTS = CUT30.map(([b, s]) => [b * BAR, s]), g = document.getElementById('c').getContext('2d');
export function draw(f) { const i = SHOTS.findLastIndex(([a]) => f >= a - 1e-6), [a, shot] = SHOTS[i], L = (SHOTS[i + 1]?.[0] ?? END) - a; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.filter = 'none'; g.clearRect(0, 0, W, H); g.save(); shot(g, f - a, L, FROM + f); g.restore(); finish(g, Math.round(f * 30), 0.42); }
await Promise.all(['900 40px U', '800 40px U', '700 40px U', '600 40px U', '700 40px G'].map((x) => document.fonts.load(x)));
window.film = { draw, END, FROM, SHOTS: SHOTS.map((s) => s[0]), jpeg: (f) => { draw(f); return document.getElementById('c').toDataURL('image/jpeg', 0.94); }, small: (f) => { draw(f); const c = document.createElement('canvas'); c.width = 480; c.height = 270; const q = c.getContext('2d'); q.imageSmoothingQuality = 'high'; q.drawImage(document.getElementById('c'), 0, 0, 480, 270); return c.toDataURL('image/jpeg', 0.85); } };
