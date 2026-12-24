"""The band and the mixing desk. Every drum, synth and guitar here is made from maths; there are no samples."""
import ctypes, os, re, json, subprocess, sys, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
import singer as S, human as H_
SING = H_.render
SR = 44100; HERE = os.path.dirname(os.path.abspath(__file__)); L = ctypes.CDLL(HERE + '/dsp.so'); P = ctypes.POINTER(ctypes.c_double); D = ctypes.c_double; I = ctypes.c_long
L.svf.argtypes = [P, P, D, ctypes.c_int, I]; L.comp.argtypes = [P, P, D, D, D, D, D, I]; L.limit.argtypes = [P, P, D, D, I]; L.string_.argtypes = [P, I, D, D, D, P, I]; L.verb.argtypes = [P, P, D, D, I]
ptr = lambda a: a.ctypes.data_as(P); hz = lambda m: 440 * 2 ** ((m - 69) / 12); db = lambda x: 10 ** (x / 20)
def rng(*k): return np.random.default_rng(abs(hash(k)) % 2 ** 32 if not any(isinstance(x, str) for x in k) else sum(ord(c) * 7 ** i for i, c in enumerate(str(k))) % 2 ** 32)
def filt(x, lo=None, hi=None, order=2):
    if lo: x = sosfilt(butter(order, lo, 'high', fs=SR, output='sos'), x, axis=0)
    if hi: x = sosfilt(butter(order, min(hi, 21000), 'low', fs=SR, output='sos'), x, axis=0)
    return x
def svf(x, fc, q=.7, mode=0):
    x = np.ascontiguousarray(x, 'f8').copy(); fc = np.ascontiguousarray(np.broadcast_to(fc, x.shape[:1]), 'f8')
    if x.ndim == 1: L.svf(ptr(x), ptr(fc), q, mode, len(x)); return x
    out = []
    for c in range(2): y = np.ascontiguousarray(x[:, c]).copy(); L.svf(ptr(y), ptr(fc), q, mode, len(y)); out.append(y)
    return np.stack(out, 1)
def comp(x, thr=-18, ratio=3, att=.005, rel=.12, knee=4):
    l, r = np.ascontiguousarray(x[:, 0]).copy(), np.ascontiguousarray(x[:, 1]).copy(); L.comp(ptr(l), ptr(r), thr, ratio, att, rel, knee, len(l)); return np.stack([l, r], 1)
def limit(x, c=.89, rel=.08):
    l, r = np.ascontiguousarray(x[:, 0]).copy(), np.ascontiguousarray(x[:, 1]).copy(); L.limit(ptr(l), ptr(r), c, rel, len(l)); return np.stack([l, r], 1)
def verb(x, secs=1.8, damp=.45, pre=.02):
    n = int(pre * SR); y = np.pad(x, ((n, 0), (0, 0)))[: len(x)]; l, r = np.ascontiguousarray(y[:, 0]).copy(), np.ascontiguousarray(y[:, 1]).copy(); L.verb(ptr(l), ptr(r), secs, damp, len(l)); return np.stack([l, r], 1)
def shelf(x, f, g): return x + (g - 1) * filt(x, f, None, 1)
TAB = {}
def table(kind, H):
    k = (kind, H)
    if k not in TAB:
        ph = np.arange(4096) / 4096 * 6.283185; y = np.zeros(4096)
        for h in range(1, H + 1):
            s = np.sinc(h / (H + 1)) if H > 3 else 1
            if kind == 'saw': y += s * np.sin(h * ph) / h * .64
            elif kind == 'sq' and h % 2: y += s * np.sin(h * ph) / h * 1.1
            elif kind == 'pulse': y += s * np.sin(h * ph) / h * (1 - np.cos(h * 1.6)) * .5
            elif kind == 'tri' and h % 2: y += np.sin(h * ph) / h ** 2 * (1 if h % 4 == 1 else -1) * .81
            elif kind == 'sin' and h == 1: y += np.sin(ph)
        TAB[k] = np.append(y, y[0])
    return TAB[k]
def osc(kind, f, n, ph0=0.0):
    f = np.broadcast_to(np.asarray(f, 'f8'), (n,)); H = max(1, int(17000 / f.max())); H = int(2 ** (np.floor(np.log2(H) * 3) / 3)); T = table(kind, max(1, H)); p = (np.cumsum(f) / SR + ph0) % 1 * 4096; i = p.astype(int); r = p - i; return T[i] * (1 - r) + T[np.minimum(i + 1, 4096)] * r
def adsr(n, a=.005, d=.1, s=.7, r=.05):
    t = np.arange(n) / SR; e = np.minimum(1, t / a) * (s + (1 - s) * np.exp(-np.maximum(0, t - a) / d)); return e * np.clip((n / SR - t) / r, 0, 1)
CACHE = {}
def cached(f):
    def g(*a):
        k = (f.__name__,) + tuple(round(x, 3) if isinstance(x, float) else x for x in a)
        if k not in CACHE: CACHE[k] = f(*a).astype('f4')
        return CACHE[k]
    return g
def wide(f, m, n, det, voices=7, kind='saw', seed=0):
    r = rng(int(m), seed); out = np.zeros((n, 2))
    for i in range(voices):
        x = (i / (voices - 1) * 2 - 1) if voices > 1 else 0; y = osc(kind, hz(m + x * det), n, r.random()); p = (x if i % 2 else -x) * .85; out[:, 0] += y * np.sqrt((1 - p) / 2); out[:, 1] += y * np.sqrt((1 + p) / 2)
    return out / np.sqrt(voices)
