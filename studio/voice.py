"""Sings the scores with SoulX-Singer. Run it from the SoulX-Singer folder on a machine with a graphics card.
  python voice.py prompts                 prepares each singer's sample from VocalSet
  python voice.py sing jobs.json outdir   sings every line"""
import sys, json, os, re, numpy as np, torch, soundfile as sf
from scipy.signal import resample_poly
SMP = os.environ.get('SAMPLES', '/w/samples')
LINES = {'row row row your boat gently down the stream': 1}
WORDS = {'row': 'R-OW1', 'your': 'Y-AO1-R', 'boat': 'B-OW1-T', 'gently': 'JH-EH1-N-T-L-IY0', 'down': 'D-AW1-N', 'the': 'DH-AH0', 'stream': 'S-T-R-IY1-M', 'merrily': 'M-EH1-R-AH0-L-IY0', 'life': 'L-AY1-F', 'is': 'IH1-Z', 'but': 'B-AH1-T', 'a': 'AH0', 'dream': 'D-R-IY1-M'}
V = {'AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW'}
def f0of(x, n):
    import pyworld as pw
    f, t = pw.harvest(x.astype('f8'), 24000, f0_floor=65, f0_ceil=800, frame_period=20.0); return np.concatenate([f, np.zeros(max(0, n - len(f)))])[:n]
