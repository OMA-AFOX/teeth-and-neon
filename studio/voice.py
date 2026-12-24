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
def prompts():
    from pocketsphinx import Decoder
    text = 'row row row your boat gently down the stream merrily merrily merrily merrily life is but a dream'.split(); os.makedirs(f'{SMP}/ready', exist_ok=True)
    for f in sorted(os.listdir(SMP)):
        if not f.endswith('.wav'): continue
        x, sr = sf.read(f'{SMP}/{f}'); x = x.mean(1) if x.ndim > 1 else x; from math import gcd; g = gcd(sr, 24000); x = resample_poly(x, 24000 // g, sr // g); x /= np.abs(x).max() + 1e-9; x *= .7
        d = Decoder(samprate=16000, bestpath=False, loglevel='FATAL'); b = (resample_poly(x, 2, 3) * 30000).astype('<i2').tobytes()
        try:
            d.set_align_text(' '.join(text)); d.start_utt(); d.process_raw(b, full_utt=True); d.end_utt(); d.set_alignment(); d.start_utt(); d.process_raw(b, full_utt=True); d.end_utt(); W = [w for w in d.get_alignment() if not w.name.startswith(('<', '['))]; assert len(W) == len(text)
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
if __name__ == '__main__' and sys.argv[1] == 'prompts': prompts()