# ---- instruments: each takes a midi note and a length in seconds
@cached
def saw(m, d): n = int(SR * (d + .12)); y = wide(None, m, n, .16); t = np.arange(n) / SR; return svf(y, 900 + 9000 * np.exp(-t * 5) + 3500, .8) * adsr(n, .004, .25, .75, .1)[:, None]
@cached
def pad(m, d): n = int(SR * (d + .5)); y = wide(None, m, n, .11, 5, 'saw', 3); return svf(y, 1100 + 500 * np.sin(np.arange(n) / SR * 1.1), .7) * adsr(n, .18, .5, .85, .5)[:, None]
@cached
def pluck(m, d): n = int(SR * min(.9, d + .45)); t = np.arange(n) / SR; y = wide(None, m, n, .07, 3, 'saw', 5) + osc('sq', hz(m), n)[:, None] * .3; return svf(y, 300 + 8500 * np.exp(-t * 17), 1.3) * (np.exp(-t * 6) * np.minimum(1, t / .002) * np.clip((n / SR - t) / .05, 0, 1))[:, None]
@cached
def lead(m, d): n = int(SR * (d + .07)); t = np.arange(n) / SR; v = 1 + .006 * np.sin(34 * t) * np.clip((t - .18) / .2, 0, 1); f = hz(m) * v * (1 - .04 * np.exp(-t * 60)); y = osc('saw', f, n) + .7 * osc('sq', f * 1.004, n) + .5 * osc('saw', f * .5, n); y = np.tanh(y * 1.3); return svf(y, 2600 + 5000 * np.exp(-t * 7), 1.1) * adsr(n, .004, .2, .8, .06)
@cached
def scream(m, d): n = int(SR * (d + .06)); t = np.arange(n) / SR; f = hz(m) * (1 + .3 * np.exp(-t * 45)); y = np.tanh(3.5 * svf(osc('saw', f, n) + osc('saw', f * 1.01, n), 700 + 2600 * (.5 + .5 * np.sin(6.2832 * 6 * t - 1.5)) + 1500 * np.exp(-t * 9), 3)); return filt(y, 200) * adsr(n, .003, .2, .85, .05)
@cached
def brass(m, d): n = int(SR * (d + .1)); t = np.arange(n) / SR; y = wide(None, m, n, .09, 5, 'saw', 9) + .5 * wide(None, m - 12, n, .05, 3, 'saw', 2); return np.tanh(svf(y, 500 + 5200 * np.minimum(1, t / .035) * np.exp(-t * 2.2), .9) * 1.6) * adsr(n, .008, .3, .7, .08)[:, None]
@cached
def bell(m, d): n = int(SR * 1.5); t = np.arange(n) / SR; f = hz(m); return np.sin(6.2832 * f * t + 2.4 * np.exp(-t * 5) * np.sin(6.2832 * 3.5 * f * t)) * np.exp(-t * 3.4) * np.minimum(1, t / .002) * np.clip((1.5 - t) / .1, 0, 1)
@cached
def ep(m, d): n = int(SR * (min(d, 2.5) + .3)); t = np.arange(n) / SR; f = hz(m); y = np.sin(6.2832 * f * t + 1.1 * np.exp(-t * 3) * np.sin(6.2832 * f * t) + .35 * np.exp(-t * 12) * np.sin(6.2832 * 14 * f * t)) * np.exp(-t * 1.3) * np.minimum(1, t / .003) * np.clip((n / SR - t) / .2, 0, 1); a = .5 + .22 * np.sin(6.2832 * 4.2 * t); return np.stack([y * a, y * (1 - a)], 1) * 1.6
@cached
def piano(m, d):
    f = hz(m); n = int(SR * (min(d, 3) + .4)); t = np.arange(n) / SR; y = 0
    for k in range(1, 15):
        fk = f * k * np.sqrt(1 + .0004 * k * k)
        if fk < 14000: y = y + (np.sin(6.2832 * fk * t + k) + .6 * np.sin(6.2832 * fk * 1.0007 * t + 2 * k)) / k ** (1.1 + (m < 50) * .1) * (.6 * np.exp(-t * (1.6 + k * .8 + m * .01)) + .4 * np.exp(-t * (.5 + k * .22)))
    h = filt(rng(int(m)).normal(0, 1, n), 300, 3500) * np.exp(-t * 90) * .25; return (y * .45 + h) * np.clip((n / SR - t) / .18, 0, 1) * np.minimum(1, t / .0015)
@cached
def organ(m, d): n = int(SR * (d + .04)); t = np.arange(n) / SR; y = sum(a * np.sin(6.2832 * k * hz(m) * t) for k, a in ((1, 1), (2, .5), (3, .35), (4, .15))); return np.tanh(y * .8) * adsr(n, .003, .12, .75, .03) * .8
@cached
def zither(m, d): # a silk-string zither, bent into the note
    n = int(SR * 1.3); f = hz(m); r = rng(int(m), 4); p = filt(r.uniform(-1, 1, int(SR / f)), None, 7000, 1); y = np.zeros(n); L.string_(ptr(y), n, f, .9955, .72, ptr(np.ascontiguousarray(p)), len(p)); t = np.arange(n) / SR; w = np.clip(t - .02 * np.exp(-t * 22) * .25, 0, None) * SR; y = np.interp(w, np.arange(n), y); return filt(y, 150) * np.clip((1.3 - t) / .2, 0, 1) / (np.abs(y).max() + 1e-6)
