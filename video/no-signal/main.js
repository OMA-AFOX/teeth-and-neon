// No Signal, the music video. draw(t) paints any moment of it, so a frame always comes out the same.
// ?cut=30 is the first 30-second cut. Shot starts are in bars: one bar is 1.37945 seconds, and the full film runs with the song from its first moment.
import { W, H, finish } from './kit.js';
import { BAR, SHORT, setEdit, shotPhone, shotBridge, shotSink, shotDrive, shotBars, shotJump, shotFront, closeUp, streaks, shotLake, shotFaces, shotSky, clearing } from './film.js';
import * as F from './full.js';
import { cover } from './cover.js';
import { lerp, cam, out } from './kit.js';
const juno = (g, t, L, f) => { closeUp(g, 'juno', t, f, L, { scale: 640, y: 40, zoom: [1, 1.1] }); streaks(g, f, 14, 0.3); };
const ash = (g, t, L, f) => closeUp(g, 'ash', t, f, L, { dance: 'chorus', scale: 470, y: -30, zoom: [1.0, 1.16], c: '#bfe3ff' });
const CUT30 = [[0, shotPhone], [1, shotBridge], [2, shotSink], [4, shotDrive], [6, shotBars], [8, shotJump], [10, shotFront], [11, juno], [12, shotLake], [14, shotFaces], [16, shotSky]];
export const FULL = [
  // intro
  [0, F.shotCity], [3, F.shotKerb], [6, shotPhone],
  // verse one, Juno
  [8, shotBridge], [10, shotSink], [12, F.shotRibbon], [14, shotDrive], [16, F.shotMap], [18, F.shotCrack], [20, F.shotSigns], [22, F.shotBoots],
  // higher, higher: Ash
  [24, ash], [26, F.shotClimb], [28, shotDrive], [30, shotBars],
  // chorus one: the lights
  [32, shotJump], [34, shotFront], [35, juno], [36, shotLake], [38, (g, t, L, f) => shotFaces(g, t, L, f, { pair: 1 })], [40, F.shotLakeDrive], [42, F.shotCalls], [44, (g, t, L, f) => { g.save(); cam(g, W / 2 - lerp(-190, 190, t / L), 640, 1.3); clearing(g, t, f, { dance: 'hard' }); g.restore(); }], [46, (g, t, L, f) => F.shotRibbon(g, t, L, f, { aurora: 1 })],
  // Kit
  [48, F.shotOff], [50, F.shotPoster], [52, F.shotTank], [53, F.shotWeather], [54, F.shotLost],
  // Vex
  [56, F.shotTowers], [58, F.shotPines], [60, F.shotPost], [62, F.shotTape],
  // higher again, and over the edge
  [64, (g, t, L, f) => F.shotClimb(g, t, L, f, { moon: 1, steep: 0.44 })], [66, shotFront], [68, F.shotAshMoon], [70, F.shotLeap],
  // chorus two: a road in the sky
  [72, F.shotSkyRoad], [74, F.shotSkyFront], [75, F.shotSkyJuno], [76, F.shotMoonDance], [78, F.shotOnlyUs], [80, F.shotQuick], [82, F.shotDishes], [84, F.shotSkyFront], [86, F.shotPlanet],
  // drift
  [88, F.shotDrift], [92, F.shotStars], [96, F.shotFall], [100, F.shotCamp],
  // last chorus: till morning
  [104, F.shotBonfire(0)], [106, F.shotWarmJuno], [107, F.shotWarmBoys], [108, (g, t, L, f) => F.shotLakeDrive(g, t, L, f, { dawn: 0.3 })], [110, F.shotWarmPair], [112, F.shotSun], [114, F.shotQuiet], [116, F.shotBonfire((k) => lerp(0.75, 1, k), [1, 1.14], 'jump', 'joy')], [118, F.shotAll],
  // outro
  [120, (g, t, L, f) => F.shotRibbon(g, t, L, f, { dawn: 1 })], [123, F.shotBank], [127, F.shotEnd]];
const short = new URLSearchParams(location.search).get('cut') === '30', END = short ? 29.5 : 181.04, SHOTS = (short ? CUT30 : FULL).map(([b, s]) => [b * BAR, s]); if (short) setEdit(SHORT);
const g = document.getElementById('c').getContext('2d');
export function draw(f) { const i = SHOTS.findLastIndex(([a]) => f >= a - 1e-6), [a, shot] = SHOTS[i], L = (SHOTS[i + 1]?.[0] ?? END) - a; g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.filter = 'none'; g.clearRect(0, 0, W, H); g.save(); shot(g, f - a, L, f); g.restore(); g.letterSpacing = '0px'; finish(g, Math.round(f * 30)); }
await Promise.all(['900 40px U', '800 40px U', '700 40px U', '600 40px U', '300 40px G', '500 40px G', '700 40px G', '800 40px G'].map((x) => document.fonts.load(x)));
window.film = { draw, cover, END, SHOTS: SHOTS.map((s) => s[0]), jpeg: (f) => { draw(f); return document.getElementById('c').toDataURL('image/jpeg', 0.94); } };
