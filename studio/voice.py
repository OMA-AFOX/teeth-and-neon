"""Sings the scores with SoulX-Singer. Run it from the SoulX-Singer folder on a machine with a graphics card.
  python voice.py prompts                 prepares each singer's sample from VocalSet
  python voice.py sing jobs.json outdir   sings every line"""
import sys, json, os, re, numpy as np, torch, soundfile as sf
from scipy.signal import resample_poly
SMP = os.environ.get('SAMPLES', '/w/samples')
WORDS = {'row': 'R-OW1', 'your': 'Y-AO1-R', 'boat': 'B-OW1-T', 'gently': 'JH-EH1-N-T-L-IY0', 'down': 'D-AW1-N', 'the': 'DH-AH0', 'stream': 'S-T-R-IY1-M', 'merrily': 'M-EH1-R-AH0-L-IY0', 'life': 'L-AY1-F', 'is': 'IH1-Z', 'but': 'B-AH1-T', 'a': 'AH0', 'dream': 'D-R-IY1-M'}
V = {'AA', 'AE', 'AH', 'AO', 'AW', 'AY', 'EH', 'ER', 'EY', 'IH', 'IY', 'OW', 'OY', 'UH', 'UW'}
def f0of(x, n):
    import pyworld as pw
    f, t = pw.harvest(x.astype('f8'), 24000, f0_floor=65, f0_ceil=800, frame_period=20.0); return np.concatenate([f, np.zeros(max(0, n - len(f)))])[:n]
