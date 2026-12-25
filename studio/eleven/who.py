"""Who is really singing? python3 studio/eleven/who.py [song ids]
ElevenMusic is asked for four voices, but often gives one man all the men's verses, or a man a verse written for Juno. This listens to the finished songs in audio/ and prints each part with the fox shown and what was heard.
 Hz      the middle note. Low male rap is about 90 to 160, but a loud man reaches 250, so this alone can't tell a man from a woman
 woman   0 to 1, from the sound of the voice. Trained on parts of the first seven songs that are clearly a man or a woman (SURE), and right on 81 of 86 lines when tested on songs it hadn't been trained on. Around 0.5 means it can't tell
 like    the other parts of the same song with the same voice (0.9 or more)
Needs numpy scipy scikit-learn torch torchcrepe resemblyzer librosa onnxruntime, and Kim_Vocal_2.onnx next to where it is run (github.com/TRvlvr/model_repo/releases, all_public_uvr_models). Takes about 4 minutes a song. Work is kept in ./who/."""
import json, os, subprocess, sys, warnings, numpy as np; warnings.filterwarnings('ignore')
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); KEEP = 'who'; raw = open(os.path.join(ROOT, 'album.js')).read(); ALBUM = {a['id']: a for a in json.loads(raw[raw.index('['):raw.rindex(';')]) if a.get('eleven')}
MEN = [('teeth-and-neon', 5, 34), ('static', 10, 26), ('static', 94, 112), ('static', 148, 160), ('matchstick', 18, 60), ('matchstick', 100, 111), ('no-signal', 77, 88)]
WOMEN = [('teeth-and-neon', 38, 52), ('teeth-and-neon', 104, 118), ('teeth-and-neon', 131, 146), ('static', 43, 58), ('static', 123, 133), ('paper-crown', 146, 158), ('no-signal', 11, 22), ('no-signal', 121, 143), ('matchstick', 61, 80)]

def voice(id):
    """The singing without the band, 44.1 kHz mono"""
    f = f'{KEEP}/{id}.npy'
    if os.path.exists(f): return np.load(f)
    import onnxruntime as ort, torch
    N, H, F, TT = 7680, 1024, 3072, 256; S = ort.InferenceSession('Kim_Vocal_2.onnx', providers=['CPUExecutionProvider']); inp = S.get_inputs()[0].name; W = torch.hann_window(N); trim = N // 2; chunk = H * (TT - 1); gen = chunk - 2 * trim
    y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.path.join(ROOT, 'audio', id + '.mp3'), '-f', 'f32le', '-ac', '2', '-ar', '44100', '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, 2).T; n = y.shape[1]; pad = gen - n % gen; m = np.concatenate([np.zeros((2, trim), 'f4'), y, np.zeros((2, pad + trim), 'f4')], 1); out = []
    for i in range(0, n + pad, gen):
        X = torch.view_as_real(torch.stft(torch.from_numpy(m[:, i:i + chunk].copy()), N, H, window=W, center=True, return_complex=True)).permute(0, 3, 1, 2).reshape(1, 4, N // 2 + 1, TT)[:, :, :F].clone(); X[:, :, :3] = 0
        Y = torch.cat([torch.from_numpy(S.run(None, {inp: X.numpy()})[0]), torch.zeros(1, 4, N // 2 + 1 - F, TT)], 2).reshape(2, 2, N // 2 + 1, TT).permute(0, 2, 3, 1).contiguous(); out.append(torch.istft(torch.view_as_complex(Y), N, H, window=W, center=True, length=chunk)[:, trim:-trim].numpy())
    v = (np.concatenate(out, 1)[:, :n]).mean(0).astype('f4'); np.save(f, v); return v

def listen(id):
    """For each line, its middle note and a fingerprint of the voice"""
    f = f'{KEEP}/{id}.json'
    if os.path.exists(f): return json.load(open(f))
    import librosa, torch, torchcrepe; load = torch.load; torch.load = lambda *a, **k: load(*a, **{**k, 'weights_only': False})  # the weights come inside the resemblyzer package
    from resemblyzer import VoiceEncoder
    E = VoiceEncoder('cpu', verbose=False); torch.load = load; v = librosa.resample(voice(id), orig_sr=44100, target_sr=16000); hz, sure = (x[0].numpy() for x in torchcrepe.predict(torch.from_numpy(v)[None], 16000, 160, 60, 900, 'tiny', batch_size=1024, device='cpu', return_periodicity=True)); out = []
    for w in ALBUM[id]['words']:
        s = v[int(w['t'] * 16000):int(w['e'] * 16000)]; q = hz[int(w['t'] * 100):int(w['e'] * 100)][sure[int(w['t'] * 100):int(w['e'] * 100)] > 0.5]; s = s / (np.abs(s).max() + 1e-6) * 0.7; s = np.tile(s, int(np.ceil(27200 / len(s)))) if len(s) < 27200 else s
        out.append(dict(t=w['t'], hz=float(np.median(q)) if len(q) > 5 else 0, print=E.embed_utterance(s.astype('f4')).tolist()))
    json.dump(out, open(f, 'w')); return out

if __name__ == '__main__':
    from sklearn.linear_model import LogisticRegression
    os.makedirs(KEEP, exist_ok=True); unit = lambda v: np.array(v) / np.linalg.norm(v); X, y = [], []
    for k, spans in enumerate((MEN, WOMEN)):
        for id, a, b in spans: got = [unit(l['print']) for l in listen(id) if a <= l['t'] < b]; X += got; y += [k] * len(got)
    judge = LogisticRegression(C=10, class_weight='balanced').fit(X, y)
    for id in sys.argv[1:] or ALBUM:
        parts = []
        for w, l in zip(ALBUM[id]['words'], listen(id)):
            who = '+'.join([w['who'], *w.get('with', [])]); sec = ALBUM[id]['secs'][w['s']][0]; new = not parts or parts[-1]['who'] != who or parts[-1]['sec'] != sec
            if new: parts.append(dict(who=who, sec=sec, t=w['t'], text=w['text'], l=[]))
            parts[-1]['l'].append(l)
        P = [unit(np.mean([unit(l['print']) for l in p['l']], 0)) for p in parts]; print('\n' + id)
        for i, p in enumerate(parts): hz = [l['hz'] for l in p['l'] if l['hz']]; print(f"  {p['t']:6.1f}s {p['sec'][:12]:12} {p['who']:10} {np.median(hz) if hz else 0:4.0f} Hz  woman {judge.predict_proba(P[i][None])[0, 1]:.2f}  like {', '.join(f'''{q['t']:.0f}s''' for j, q in enumerate(parts) if j != i and P[i] @ P[j] >= 0.9) or '-':22} {p['text'][:34]}")