def strings(ms, d, mute, seed): # several strings through one overloaded amp
    n = int(SR * (d + .1)); y = np.zeros(n)
    for j, m in enumerate(ms):
        f = hz(m + rng(seed, j).normal(0, .04)); r = rng(seed, int(m), j); p = filt(r.uniform(-1, 1, int(SR / f)), None, 5000, 1); z = np.zeros(n); L.string_(ptr(z), n, f, .93 if mute else .9975, .45 if mute else .75, ptr(np.ascontiguousarray(p)), len(p)); y += np.roll(z, int(j * .004 * SR)) * (1 if j < 2 else .8)
    t = np.arange(n) / SR; y = filt(y, 100); y = np.tanh(y * 14) * .6 + np.tanh(y * 4) * .4; y = filt(y, 90, 4600, 4); y = y + .9 * svf(y, 2100, 1.1, 1); return y * np.clip((n / SR - t) / .06, 0, 1) * (np.exp(-t * 7) if mute else 1)
@cached
def guitar(m, d): a = (m, m + 7, m + 12); return np.stack([strings(a, d, 0, 1), strings(a, d, 0, 2)], 1) * .7
@cached
def chug(m, d): a = (m, m + 7); return np.stack([strings(a, min(d, .4), 1, 3), strings(a, min(d, .4), 1, 4)], 1) * .9
@cached
def solo(m, d): n = int(SR * (d + .1)); y = strings((m,), d + .1, 0, 7); y = y[:n]; t = np.arange(n) / SR; w = np.arange(n) + 11 * np.sin(6.2832 * 5.5 * t) * np.clip((t - .2) / .2, 0, 1); return np.interp(w, np.arange(n), y) * .9
@cached
def clean(m, d): # a clean electric guitar with chorus on it
    n = int(SR * (min(d, 2) + .5)); f = hz(m); r = rng(int(m), 11); p = filt(r.uniform(-1, 1, int(SR / f)), None, 5500, 1); y = np.zeros(n); L.string_(ptr(y), n, f, .997, .66, ptr(np.ascontiguousarray(p)), len(p)); y = filt(y, 110); t = np.arange(n) / SR; y *= np.clip((n / SR - t) / .15, 0, 1) / (np.abs(y).max() + 1e-6); x = np.arange(n); return np.stack([y + .7 * np.interp(x - 500 - 60 * np.sin(5 * t), x, y), y + .7 * np.interp(x - 640 - 60 * np.sin(5.6 * t + 2), x, y)], 1) * .6
@cached
def chip(m, d): n = int(SR * (d + .02)); t = np.arange(n) / SR; return osc('pulse', hz(m) * (1 + .004 * np.sign(np.sin(6.2832 * 6 * t)) * (t > .15)), n) * adsr(n, .001, .15, .6, .02)
@cached
def choir(m, d): # aah
    n = int(SR * (d + .5)); y = wide(None, m, n, .1, 5, 'saw', 13); o = 0
    for f, a, q in ((720, 1, 6), (1150, .7, 8), (2700, .35, 9)): o = o + a * svf(y, f, q, 1)
    return o * adsr(n, .12, .4, .9, .45)[:, None] * 1.4
# ---- bass
@cached
def b808(m, d, glide): n = int(SR * (d + .06)); t = np.arange(n) / SR; f = hz(m + glide * np.clip((t - d * .55) / (d * .25 + .01), 0, 1)) * (1 + 1.6 * np.exp(-t * 55)); y = np.sin(6.2832 * np.cumsum(f) / SR); y = np.tanh(y * 2.6 * np.exp(-t * .55)) + .25 * np.tanh(6 * y) * np.exp(-t * 2); return filt(y, None, 3200, 1) * np.minimum(1, t / .002) * np.clip((n / SR - t) / .05, 0, 1) * np.exp(-t * .5) * .8
@cached
def sub(m, d): n = int(SR * (d + .04)); return (osc('sin', hz(m), n) + .35 * osc('tri', hz(m) * 2, n)) * adsr(n, .006, .3, .85, .04)
@cached
def reese(m, d): n = int(SR * (d + .05)); t = np.arange(n) / SR; y = osc('saw', hz(m + .13), n) + osc('saw', hz(m - .13), n, .4) + osc('saw', hz(m + 12.07), n, .2) * .5; y = np.tanh(svf(y, 420 + 520 * (.5 + .5 * np.sin(6.2832 * .9 * t)), 1.2) * 1.6); return (y * .8 + osc('sin', hz(m), n) * .6) * adsr(n, .005, .3, .9, .04)
@cached
def growl(m, d): n = int(SR * (d + .04)); t = np.arange(n) / SR; y = osc('saw', hz(m) * (1 + .5 * np.exp(-t * 40)), n) + osc('sq', hz(m) * 1.005, n) * .7; w = 350 + 2600 * np.abs(np.sin(3.1416 * t / max(.12, d) * (2 if d > .3 else 1))) ** 1.5; y = np.tanh(svf(y, w, 3.2) * 3); return (y * .62 + .7 * osc('sin', hz(m), n)) * adsr(n, .003, .3, .9, .03)
@cached
def slap(m, d): n = int(SR * (min(d, .5) + .08)); t = np.arange(n) / SR; y = osc('saw', hz(m), n) + .5 * osc('sq', hz(m), n); y = svf(y, 250 + 4200 * np.exp(-t * 24), 1.6); return (np.tanh(y * 1.4) * .6 + osc('sin', hz(m), n) * .65) * np.exp(-t * 3) * np.minimum(1, t / .002) * np.clip((n / SR - t) / .04, 0, 1)
@cached
def grit(m, d): # a picked bass guitar with the drive up
    n = int(SR * (d + .06)); f = hz(m); r = rng(int(m), 21); p = filt(r.uniform(-1, 1, int(SR / f)), None, 3500, 1); y = np.zeros(n); L.string_(ptr(y), n, f, .996, .5, ptr(np.ascontiguousarray(p)), len(p)); y /= np.abs(y).max() + 1e-6; return (filt(np.tanh(y * 5), 60, 3000) * .55 + osc('sin', f, n) * .6) * adsr(n, .003, .5, .8, .05)