def prompts(only=None):
    if not only: # one at a time, because the aligner can crash on a clip it can't follow
        import subprocess
        for f in sorted(os.listdir(SMP)):
            if f.endswith('.wav') and subprocess.run([sys.executable, '-W', 'ignore', __file__, 'prompts', f]).returncode: print(f, 'skipped', flush=True)
        return
    from pocketsphinx import Decoder
    text = 'row row row your boat gently down the stream merrily merrily merrily merrily life is but a dream'.split(); os.makedirs(f'{SMP}/ready', exist_ok=True)
    for f in sorted(os.listdir(SMP)):
        if f != only: continue
        x, sr = sf.read(f'{SMP}/{f}'); x = x.mean(1) if x.ndim > 1 else x; from math import gcd; g = gcd(sr, 24000); x = resample_poly(x, 24000 // g, sr // g); x /= np.abs(x).max() + 1e-9; x *= .7
        d = Decoder(samprate=16000, bestpath=False, loglevel='FATAL'); b = (resample_poly(x, 2, 3) * 30000).astype('<i2').tobytes()
        try:
            d.set_align_text(' '.join(text)); d.start_utt(); d.process_raw(b, full_utt=True); d.end_utt(); assert d.hyp(), 'no match'; d.set_alignment(); d.start_utt(); d.process_raw(b, full_utt=True); d.end_utt(); W = [w for w in d.get_alignment() if not w.name.startswith(('<', '['))]; assert len(W) == len(text)
        except Exception as e: print(f, 'could not be lined up', repr(e)[:80]); continue
        n = 9 # the first two lines of the song
        end = (W[n - 1].start + W[n - 1].duration) / 100; a0 = max(0, W[0].start / 100 - .2); y = x[int(a0 * 24000): int(min(end + .25, W[n].start / 100) * 24000)]; T = len(y) / 24000; f0 = f0of(y, int(T * 50) + 1); ph, du, no, ty, tx = ['<SP>'], [W[0].start / 100 - a0], [0], [1], ['<SP>']; at = du[0]
        for i in range(n):
            w = W[i]; P = [(p.name, p.start / 100 - a0, (p.start + p.duration) / 100 - a0) for p in w]; vs = [k for k, p in enumerate(P) if p[0] in V]; cuts = [P[0][1]] + [P[k - 1][1] for k in vs[1:]] + [P[-1][2]]
            if cuts[0] - at > .05: ph.append('<SP>'); du.append(cuts[0] - at); no.append(0); ty.append(1); tx.append('<SP>')
            elif du: du[-1] += cuts[0] - at
            for k, (a, e) in enumerate(zip(cuts, cuts[1:])):
                z = f0[int(P[vs[k]][1] * 50): int(P[vs[k]][2] * 50) + 1]; z = z[z > 0]; ph.append('en_' + WORDS[text[i]]); du.append(e - a); no.append(int(round(69 + 12 * np.log2(np.median(z) / 440))) if len(z) else no[-1]); ty.append(3 if k else 2); tx.append(text[i])
            at = cuts[-1]
        ph.append('<SP>'); du.append(max(.02, T - at)); no.append(0); ty.append(1); tx.append('<SP>'); s = lambda a: ' '.join(map(str, a)); k = f[:-4]
        sf.write(f'{SMP}/ready/{k}.wav', y, 24000); json.dump(dict(index=k, language='English', time=[0, int(T * 1000)], duration=s(f'{q:.3f}' for q in du), text=s(tx), phoneme=s(ph), note_pitch=s(no), note_type=s(ty), f0=s(f'{q:.1f}' for q in f0)), open(f'{SMP}/ready/{k}.json', 'w')); print(k, round(T, 1), 's notes', s(no), flush=True)
class Singer:
    def __init__(self):
        sys.path.insert(0, '.'); from cli.inference import build_model; from soulxsinger.utils.file_utils import load_config; from soulxsinger.utils.data_processor import DataProcessor
        self.c = load_config('soulxsinger/config/soulxsinger.yaml'); self.m = build_model('pretrained_models/SoulX-Singer/model.pt', self.c, 'cuda', False); self.d = DataProcessor(self.c.audio.hop_size, self.c.audio.sample_rate, 'soulxsinger/utils/phoneme/phone_set.json', 'cuda'); self.p = {}
    def sample(self, k):
        if k not in self.p: self.p[k] = self.d.process(json.load(open(f'{SMP}/ready/{k}.json')), f'{SMP}/ready/{k}.wav')
        return self.p[k]
    def sing(self, score, sample, seed=0, control='score', shift=0, steps=32, cfg=3.0):
        torch.manual_seed(seed); np.random.seed(seed)
        with torch.no_grad(): y = self.m.infer(dict(prompt={k: (v.clone() if torch.is_tensor(v) else v) for k, v in self.sample(sample).items()}, target=self.d.process(json.loads(json.dumps(score)), None)), auto_shift=False, pitch_shift=shift, n_steps=steps, cfg=cfg, control=control)
        return y.squeeze().cpu().numpy()
class Judge:
    """Stands in for ears: are the words clear, are the notes right, and does it sound natural to a model trained on listeners' scores"""
    def __init__(self):
        from transformers import pipeline
        self.w = pipeline('automatic-speech-recognition', 'openai/whisper-small.en', device=0, torch_dtype=torch.float16)
        try: from audiobox_aesthetics.infer import initialize_predictor; self.a = initialize_predictor()
        except Exception as e: print('no quality model', repr(e)[:200]); self.a = None
    def __call__(self, y, sc, tune=True):
        import difflib; p = lambda t: re.sub(r"[^a-z' ]", ' ', t.lower()).split(); want = []; T, P = sc['text'].split(), sc['note_type'].split()
        want = [t for t, k in zip(T, P) if k == '2']; got = p(self.w(dict(raw=resample_poly(y, 2, 3).astype('f4'), sampling_rate=16000))['text']); hit = sum(m.size for m in difflib.SequenceMatcher(None, want, got).get_matching_blocks()) / max(1, len(want)); off = []
        if tune:
            f = f0of(y, len(y) // 480 + 1); at = 0
            for d, m in zip(map(float, sc['duration'].split()), map(int, sc['note_pitch'].split())):
                if m: z = f[int((at + d * .4) * 50): max(int((at + d * .4) * 50) + 1, int((at + d * .9) * 50))]; z = z[z > 0]; off.append(abs(69 + 12 * np.log2(np.median(z) / 440) - m) if len(z) else 9)
                at += d
        q = self.a.forward([dict(path=torch.tensor(y).float()[None], sample_rate=24000)])[0] if self.a else {}
        return dict(words=round(hit, 2), tune=round(float(np.mean([x < .6 for x in off])), 2) if off else None, **{k: round(float(v), 2) for k, v in q.items()}, heard=' '.join(got))
def audition(jobs, out):
    """Tries every singer on the same few lines"""
    os.makedirs(out, exist_ok=True); A, J = Singer(), Judge(); L = json.load(open(jobs)); seen = set(); pick = lambda f, n: [j for j in L if f(j) and not (j['score']['text'] in seen or seen.add(j['score']['text']))][:n]
    sung = pick(lambda j: not j['rap'] and j['who'] == 'juno', 3); rap = pick(lambda j: j['rap'] and j['who'] == 'kit', 2); R = []
    for s in sorted(x[:-5] for x in os.listdir(f'{SMP}/ready') if x.endswith('.json')):
        man = s[0] == 'm'; tests = [(j, 'score', -12 if man else 0) for j in sung] if 'spoken' not in s else []; tests += [(j, c, 0 if man else 9) for j in rap for c in ('score', 'melody')]
        for j, c, sh in tests:
            sc = json.loads(json.dumps(j['score'])); sc['note_pitch'] = ' '.join(str(int(x) + sh if int(x) else 0) for x in sc['note_pitch'].split()); sc['f0'] = ' '.join(f'{float(x) * 2 ** (sh / 12):.1f}' for x in sc['f0'].split()); y = A.sing(sc, s, 1, c); q = J(y, sc, not j['rap']); r = dict(sample=s, rap=j['rap'], control=c, text=j['score']['text'], **q); R.append(r)
            f = f"{s}-{'rap' if j['rap'] else 'sing'}-{c}-{j['key'][:4]}"; sf.write(f'{out}/{f}.ogg', y, 24000); print(json.dumps(r), flush=True)
    json.dump(R, open(f'{out}/results.json', 'w'))
def sing(jobs, out, cast):
    os.makedirs(out, exist_ok=True); A = Singer(); C = json.loads(cast)
    for j in json.load(open(jobs)):
        f = f"{out}/{j['key']}.ogg"
        if os.path.exists(f): continue
        c = C[j['who']]; k = 'rap' if j['rap'] else 'sing'; y = A.sing(j['score'], c[k], j['seed'], c.get(k + '_control', 'score')); sf.write(f, y, 24000)
    print('sung', len(os.listdir(out)), flush=True)
if __name__ == '__main__': {'prompts': prompts, 'audition': audition, 'sing': sing}[sys.argv[1]](*sys.argv[2:])
