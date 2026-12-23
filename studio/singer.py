"""Turns lyrics into singing and rapping. A speech model (Kokoro) says each line, a recogniser (PocketSphinx) finds where every
syllable starts, and a vocoder (WORLD) moves those syllables onto the beat and onto the tune."""
import os, re, json, hashlib, numpy as np, pyworld as pw
from scipy.signal import resample_poly
KOK = os.environ.get('KOKORO', '/home/claude/kok'); CACHE = os.environ.get('VOCACHE', '/tmp/vocache'); os.makedirs(CACHE, exist_ok=True)
FP = 5.0; VS = 24000
VOWELS = {'AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW'}
EXTRA = {'streetlights': 'S T R IY T L AY T S', "battery's": 'B AE T R IY Z', 'bassline': 'B EY S L AY N', 'matchstick': 'M AE CH S T IH K', 'glovebox': 'G L AH V B AA K S', 'windscreen': 'W IH N D S K R IY N', 'dial': 'D AY L', 'whole': 'HH OW L', 'neon': 'N IY AA N', 'kerosene': 'K EH R AH S IY N', 'woah': 'W OW', 'whoa': 'W OW', 'ooh': 'UW', 'oh': 'OW', 'hey': 'HH EY', 'woo': 'W UW', 'na': 'N AA', 'la': 'L AA', 'ay': 'EY', 'yeah': 'Y AE', 'glasshouse': 'G L AE S HH AW S', 'ayy': 'EY', 'gon': 'G AA N', 'throwin': 'TH R OW IH N', 'da': 'D AA', 'dum': 'D AH M', 'rah': 'R AA', 'uh': 'AH', 'brr': 'B ER', 'tick': 'T IH K', 'every': 'EH V R IY', 'fire': 'F AY R', 'fires': 'F AY R Z', 'wire': 'W AY R', 'wires': 'W AY R Z', 'liar': 'L AY R', 'higher': 'HH AY R', 'hour': 'AW R', 'hours': 'AW R Z', 'our': 'AW R', 'power': 'P AW R', 'tired': 'T AY R D', 'choir': 'K W AY R', 'desire': 'D IH Z AY R', 'tire': 'T AY R', 'tires': 'T AY R Z', 'evening': 'IY V N IH NG', 'different': 'D IH F R AH N T', 'camera': 'K AE M R AH', 'cameras': 'K AE M R AH Z', 'favourite': 'F EY V R IH T', 'favorite': 'F EY V R IH T', 'world': 'W ER L D', 'girl': 'G ER L', 'real': 'R IY L', 'flower': 'F L AW R', 'flowers': 'F L AW R Z', 'shower': 'SH AW R', 'louder': 'L AW D ER', 'every': 'EH V R IY', 'everything': 'EH V R IY TH IH NG', 'everybody': 'EH V R IY B AA D IY', 'everyone': 'EH V R IY W AH N', 'arcade': 'AA R K EY D'}
_k = _d = None
def kok():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        _k = Kokoro(f'{KOK}/kokoro-v1.0.int8.onnx', f'{KOK}/voices-v1.0.bin')
    return _k
def dec():
    global _d
    if _d is None:
        from pocketsphinx import Decoder
        _d = Decoder(samprate=16000, bestpath=False, loglevel='FATAL')
        for w, p in EXTRA.items():
            _d.add_word(w + '(9)' if False else w + '_', p, False)
        _d.add_word('zzend_', 'Z', True)
    return _d
def plain(text): return [w for w in re.sub(r"[^a-z' ]", ' ', text.lower().replace('’', "'")).split() if w.strip("'")]
def phones(w):
    if w in EXTRA: return EXTRA[w].split()
    p = dec().lookup_word(w)
    if not p: raise KeyError(w)
    return p.split()
def vowels(ps):  # fire, power and liar are sung as one syllable
    return [i for i, p in enumerate(ps) if p in VOWELS and not (p == 'ER' and i and ps[i - 1] in ('AY', 'AW'))]
def count(text): return sum(len(vowels(phones(w))) for w in plain(text))
def listen(audio, words):
    """Finds each sound: [(word number, phone, start s, end s)]"""
    d = dec(); b = (resample_poly(audio, 2, 3) / (np.abs(audio).max() + 1e-6) * 28000).astype('<i2').tobytes(); names = [w + '_' if w in EXTRA else w for w in words]
    d.set_align_text(' '.join(names)); d.start_utt(); d.process_raw(b, full_utt=True); d.end_utt(); d.set_alignment(); d.start_utt(); d.process_raw(b, full_utt=True); d.end_utt(); out = []; n = -1
    for w in d.get_alignment():
        if w.name.startswith('<') or w.name.startswith('['): continue
        n += 1; out += [(n, p.name, p.start / 100, (p.start + p.duration) / 100) for p in w]
    assert n == len(words) - 1, ('lost words', words); return out