# ---- drums
@cached
def drum(k):
    ln = {'crash': 2.2, 'boom': 2.2, 'ride': .7, 'ohat': .34, 'snare': .32, 'rock': .5, 'kick': .42, 'hard': .4, 'soft': .4, 'tom': .5, 'low': .6}.get(k, .22); n = int(SR * ln); t = np.arange(n) / SR; N = rng(k).normal(0, 1, n); s = lambda f: np.sin(6.2832 * np.cumsum(np.broadcast_to(f, (n,))) / SR); fin = np.clip((ln - t) / .02, 0, 1)
    y = {'kick': lambda: np.tanh(1.9 * s(47 + 190 * np.exp(-t * 42)) * np.exp(-t * 8.5)) + filt(N, 2500, 9000) * np.exp(-t * 260) * .5,
      'hard': lambda: np.tanh(4.5 * s(50 + 260 * np.exp(-t * 48)) * np.exp(-t * 9)) * .9 + filt(N, 1500, 7000) * np.exp(-t * 170) * .7,
      'soft': lambda: s(46 + 90 * np.exp(-t * 34)) * np.exp(-t * 9) * .95 + filt(N, 1500, 4000) * np.exp(-t * 300) * .15,
      'snare': lambda: np.tanh(1.5 * (filt(N, 1300, 11000) * np.exp(-t * 19) * .75 + s(185 + 90 * np.exp(-t * 60)) * np.exp(-t * 24) * .9)),
      'rock': lambda: np.tanh(1.7 * (filt(N, 700, 9500) * (np.exp(-t * 14) * .6 + np.exp(-t * 60) * .5) + s(176 + 60 * np.exp(-t * 40)) * np.exp(-t * 15) * .95)),
      'clap': lambda: filt(N, 900, 7500) * (sum(np.exp(-np.clip(t - q, 0, 9) * 180) * (t >= q) for q in (0, .011, .021)) * .5 + np.exp(-np.clip(t - .03, 0, 9) * 22) * (t >= .03) * .8),
      'hat': lambda: filt(N, 7500) * np.exp(-t * 75) * .7, 'ohat': lambda: filt(N, 6800) * np.exp(-t * 11) * .55, 'ride': lambda: filt(N, 6000) * np.exp(-t * 6) * .25 + sum(np.sin(6.2832 * f * t) for f in (3890, 5210, 6735)) * np.exp(-t * 9) * .05,
      'shaker': lambda: filt(N, 5500, 13000) * np.exp(-((t - .025) / .02) ** 2) * .5, 'snap': lambda: filt(N, 1500, 4200) * (np.exp(-t * 60) + .7 * np.exp(-((t - .012) / .003) ** 2)), 'rim': lambda: (s(1720) + .6 * s(890)) * np.exp(-t * 85) + filt(N, 2000) * np.exp(-t * 200) * .3,
      'tom': lambda: np.tanh(1.5 * s(92 + 70 * np.exp(-t * 22)) * np.exp(-t * 7)) + filt(N, 300, 2500) * np.exp(-t * 60) * .25, 'low': lambda: np.tanh(1.5 * s(66 + 50 * np.exp(-t * 20)) * np.exp(-t * 6)) + filt(N, 200, 1500) * np.exp(-t * 50) * .25, 'block': lambda: s(1050) * np.exp(-t * 60), 'conga': lambda: s(230 + 60 * np.exp(-t * 60)) * np.exp(-t * 18) + filt(N, 900, 4000) * np.exp(-t * 130) * .3, 'cow': lambda: np.tanh(2 * (np.sin(6.2832 * 540 * t) + np.sin(6.2832 * 800 * t))) * np.exp(-t * 17) * .5,
      'crash': lambda: filt(N, 3200) * np.exp(-t * 2.6) * .5, 'boom': lambda: np.tanh(2 * s(38 + 70 * np.exp(-t * 7)) * np.exp(-t * 2.4)) + filt(N, None, 900) * np.exp(-t * 5) * .8}[k](); return y * fin
