"""Human singing. Takes the place of singer.render: the first pass writes down every vocal line as a score, voice.py sings the
scores on a graphics card, and the second pass puts what it sang into the mix.

  SING=list python3 make.py -q <song>    writes $VOX/jobs/<song>.json
  python voice.py ...                    sings them (needs a graphics card)
  SING=human python3 make.py <song>      mixes with the new voices"""
import os, json, numpy as np, singer as S, score, pyworld as pw, soundfile as sf
from scipy.signal import resample_poly
VOX = os.environ.get('VOX', '/tmp/vox'); MODE = os.environ.get('SING', 'human'); JOBS = {}; ORDER = []; WHO = [None]; old = S.render; PRE = .5; missing = set()
def contour(y, n): # the tune of the speaking voice, 50 times a second, on the model's clock
    x = resample_poly(y, 80, 147); f0, t = pw.harvest(np.concatenate([np.zeros(int((PRE - .35) * 24000)), x]).astype('f8'), 24000, f0_floor=60, f0_ceil=600, frame_period=20.0); f0 = np.concatenate([f0, np.zeros(max(0, n - len(f0)))])[:n]; return f0
def render(text, voice, speed, times, ends, pitch=None, shift=0.0, base=None, vib=1.0, formant=1.0, keep=.75, wob=0.0, seed=1):
    who = WHO[0]; rap = pitch is None; k = score.key(text, who, times, ends, pitch, round(shift, 2), round(base or 0, 1), round(keep, 2), seed); f = f'{VOX}/out/{k}.ogg'
    if MODE == 'human' and os.path.exists(f): return resample_poly(sf.read(f)[0], 147, 80), PRE
    if MODE == 'human': missing.add(k); return old(text, voice, speed, times, ends, pitch, shift, base, vib, formant, keep, wob, seed)
    if rap:
        y, _ = old(text, voice, speed, times, ends, None, shift, base, vib, 1.0, keep, wob, seed); d = score.item(text, times, ends, [60] * len(times), pre=PRE); n = int(d['time'][1] / 20) + 2; f0 = contour(y, n); ps = []
        for a, b in zip(times, ends): z = f0[int((a + PRE) * 50): max(int((a + PRE) * 50) + 1, int((b + PRE) * 50))]; z = z[z > 0]; ps.append(int(round(69 + 12 * np.log2(np.median(z) / 440))) if len(z) else None)
        ok = [p for p in ps if p]; ps = [p or int(np.median(ok)) for p in ps]; d = score.item(text, times, ends, ps, f0, pre=PRE); say = text
    else: d = score.item(text, times, ends, pitch, pre=PRE); say = text
    ORDER.append(k); JOBS[k] = dict(key=k, who=who, rap=rap, seed=seed, say=say, score=d); return np.zeros(int((ends[-1] + 2 * PRE) * 44100)), PRE
def save(id): os.makedirs(f'{VOX}/jobs', exist_ok=True); json.dump(list(JOBS.values()), open(f'{VOX}/jobs/{id}.json', 'w')); print(id, len(JOBS), 'lines to sing', round(sum(j['score']['time'][1] for j in JOBS.values()) / 1000), 's'); JOBS.clear()
