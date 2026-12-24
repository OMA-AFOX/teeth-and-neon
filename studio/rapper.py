"""Raps the lines with VoxCPM2: a natural voice performs each line a few times, the clearest take is kept, and its words are nudged
on to the beat by gentle stretching. The voice itself is never rebuilt, so it stays human.
  python rapper.py jobs.json outdir cast"""
import sys, json, os, re, subprocess, tempfile, difflib, numpy as np, torch, torchaudio, soundfile as sf
from scipy.signal import resample_poly
SMP = os.environ.get('SAMPLES', '/w/samples'); TAKES = int(os.environ.get('TAKES', 5)); B = torchaudio.pipelines.WAV2VEC2_ASR_LARGE_960H; M = B.get_model().cuda().eval(); lab = {c: i for i, c in enumerate(B.get_labels())}
def emit(x16):
    with torch.inference_mode(): return torch.log_softmax(M(torch.tensor(x16.astype('f4'))[None].cuda())[0], -1).cpu()
def line_up(x16, words): # when each word starts and stops, and how sure the listener is
    ch = '|'.join(re.sub("[^A-Z']", '', w.upper()) for w in words); em = emit(x16); al, sc = torchaudio.functional.forced_align(em, torch.tensor([[lab[c] for c in ch]]), blank=0); sp = torchaudio.functional.merge_tokens(al[0], sc[0].exp()); r = len(x16) / 16000 / em.shape[1]; W = [[] for _ in words]; w = 0
    for p, c in zip(sp, ch):
        if c == '|': w += 1
        else: W[w].append((p.start * r, p.end * r, p.score))
    return [(a[0][0], a[-1][1]) for a in W], float(np.mean([s for a in W for *_, s in a]))
def trim(x, sr):
    e = np.sqrt(np.convolve(x ** 2, np.ones(sr // 50) / (sr // 50), 'same')); i = np.where(e > e.max() * .03)[0]; return x[max(0, i[0] - sr // 50): i[-1] + sr // 12]
def warp(x, sr, src, dst):
    """Stretches x so that each moment in src lands on the matching moment in dst"""
    with tempfile.TemporaryDirectory() as d:
        T = len(x) / sr; end = dst[-1] + (T - src[-1]); pts = [(0, 0)] + [(a, b) for a, b in zip(src, dst) if a > .02 and a < T - .02]; sf.write(f'{d}/a.wav', x, sr, subtype='FLOAT'); open(f'{d}/m', 'w').write('\n'.join(f'{int(a * sr)} {int(b * sr)}' for a, b in pts[1:]) + f'\n{len(x)} {int(end * sr)}\n')
        r = subprocess.run(['rubberband', '-3', '-q', '--timemap', f'{d}/m', '--duration', f'{end:.5f}', f'{d}/a.wav', f'{d}/b.wav'], capture_output=True, text=True); assert r.returncode == 0, r.stderr[-300:]; return sf.read(f'{d}/b.wav')[0]
def paced(ref, k):
    """The singer's sample, sped up or slowed down. The voice copies its pace, so lines arrive at nearly the right speed"""
    k = round(k * 10) / 10; f = f'{SMP}/{ref}.wav'; o = f'{SMP}/ready/{ref}-{k}.wav'
    if k == 1: return f
    if not os.path.exists(o): subprocess.run(['rubberband', '-3', '-q', '--tempo', str(k), f, o], check=True)
    return o
def goal(sc): # when each word should start, from the score
    at, W, E = 0.0, [], []
    for d, t, k in zip(map(float, sc['duration'].split()), sc['text'].split(), sc['note_type'].split()):
        if t != '<SP>':
            if k == '2': W.append(at); E.append(at + d)
            else: E[-1] = at + d
        at += d
    return W, E, at
if __name__ == '__main__':
    from voxcpm import VoxCPM
    from transformers import pipeline
    jobs, out, cast = sys.argv[1:4]; C = json.loads(cast); os.makedirs(out, exist_ok=True); V = VoxCPM.from_pretrained('/w/VoxCPM2', load_denoiser=False, optimize=False); SR = V.tts_model.sample_rate; asr = pipeline('automatic-speech-recognition', 'openai/whisper-small.en', device=0, torch_dtype=torch.float16); p = lambda t: re.sub(r"[^a-z' ]", ' ', t.lower()).split(); L = [j for j in json.load(open(jobs)) if j['rap']]; done = {}; log = []; pace = {}
    for j in L:
        f = f"{out}/{j['key']}.ogg"; sc = j['score']; T, K = sc['text'].split(), sc['note_type'].split(); words = [t for t, k in zip(T, K) if k == '2']; c = C[j['who']]; W, E, total = goal(sc); W0 = W[0]; tag = (j['who'], ' '.join(words))
        if tag not in done:
            got = []; text = j.get('say') or ' '.join(words); shout = len(words) <= 5
            for t in range(TAKES):
                torch.manual_seed(100 + t * 7); np.random.seed(t)
                y = np.asarray(V.generate(text=f"({c['shout'] if shout else c['style']}){text}", reference_wav_path=paced(c['ref'], pace.get(j['who'], 1.0)), cfg_value=c.get('cfg', 2.0), inference_timesteps=12), 'f8').squeeze(); y = trim(y, SR); x16 = resample_poly(y, 1, SR // 16000); h = p(asr(dict(raw=x16.astype('f4'), sampling_rate=16000))['text']); clear = sum(m.size for m in difflib.SequenceMatcher(None, words, h).get_matching_blocks()) / max(len(words), len(h), 1)
                try: al, sure = line_up(x16, words)
                except Exception as e: print('no line-up', e); continue
                if len(words) > 1: r = np.diff(W) / np.maximum(.03, np.diff([a for a, _ in al])); bend = float(np.abs(np.log(r)).mean()); speed = (al[-1][0] - al[0][0]) / max(.1, W[-1] - W[0])
                else: bend, speed = 0, 1
                if len(words) > 4: pace[j['who']] = float(np.clip(pace.get(j['who'], 1.0) * speed ** .6, .7, 2.0))
                got.append((clear * 2 + sure - bend * .8 - abs(np.log(max(.05, speed))) * 1.2, t, y, al, clear, bend, speed, ' '.join(h)))
            got.sort(key=lambda g: -g[0]); done[tag] = got
        got = done[tag]; g = got[min({1: 0, 3: 1, 4: 2}.get(j['seed'], 0), len(got) - 1)]; _, t, y, al, clear, bend, speed, h = g; dst = [a for a in W]; z = warp(y, SR, [a for a, _ in al], dst); n = int((total + .4) * SR); z = np.concatenate([z, np.zeros(max(0, n - len(z)))])[:n]; z = resample_poly(z, 1, SR // 24000); sf.write(f, (z / (np.abs(z).max() + 1e-9) * .7).astype('f4'), 24000)
        if j['seed'] == 1: log.append(clear); print(j['who'], round(clear, 2), 'bend', round(bend, 2), 'speed', round(speed, 2), 'pace', round(pace.get(j['who'], 1), 2), '|', ' '.join(words), '->', h, flush=True)
    print('RAPPED', len(L), 'clear', round(float(np.mean(log)), 3), flush=True)