DV = dict(kick=.92, hard=.88, soft=.85, snare=.5, rock=.6, clap=.42, hat=.17, ohat=.17, ride=.2, shaker=.2, snap=.4, rim=.25, tom=.55, low=.6, block=.16, conga=.32, cow=.15, crash=.26, boom=.8); DP = dict(hat=.18, ohat=-.25, ride=.35, shaker=-.4, snap=.1, rim=-.3, tom=.3, low=-.3, block=.5, conga=-.35, cow=.4, crash=.1)
VOICES = {k: globals()[k] for k in 'saw pad pluck lead scream brass bell ep piano organ zither guitar chug solo clean chip choir sub reese growl slap grit'.split()}
IV = dict(saw=.2, pad=.16, pluck=.3, lead=.24, scream=.17, brass=.22, bell=.17, ep=.24, piano=.3, organ=.15, zither=.34, guitar=.42, chug=.5, solo=.3, clean=.3, chip=.13, choir=.2, b808=.75, sub=.5, reese=.42, growl=.46, slap=.52, grit=.5)
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11); Q = {'': (0, 4, 7), 'm': (0, 3, 7), '5': (0, 7), '7': (0, 4, 7, 10), 'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), 'sus4': (0, 5, 7), 'sus2': (0, 2, 7), 'add9': (0, 4, 7, 14), 'm9': (0, 3, 7, 10, 14), 'dim': (0, 3, 6), '6': (0, 4, 7, 9)}
def chord(s): m = re.match(r'([A-G][#b]?)(.*)', s); r = m[1]; return (PC[r[0]] + (1 if '#' in r else -1 if 'b' in r else 0)) % 12, Q[m[2]]
SCALES = dict(minor=(0, 2, 3, 5, 7, 8, 10), major=(0, 2, 4, 5, 7, 9, 11))
def degree(tok, scale): # 1 to 7, ' for an octave up, , for one down, # and b to bend it
    m = re.match(r"([#b]?)(\d)([',]*)$", tok); assert m, tok; return SCALES[scale][int(m[2]) - 1] + (1 if m[1] == '#' else -1 if m[1] == 'b' else 0) + 12 * (m[3].count("'") - m[3].count(','))
def hits(pat): # [(step, length, letter)]
    out = []
    for i, c in enumerate(pat):
        if c == '-' and out and out[-1][0] + out[-1][1] == i: out[-1][1] += 1
        elif c not in '.-': out.append([i, 1, c])
    return out
# ---- who is singing. voice, speed for rapping, speed for singing, octave, key centre for rapping (Hz)
CAST = dict(vex=dict(voice='am_fenrir', rap=1.12, sing=.82, oct=-12, base=92, keep=.8), kit=dict(voice='am_puck', rap=1.18, sing=.82, oct=-12, base=138, keep=.9), ash=dict(voice='am_michael', rap=1.1, sing=.8, oct=-12, base=118, keep=.85), juno=dict(voice='af_heart', rap=1.1, sing=.8, oct=0, base=205, keep=.85))
def chain(y, who, big): # the vocal channel: clean up, squeeze, brighten, a little dirt
    y = filt(y, 105 if who != 'juno' else 150); y = y / (np.sqrt((y[np.abs(y) > .02] ** 2).mean()) + 1e-6) * .13 if (np.abs(y) > .02).any() else y; x = np.stack([y, y], 1); x = comp(x, -22, 4, .003, .09, 6)[:, 0]; x = x - .35 * svf(x, 330., 1.0, 1) + .35 * svf(x, 3100., .9, 1); air = filt(np.tanh(filt(x, 3000) * 6), 6500, 15000) * .11
    if H_.MODE == 'human': # the sung voices are darker and already lively, so more top and less dirt
        x = shelf(x, 3800, 1.75); return np.tanh((shelf(x, 7500, 1.5) + air * 1.6) * 1.5) * .62
    return np.tanh((shelf(x, 6000, 1.5) + air) * 2.1) * .5
def render(T, vocals=True, only=None, log=print):
    st = 60 / T['bpm'] / 4; bar = 16 * st; sw = T.get('swing', 0); key, scale = T['key'], T['scale']; secs = T['form']; at = []; b = 0
    for s in secs: at.append(b); b += s['bars']
    total = b; N = int(SR * (total * bar + 3.5)); bus = {k: np.zeros((N, 2)) for k in ('drum', 'bass', 'music', 'vox', 'rev', 'fx', 'back', 'dly')}; kicks = []; words = []; notes = []
    tm = lambda B, q: B * bar + q * st + (sw * st if sw and int(q) % 2 else 0)
    def add(b, y, t, v=1, pan=0, rev=0):
        i = int(round(t * SR)); y = y[max(0, -i):]; i = max(0, i); y = y[: max(0, N - i)]
        if not len(y): return
        if y.ndim == 1: y = np.stack([y * np.cos((pan + 1) * .7854), y * np.sin((pan + 1) * .7854)], 1) * 1.2
        bus[b][i:i + len(y)] += y * v
        if rev: bus['rev'][i:i + len(y)] += y * v * rev
    for s, B0 in zip(secs, at):
        up = s.get('up', 0); ch = s['chords'].split(); per = lambda B, q: chord(ch[int((B + q / 16) * len(ch) / s.get('loop', len(ch))) % len(ch)]) ; vol = s.get('vol', 1)
        def cat(B, q): r, t = per(B, q); return (r + up) % 12, t
        for k, pat in s.get('drums', {}).items():
            pat = pat.replace(' ', ''); V = DV[k] * vol
            for B in range(s['bars']):
                if B == s['bars'] - 1 and s.get('stop') and k != 'crash': lim = s['stop']
                else: lim = 16
                for q in range(16):
                    c = pat[(B * 16 + q) % len(pat)]
                    if c == '.' or c == '-' or q >= lim: continue
                    v = {'X': 1.1, 'x': .92, 'o': .55, ',': .3}.get(c, .8); t = tm(B0 + B, q)
                    if c in '234': # a roll inside one step
                        for j in range(int(c)): add('drum', drum(k), t + j * st / int(c), V * (.55 + .12 * j), DP.get(k, 0))
                        continue
                    add('drum', drum(k), t, V * v, DP.get(k, 0) * (1 if k != 'hat' or q % 4 else .5), {'snare': .16, 'clap': .2, 'rock': .22, 'snap': .22, 'rim': .3, 'crash': .2, 'tom': .2, 'conga': .15, 'boom': .2}.get(k, 0))
                    if k in ('kick', 'hard', 'soft'): kicks.append(t)
        for snd, pat, *o in s.get('bass', []):
            o = o[0] if o else {}; pat = pat.replace(' ', ''); lo = T.get('low', 28)
            for B in range(0, s['bars']):
                seg = ''.join(pat[(B * 16 + q) % len(pat)] for q in range(16))
                for q, ln, c in hits(seg):
                    if B == s['bars'] - 1 and s.get('stop') and q >= s['stop']: continue
                    r, tones = cat(B, q); m = r
                    while m < lo: m += 12
                    m += {'o': 12, '5': 7, '3': tones[1], '7': 10, 'l': -1, 'u': 1}.get(c, 0); d = ln * st * (.96 if c != 's' else .5); v = IV[snd] * o.get('vol', 1) * vol
                    if snd == 'b808': y = b808(m, d, {'g': 12, 'G': -12, 'h': 5}.get(c, 0))
                    else: y = VOICES[snd](m, d)
                    add('bass', y, tm(B0 + B, q), v)
        for snd, pat, *o in s.get('play', []): # chords
            o = o[0] if o else {}; pat = pat.replace(' ', ''); lo = o.get('lo', 53); nb = len(pat) // 16
            for q0, ln, c in hits(pat * int(np.ceil(s['bars'] / nb))):
                B, q = divmod(q0, 16)
                if B >= s['bars'] or (B == s['bars'] - 1 and s.get('stop') and q >= s['stop']): continue
                r, tones = cat(B, q); d = ln * st * (.97 if c != 's' else .6)
                if snd in ('guitar', 'chug'):
                    m = r
                    while m < T.get('gtr', 38): m += 12
                    ns = [m]
                else:
                    ns = sorted({m for x in tones for m in range(lo, lo + 13) if (m - r - x) % 12 == 0})
                    if o.get('root'): m = r; m += 12 * int(np.ceil((36 - m) / 12)); ns = [m] + ns
                for j, m in enumerate(ns): add('music', VOICES[snd](m, d), tm(B0 + B, q) + j * o.get('strum', 0), IV[snd] * o.get('vol', 1) * vol * {'o': .55}.get(c, 1), (j / max(1, len(ns) - 1) - .5) * .7 if len(ns) > 1 else 0, o.get('rev', .18))
        for snd, pat, *o in s.get('arp', []): # 1 2 3 4 are chord notes from the bottom up
            o = o[0] if o else {}; pat = pat.replace(' ', ''); lo = o.get('lo', 65)
            for q0, ln, c in hits((pat * 99)[: s['bars'] * 16]):
                B, q = divmod(q0, 16); r, tones = cat(B, q); ns = sorted({m for x in tones for m in range(lo, lo + 25) if (m - r - x) % 12 == 0}); add('music', VOICES[snd](ns[(int(c) - 1) % len(ns)], ln * st), tm(B0 + B, q), IV[snd] * o.get('vol', 1) * vol, o.get('pan', .4) * (1 if q % 2 else -1), o.get('rev', .3))
        for snd, pat, tune, *o in s.get('tune', []):
            o = o[0] if o else {}; H = hits(pat.replace(' ', '')); ns = tune.split(); assert len(H) == len(ns), (T['id'], s['name'], snd, len(H), len(ns)); nb = len(pat.replace(' ', '')) // 16
            for rep in range(int(np.ceil((s['bars'] - o.get('from', 0)) / nb))):
                for (q0, ln, c), nt in zip(H, ns):
                    B, q = divmod(q0 + rep * nb * 16 + o.get('from', 0) * 16, 16)
                    if B >= s['bars'] or (B == s['bars'] - 1 and s.get('stop') and q >= s['stop']): continue
                    m = key + up + degree(nt, scale) + o.get('oct', 0) * 12; add('bass' if snd in ('growl', 'slap', 'grit', 'reese') else 'music', b808(m, ln * st * .96, 0) if snd == 'b808' else VOICES[snd](m, ln * st * .96), tm(B0 + B, q), IV[snd] * o.get('vol', 1) * vol, o.get('pan', 0), o.get('rev', .25))
                    if snd != 'b808': notes.append((tm(B0 + B, q), m, ln * st, snd))
        if 'pad' in s:
            snd = s.get('padsound', 'pad')
            for B in range(s['bars']):
                k = max(1, len(ch) // s.get('loop', len(ch)))
                for j in range(k):
                    r, tones = cat(B, 16 * j / k)
                    for i, m in enumerate(sorted({m for x in tones for m in range(55, 68) if (m - r - x) % 12 == 0})): add('music', VOICES[snd](m, bar / k), tm(B0 + B, 16 * j / k), IV[snd] * s['pad'] * vol, 0, .35)
        X = s.get('fx', ''); T0 = B0 * bar; T1 = (B0 + s['bars']) * bar
        if 'crash' in X: add('fx', drum('crash'), T0, .3, 0, .2)
        if 'boom' in X: add('fx', drum('boom'), T0, .55)
        if 'rise' in X:
            d = min(s['bars'], 4) * bar; n = int(SR * d); t = np.arange(n) / SR; u = t / d; y = svf(rng(B0).normal(0, 1, n), 300 * 40 ** u, 1.6, 1) * u ** 2 * .35 + svf(osc('saw', 110 * 2 ** (u * 2.5), n) + osc('saw', 111.3 * 2 ** (u * 2.5), n), 400 + 6000 * u, .8) * u ** 2.2 * .09; y *= .75 + .25 * np.sign(np.sin(6.2832 * t / (st * 2))); add('fx', y, T1 - d, .55, 0, .3)
        if 'rev' in X: y = drum('crash')[::-1]; add('fx', y, T1 - len(y) / SR, .32, 0, .2)
        if 'fall' in X: n = int(SR * 2.2); u = np.arange(n) / n; add('fx', svf(rng(B0, 3).normal(0, 1, n), 7000 * .04 ** u, 1.2, 1) * (1 - u) ** 1.5, T0, .13, 0, .4)
        if 'roll' in X:
            nb = min(2, s['bars'])
            for j in range(nb * 16 * 2):
                q = j / 2; f = q / (nb * 16); every = 4 if f < .25 else 2 if f < .5 else 1 if f < .75 else .5
                if q % every == 0 and not (s.get('stop') and q >= (nb - 1) * 16 + s['stop']): y = drum('snare'); k = 1 + f * .7; add('drum', np.interp(np.arange(0, len(y), k), np.arange(len(y)), y), T1 - (nb * 16 - q) * st, .3 * (.35 + .65 * f), 0, .15)
        if vocals:
            for ln in s.get('vox', []):
                B, who, text, *r = ln; o = r[-1] if r and isinstance(r[-1], dict) else {}; r = [x for x in r if not isinstance(x, dict)]; big = o.get('big', s.get('big', False)); B1 = B0 + int(B); q1 = round((B % 1) * 16); singers = o.get('with', []) ; crew = ['vex', 'kit', 'ash', 'juno'] if who == 'all' else [who] + list(singers); first = None
                for ci, w in enumerate(crew):
                    c = CAST[w]; H_.WHO[0] = w
                    if len(r) >= 2: # sung
                        H = hits(r[0].replace(' ', '')); ns = r[1].split(); n = S.count(text); assert len(H) == n == len(ns), (T['id'], s['name'], text, 'rhythm', len(H), 'syllables', n, 'notes', len(ns)); times = [tm(B1, q1 + h[0]) - tm(B1, q1) for h in H]; ends = [tm(B1, q1 + h[0] + h[1]) - tm(B1, q1) for h in H]; ends = [min(e, (times[i + 1] if i + 1 < n else 1e9)) for i, e in enumerate(ends)]; mid = [key + up + degree(x, scale) + c['oct'] + 12 * o.get('oct', 0) for x in ns]
                        y, pre = SING(text, c['voice'], c['sing'], times, ends, mid, formant=o.get('formant', 1)); parts = [(y, 1 if ci == 0 else .6, 0 if ci == 0 else (-.4, .4, .6)[ci - 1], 0)]
                        if ci == 0:
                            for t0, m in zip(times, mid): notes.append((tm(B1, q1) + t0, m, 0, 'v'))
                        if big and ci == 0:
                            for j, (det, dl, pan) in enumerate(((-.09, .013, -.75), (.08, .021, .75))): parts.append((SING(text, c['voice'], c['sing'], [t for t in times], ends, mid, shift=det, vib=.7, seed=j + 5)[0], .42, pan, dl))
                            har = [] # a third above, pulled onto the chord
                            for x, h in zip(ns, H):
                                q = q1 + h[0]; rr, tones = cat(int(B) + q // 16, q % 16); base = key + up + degree(x, scale) + c['oct']; m = base + 3
                                while (m - rr) % 12 not in [z % 12 for z in tones]: m += 1
                                har.append(m if m - base < 8 else m - 12)
                            hs = o.get('harm', .34)
                            if hs: parts += [(SING(text, c['voice'], c['sing'], times, ends, har, vib=.6, seed=9, formant=1.03)[0], hs, -.5, .009), (SING(text, c['voice'], c['sing'], times, ends, har, vib=.8, seed=10, shift=.07)[0], hs * .8, .5, .017)]
                            if o.get('low', True): parts.append((SING(text, c['voice'], c['sing'], times, ends, [m - 12 for m in mid], vib=.4, seed=11, formant=.96)[0], .24, 0, .006))
                    else:
                        slots = int(r[0] * 16) if r else 16; sp = c['rap'] * o.get('speed', 1)
                        if first is None or who != 'all': xs = S.flow(text, c['voice'], sp, slots, 0, o.get('last'))
                        else: xs = first
                        first = first or xs
                        if len(xs) != len(S.syllables(S.analyse(text, c['voice'], sp)[3])): xs = S.flow(text, c['voice'], sp, slots, 0, o.get('last'))
                        times = [tm(B1, q1 + x) - tm(B1, q1) for x in xs]; ends = [min(b, a + o.get('hold', 3.2) * st) for a, b in zip(times, times[1:] + [times[-1] + o.get('tail', 3) * st])]; root = 12 * np.log2(c['base'] / 440) + 69; kk = key % 12 + up; m = min((x for x in range(30, 80) if (x - kk) % 12 in (0, 7)), key=lambda x: abs(x - root)); y, pre = SING(text, c['voice'], sp, times, ends, None, base=hz(m), keep=c['keep'] * o.get('keep', 1), shift=o.get('shift', 0), formant=o.get('formant', 1))
                        parts = [(y, 1 if who != 'all' else .55, 0 if who != 'all' else (-.6, .6, -.25, .3)[ci], 0 if who != 'all' else ci * .006)]
                        if big and who != 'all': parts += [(SING(text, c['voice'], sp, times, ends, None, base=hz(m) * .985, keep=c['keep'] * .9, seed=3, shift=o.get('shift', 0))[0], .38, -.7, .014), (SING(text, c['voice'], sp, times, ends, None, base=hz(m) * 1.016, keep=c['keep'] * .9, seed=4, shift=o.get('shift', 0))[0], .38, .7, .022)]
                    t0 = tm(B1, q1)
                    if ci == 0: W = S.plain(text); sy = S.syllables(S.analyse(text, c['voice'], c['sing'] if len(r) >= 2 else sp)[3]); raw = text.split(); starts = {}; [starts.setdefault(z[0], times[i]) for i, z in enumerate(sy)]; words.append(dict(t=round(t0 + times[0], 3), e=round(t0 + ends[-1], 3), who=who, with_=list(singers), text=text, w=[round(t0 + starts.get(i, 0), 3) for i in range(len(W))], back=bool(o.get('back'))))
                    for y, v, pan, dl in parts:
                        z = chain(y, w, big)
                        if o.get('phone'): z = np.tanh(filt(z, 500, 3000, 4) * 5) * .3
                        g = v * o.get('vol', 1) * T.get('voxvol', 1) * (1 if w != 'juno' else 1.05); add('back' if o.get('back') else 'vox', z, t0 - pre + dl, g, pan, 0); i = int(round((t0 - pre) * SR))
                        if pan == 0 or who == 'all': add('dly', z, t0 - pre, g * o.get('echo', .3 if len(r) >= 2 else .16))
    # ---- the mix
    env = np.zeros(N)
    for t in kicks: i = int(t * SR); k = int(.3 * SR); e = np.minimum(1, np.arange(k) / (.004 * SR)) * np.exp(-np.arange(k) / SR / T.get('pump', .09)); j = min(N, i + k); env[i:j] = np.maximum(env[i:j], e[: j - i])
    duck = (1 - T.get('duck', .55) * env)[:, None]; v = bus['vox'] + bus['back'] * .75
    ve = np.convolve(np.abs(bus['vox']).max(1)[::64], np.hanning(120) / 60, 'same'); ve = np.interp(np.arange(N), np.arange(len(ve)) * 64, np.minimum(1, ve * 9))[:, None]
    for s, B0 in zip(secs, at): # filters that open over a section
        if s.get('open'):
            a, b = int(B0 * bar * SR), int((B0 + s['bars']) * bar * SR); f0, f1 = s['open']; bus['music'][a:b] = svf(bus['music'][a:b], f0 * (f1 / f0) ** (np.arange(b - a) / (b - a)), .9)
    q = T.get('echo', 3) * st; dl = np.zeros((N, 2)); src = filt(bus['dly'], 350, 5000)
    for k in range(1, 6): i = int(q * k * SR); g = .42 ** k * 2.1; dl[i:, k % 2] += src[: N - i, 0] * g; dl[i:, 1 - k % 2] += src[: N - i, 1] * g * .25
    dl *= 1 - .7 * ve; vr = verb(filt(v, 250), T.get('hall', 2.0), .5, .035) * T.get('wet', .2)
    if T.get('wet2'): vr += verb(filt(v, 300), 4, .6, .06) * T['wet2']
    room = verb(filt(bus['rev'], 180), T.get('room', 1.7), .45, .012) * .55; music = filt(bus['music'], T.get('mhp', 130)) * duck * (1 - .22 * ve); mid = music.mean(1, keepdims=True); music = mid + (music - mid) * 1.25; bass = filt(bus['bass'], 30); bass = np.tanh(bass * 1.15) * .9 * (1 - T.get('bduck', .7) * env)[:, None]; bass = bass.mean(1, keepdims=True).repeat(2, 1); drums = comp(bus['drum'], -10, 2.5, .012, .09, 5); M = dict(T.get('mix', {}))
    def level(x): # how loud a part is while it is playing
        h = SR // 5; p = (x[: len(x) // h * h] ** 2).mean(1).reshape(-1, h).mean(1); p = p[p > p.max() * .003]; return np.sqrt(p.mean()) if len(p) else 1e9
    for k, x, want in (('drums', drums, -15.0), ('bass', bass, -15.5), ('music', music, -18.0), ('vox', v, -14.6)): M[k] = M.get(k, 1) * min(12, db(want) / level(x))
    out = drums * M.get('drums', 1) + bass * M.get('bass', 1) + music * M.get('music', 1) + room * duck * M.get('music', 1) + bus['fx'] * M.get('fx', 1) + (dl * .8 + vr) * M.get('vox', 1) + v * M.get('vox', 1) * 1.0
    n = int(SR * (total * bar + T.get('ring', 2.5))); out = out[:n]; k = int(SR * 1.2); out[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
    parts = {'drums': drums[:n] * M.get('drums', 1), 'bass': bass[:n] * M.get('bass', 1), 'music': (music + room * duck)[:n] * M.get('music', 1), 'vox': (v * M.get('vox', 1) + vr * M.get('vox', 1))[:n]}
    return out, dict(words=words, notes=notes, bar=bar, bars=total, secs=[(s['name'], a, s['bars']) for s, a in zip(secs, at)], parts=parts, dry=v[:n])
def master(x, want=-9.5):
    x = filt(x, 28); x = shelf(x, 7000, 1.18); x = comp(x * .8, -12, 2, .02, .15, 6)
    def lufs(y): return loud(y)
    g = db(want - lufs(x))
    for _ in range(5): y = limit(np.tanh(x * g * .9) / .9 if True else x, .9); e = want - lufs(y); g *= db(e); 
    return limit(np.tanh(x * g * .9) / .9, .9)
def loud(x): # BS.1770 integrated loudness
    from scipy.signal import lfilter
    y = lfilter([1.5308412300503478, -2.6509799951547297, 1.169079079921587], [1, -1.6636551132560204, .7125954280732254], x, axis=0); y = lfilter([1, -2, 1], [1, -1.9891696736297957, .9891990357870394], y, axis=0); h = int(.1 * SR); k = len(y) // h; p = (y[: k * h] ** 2).reshape(k, h, 2).mean(1).sum(1); p = np.convolve(p, np.ones(4) / 4, 'valid'); l = -.691 + 10 * np.log10(p + 1e-12); g = p[l > -70]; r = -.691 + 10 * np.log10(g.mean()) - 10; return -.691 + 10 * np.log10(p[l > r].mean())
def bands(x):
    X = np.abs(np.fft.rfft(x.mean(1) * 1)) ** 2; f = np.fft.rfftfreq(len(x), 1 / SR); e = [31, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000]; v = np.array([10 * np.log10(X[(f > c / 1.414) & (f < c * 1.414)].sum() + 1e-9) for c in e]); return np.round(v - v.max(), 1)
def save(path, x, rate='160k', tags=()):
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-b:a', rate, *sum((['-metadata', t] for t in tags), []), path], stdin=subprocess.PIPE); p.stdin.write(x.astype('<f4').tobytes()); p.stdin.close(); assert p.wait() == 0