def analyse(text, voice, speed):
    key = hashlib.md5(f'{text}|{voice}|{speed}|3'.encode()).hexdigest(); f = f'{CACHE}/{key}.npz'
    if os.path.exists(f): z = np.load(f, allow_pickle=True); return z['f0'], z['sp'], z['ap'], json.loads(str(z['ph']))
    v = voice
    if '+' in voice: a, b = voice.split('+'); v = kok().get_voice_style(a) * .5 + kok().get_voice_style(b) * .5
    say = text.replace('’', "'"); a, sr = kok().create(say, voice=v, speed=speed, lang='en-us'); a = np.asarray(a, 'f8'); a = np.concatenate([np.zeros(1200), a, np.zeros(2400)])
    ph = listen(a, plain(text)); f0, t = pw.harvest(a, VS, f0_floor=65, f0_ceil=600, frame_period=FP); f0 = pw.stonemask(a, f0, t, VS); sp = pw.cheaptrick(a, f0, t, VS); ap = pw.d4c(a, f0, t, VS)
    np.savez(f, f0=f0, sp=sp.astype('f4'), ap=ap.astype('f4'), ph=json.dumps(ph)); return f0, sp.astype('f4'), ap.astype('f4'), ph
def syllables(ph):
    """[(word, vowel start, vowel end)] with the sounds in between left to the stretcher"""
    out = []
    for i, (w, p, a, b) in enumerate(ph):
        if p == 'ER' and i and ph[i - 1][0] == w and ph[i - 1][1] in ('AY', 'AW'): out[-1][2] = b
        elif p in VOWELS: out.append([w, a, b, i])
    return out
def lead_in(ph, i):  # the consonants that belong in front of vowel i
    w = ph[i][0]; j = i; got = []
    while j > 0 and ph[j - 1][0] == w and ph[j - 1][1] not in VOWELS: j -= 1; got.insert(0, ph[j][1])
    if j > 0 and ph[j - 1][0] == w: # inside a word: take the last consonant, or a cluster that can start a syllable
        n = 2 if len(got) >= 2 and got[-1] in ('R', 'L', 'W', 'Y') and got[-2] in ('P', 'B', 'T', 'D', 'K', 'G', 'F', 'TH', 'S') else 1; j = i - min(n, len(got))
    return ph[j][2] if j < i else ph[i][2]