def prompts():
    import torchaudio; from math import gcd; B = torchaudio.pipelines.WAV2VEC2_ASR_LARGE_960H; M = B.get_model().cuda().eval(); lab = {c: i for i, c in enumerate(B.get_labels())}; os.makedirs(f'{SMP}/ready', exist_ok=True)
    text = 'row row row your boat gently down the stream merrily merrily merrily merrily life is but a dream'.split(); chars = '|'.join(text).upper(); START = [chars[:i].count('|') for i in range(len(chars))]
    for f in sorted(os.listdir(SMP)):
        if not f.endswith('.wav'): continue
        x, sr = sf.read(f'{SMP}/{f}'); x = x.mean(1) if x.ndim > 1 else x; g = gcd(sr, 24000); x = resample_poly(x, 24000 // g, sr // g); x /= np.abs(x).max() + 1e-9; x *= .7; z16 = resample_poly(x, 2, 3).astype('f4')
        with torch.inference_mode(): em = torch.log_softmax(M(torch.tensor(z16)[None].cuda())[0], -1).cpu()
        al, sc = torchaudio.functional.forced_align(em, torch.tensor([[lab[c] for c in chars]]), blank=0); sp = torchaudio.functional.merge_tokens(al[0], sc[0].exp()); r = len(z16) / 16000 / em.shape[1]; good = float(np.mean([p.score for p in sp])); W = [[] for _ in text]
        for p, c, w in zip(sp, chars, START):
            if c != '|': W[w].append((c, p.start * r, p.end * r))
        n = 9; nxt = W[n][0][1]; T0 = max(0, W[0][0][1] - .2)
        def close(i): # a word lasts until its voice stops or the next word starts
            e, lim = W[i][-1][2], W[i + 1][0][1]
            while e < lim and np.sqrt((x[int(e * 24000): int((e + .03) * 24000)] ** 2).mean()) > .02: e += .02
            return min(e, lim)
        end = min(nxt, close(n - 1) + .15); y = x[int(T0 * 24000): int(end * 24000)]; T = len(y) / 24000; f0 = f0of(y, int(T * 50) + 1); ph, du, no, ty, tx = ['<SP>'], [], [0], [1], ['<SP>']; at = 0.0
        for i in range(n):
            a, e = W[i][0][1] - T0, close(i) - T0; cuts = [a] + ([W[i][3][1] - T0] if text[i] == 'gently' else []) + [e]; du.append(a - at)
            for k, (p, q) in enumerate(zip(cuts, cuts[1:])):
                v = f0[int((p + (q - p) * .3) * 50): int((p + (q - p) * .9) * 50) + 1]; v = v[v > 0]
                if k: du.append(p - at)
                at = p; ph.append('en_' + WORDS[text[i]]); no.append(int(round(69 + 12 * np.log2(np.median(v) / 440))) if len(v) else (no[-1] or 50)); ty.append(3 if k else 2); tx.append(text[i])
            gap = (W[i + 1][0][1] - T0 if i + 1 < n else T) - e
            if gap > .06: du.append(e - at); at = e; ph.append('<SP>'); no.append(0); ty.append(1); tx.append('<SP>')
        du.append(T - at); s = lambda a: ' '.join(map(str, a)); k = f[:-4]; assert len(du) == len(ph), (k, len(du), len(ph))
        if good < .3 or min(du) < 0 or T > 15: print(k, 'left out', round(good, 2), round(T, 1), flush=True); continue
        sf.write(f'{SMP}/ready/{k}.wav', y, 24000); json.dump(dict(index=k, language='English', time=[0, int(T * 1000)], duration=s(f'{q:.3f}' for q in du), text=s(tx), phoneme=s(ph), note_pitch=s(no), note_type=s(ty), f0=s(f'{q:.1f}' for q in f0)), open(f'{SMP}/ready/{k}.json', 'w')); print(k, round(good, 2), round(T, 1), 's notes', s(no), flush=True)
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
def hook(jobs, out, who, samples, seeds='4'):
    """Tries singers on every different line one fox sings, several takes each"""
    os.makedirs(out, exist_ok=True); A, J = Singer(), Judge(); L = {}; [L.setdefault(j['say'], j) for j in json.load(open(jobs)) if j['who'] == who and not j['rap'] and j['seed'] == 1]
    for s in samples.split(','):
        W = []; P = []; Q = []
        for t, j in L.items():
            R = [J(A.sing(j['score'], s, 11 + i), j['score']) for i in range(int(seeds))]; W.append([r['words'] for r in R]); P.append([r['tune'] for r in R]); Q.append([r.get('CE', 0) for r in R]); print('   ', s, t, W[-1], '|', R[int(np.argmin(W[-1]))]['heard'], flush=True)
        print('TOTAL', s, 'words', round(float(np.mean(W)), 2), 'best takes', round(float(np.mean([max(w) for w in W])), 2), 'tune', round(float(np.mean(P)), 2), 'quality', round(float(np.mean(Q)), 2), flush=True)
def sing(jobs, out, cast, takes='4'):
    """Sings every line. The lead takes are sung several times and the best one is kept"""
    os.makedirs(out, exist_ok=True); A = Singer(); C = json.loads(cast); J = Judge(); done = {}; got = []
    for j in json.load(open(jobs)):
        f = f"{out}/{j['key']}.ogg"
        if j['rap']: continue # rapper.py does these
        if os.path.exists(f): continue
        s = C[j['who']]['sing']; best = None
        for i in range(int(takes) if j['seed'] == 1 else 1):
            y = A.sing(j['score'], s, j['seed'] + i * 10)
            if j['seed'] != 1: best = (0, y); break
            q = J(y, j['score']); v = q['words'] * 2 + q['tune'] * 1.5 + q.get('CE', 5) * .15
            if best is None or v > best[0]: best = (v, y, q)
        sf.write(f, best[1], 24000)
        if len(best) > 2: got.append(best[2]['words']); print(j['who'], best[2]['words'], best[2]['tune'], '|', j['say'], '->', best[2]['heard'], flush=True)
    print('SUNG', len(os.listdir(out)), 'words', round(float(np.mean(got or [0])), 2), flush=True)
if __name__ == '__main__': {'prompts': prompts, 'audition': audition, 'hook': hook, 'sing': sing}[sys.argv[1]](*sys.argv[2:])
