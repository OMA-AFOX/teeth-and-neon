// The picture that stands for the video. cover(w, h, { play }) draws it at any shape; play adds the round button and the MUSIC VIDEO tag for the card on the experiments page.
import { W, H, T, lin, rad, glow, dot, round, lit, carFront, beams, cam, finish } from './kit.js';
import { bigSky, road, crew } from './film.js';
const INK = '#0d0a18', F = 51.95; // a moment when every ear is up
export function cover(w, h, { play = true, f = F } = {}) {
  const film = document.getElementById('c'), g = film.getContext('2d'), out = document.createElement('canvas'); out.width = w; out.height = h; const o = out.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.clearRect(0, 0, W, H); g.save(); road(g, f, 5, 640, 1.25, 1.2); const s = 258, x = W / 2, y = 1062, c = crew(f, { up: 1, open: { vex: 0.7, ash: 0.75, juno: 1, kit: 0.9 }, mood: { juno: 'soft', ash: 'soft', kit: 'joy' } });
  lit(g, (k) => { k.translate(x, y); k.scale(s, s); carFront(k, c.behind, c.inside); }, { night: '#062038', dark: 0.04, top: '#7dffb0', topA: 0.3, y0: 150, y1: 760, rim: 6 }); beams(g, x, y, s, 0.55); g.restore(); finish(g, 1);
  const k = Math.max(w / W, h / H); o.drawImage(film, (w - W * k) / 2, h - H * k, W * k, H * k); const u = h / 800;
  o.textAlign = 'center'; o.textBaseline = 'middle'; o.lineJoin = 'round'; o.fillStyle = lin(o, 0, 300 * u, '#030a1ccc', '#030a1c00'); o.fillRect(0, 0, w, 300 * u); o.font = `900 ${134 * u}px U`; o.strokeStyle = INK; o.lineWidth = 30 * u; o.strokeText('NO SIGNAL', w / 2, 100 * u); o.fillStyle = lin(o, 45 * u, 160 * u, '#ffffff', '#b8ffd2'); o.fillText('NO SIGNAL', w / 2, 100 * u);
  if (play) { const px = w / 2, py = 590 * u, r = 84 * u; o.save(); o.shadowColor = '#000b'; o.shadowBlur = 40 * u; dot(o, '#fff', px, py, r); o.restore(); o.fillStyle = '#e0123c'; o.beginPath(); o.moveTo(px - 28 * u, py - 46 * u); o.lineTo(px + 50 * u, py); o.lineTo(px - 28 * u, py + 46 * u); o.closePath(); o.strokeStyle = '#e0123c'; o.lineWidth = 10 * u; o.stroke(); o.fill();
    o.font = `900 ${50 * u}px U`; const tw = o.measureText('MUSIC VIDEO').width + 70 * u; round(o, INK, w / 2 - tw / 2 - 7 * u, 700 * u - 7 * u, tw + 14 * u, 98 * u - 14 * u + 14 * u, 20 * u); round(o, '#ff2f92', w / 2 - tw / 2, 700 * u, tw, 84 * u, 15 * u); o.fillStyle = '#fff'; o.fillText('MUSIC VIDEO', w / 2, 745 * u); }
  return out.toDataURL('image/jpeg', 0.88);
}