def render(text, voice, speed, times, ends, pitch=None, shift=0.0, base=None, vib=1.0, formant=1.0, keep=0.75, wob=0.0, seed=1):
    """times/ends: when each syllable's vowel starts and stops, in seconds. pitch: a midi note for each syllable, or None to rap.
    Returns (audio at 44100, seconds of it that come before time 0)"""
    f0, sp, ap, ph = analyse(text, voice, speed); syl = syllables(ph); n = len(syl); assert n == len(times), (text, n, len(times)); PRE = 0.35; total = ends[-1] + PRE + 0.35; N = int(total / FP * 1000) + 1; src = np.full(N, -1.0); note = np.full(N, -1)
    def lay(s0, s1, d0, d1, k):
        a, b = (d0 + PRE) * 1000 / FP, (d1 + PRE) * 1000 / FP; i0, i1 = max(0, int(round(a))), min(N, int(round(b)))
        if i1 > i0: src[i0:i1] = (s0 + (np.arange(i0, i1) + .5 - a) / max(1e-6, b - a) * (s1 - s0)) * 1000 / FP; note[i0:i1] = k
    for k, (w, va, vb, i) in enumerate(syl):
        on = lead_in(ph, i); nxt = lead_in(ph, syl[k + 1][3]) if k + 1 < n else ph[-1][3]; room0 = times[k] - (ends[k - 1] if k else -PRE); pre = min(va - on, max(0.03, room0 + 0.03) if room0 > 0.02 else va - on)
        if k == 0 or times[k] - ends[k - 1] > 0.02: lay(va - pre if pre < va - on else on, va, times[k] - pre, times[k], k)
        joined = k + 1 < n and times[k + 1] - ends[k] <= 0.02; stop = times[k + 1] if joined else ends[k]; D = stop - times[k]; tail = nxt - vb; head = (syl[k + 1][1] - nxt) if joined else 0; c = tail + head; most = D * 0.58; q = min(1, most / c) if c > 0 else 1; v = D - c * q; t = times[k]
        # the start of a vowel keeps its own speed, and the middle is what stretches
        L = vb - va; edge = min(0.05, L * .35, v * .35); lay(va, va + edge, t, t + edge, k); lay(va + edge, vb - edge * .6, t + edge, t + v - edge * .6, k); lay(vb - edge * .6, vb, t + v - edge * .6, t + v, k)
        if tail > 0: lay(vb, nxt, t + v, t + v + tail * q, k)
        if head > 0: lay(nxt, syl[k + 1][1], t + v + tail * q, stop, k + 1)
        if not joined and k + 1 == n: pass
    on = src >= 0; s = np.clip(src, 0, len(f0) - 1.001); i = s.astype(int); fr = (s - i)[:, None]; SP = np.exp(np.log(sp[i] + 1e-12) * (1 - fr) + np.log(sp[i + 1] + 1e-12) * fr).astype('f8'); AP = (ap[i] * (1 - fr) + ap[i + 1] * fr).astype('f8'); F = np.where(f0[i] > 0, f0[i], f0[i + 1]); voiced = (F > 0) & on
    if formant != 1: # a bigger or smaller head
        K = SP.shape[1]; x = np.arange(K); SP = np.stack([np.interp(x / formant, x, r) for r in SP])
    tt = np.arange(N) * FP / 1000 - PRE; rs = np.random.default_rng(seed)
    if pitch is not None:
        for k in range(n): # vowels are always sung, even where the model's voice creaked
            m = (tt >= times[k]) & (tt < min(ends[k], times[k] + (ends[k] - times[k]) * .9)) & (note == k); hold = m & (src * FP / 1000 >= syl[k][1]) & (src * FP / 1000 <= syl[k][2]); voiced |= hold; AP[hold] = np.minimum(AP[hold], 0.5)
        want = np.zeros(N); last = pitch[0]
        for k in range(n):
            a = times[k] - (0.05 if k and times[k] - ends[k - 1] < .1 else PRE + 1); want[tt >= a] = pitch[k]
        glide = 9; ker = np.hanning(glide * 2 + 1); ker /= ker.sum(); want = np.convolve(np.pad(want, glide, 'edge'), ker, 'valid')
        for k in range(n):
            d = ends[k] - times[k]
            if d > 0.38: m = (tt >= times[k] + .2) & (tt < ends[k] + .05); u = tt[m] - times[k] - .2; want[m] += vib * 0.28 * np.minimum(1, u / .3) * np.sin(6.2832 * 5.5 * u)
            if not k or times[k] - ends[k - 1] > .1: m = (tt >= times[k] - .05) & (tt < times[k] + .09); want[m] -= 0.9 * np.clip(1 - (tt[m] - times[k] + .05) / .12, 0, 1) ** 2
        want += np.convolve(rs.normal(0, 1, N), np.ones(30) / 30, 'same') * .12; F2 = 440 * 2 ** ((want + shift - 69) / 12)
    else:
        med = np.median(f0[f0 > 0]); b = base or med; G = np.where(F > 0, F, med); F2 = b * (G / med) ** keep * 2 ** (shift / 12)
    F2 = np.where(voiced, F2, 0.0); SP[~on] = 1e-12
    y = pw.synthesize(np.ascontiguousarray(F2), np.ascontiguousarray(SP), np.ascontiguousarray(np.clip(AP, 0.0001, 1)), VS, FP); g = np.repeat(np.convolve(on.astype(float), np.ones(3) / 3, 'same'), int(VS * FP / 1000))[: len(y)]; y = y[: len(g)] * g; return resample_poly(y, 147, 80), PRE
def flow(text, voice, speed, slots, first=0, last=None):
    """Fits a rapped line to a grid of sixteenths, keeping the rhythm it was spoken with as closely as the grid allows"""
    *_, ph = analyse(text, voice, speed); syl = syllables(ph); t = np.array([s[1] for s in syl]); n = len(t); last = slots - 4 if last is None else last
    if n == 1: return [first]
    want = first + (t - t[0]) / (t[-1] - t[0]) * (last - first); firsts = {}
    for k, s in enumerate(syl): firsts.setdefault(s[0], k)
    heads = set(firsts.values()); C = np.full((n, slots), 1e9); B = np.zeros((n, slots), int)
    for s in range(slots): C[0, s] = 0 if s == first else 1e9
    for k in range(1, n):
        best, arg = 1e9, 0
        for s in range(1, slots):
            if C[k - 1, s - 1] < best: best, arg = C[k - 1, s - 1], s - 1
            C[k, s] = best + (s - want[k]) ** 2 + (0.5 if k in heads and s % 2 else 0) + (0 if s % 4 == 0 or k not in heads else .15) + (4 * abs(s - last) if k == n - 1 else 0); B[k, s] = arg
    s = int(C[-1].argmin()); assert C[-1, s] < 1e8, ('too many syllables', text, n); path = [s]
    for k in range(n - 1, 0, -1): s = B[k, s]; path.append(s)
    return path[::-1]
