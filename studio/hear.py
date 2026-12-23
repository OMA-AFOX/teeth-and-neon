"""Asks a speech recogniser what it hears, line by line, as a check that the words are clear."""
import sys, json, glob, re, numpy as np, sherpa_onnx, difflib
from scipy.signal import resample_poly
import singer as S
e = glob.glob(S.KOK + '/**/base.en-encoder.int8.onnx', recursive=True)[0]; R = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=e, decoder=e.replace('encoder', 'decoder'), tokens=e.replace('encoder.int8.onnx', 'tokens.txt'), num_threads=2)
def say(x): s = R.create_stream(); y = resample_poly(x, 160, 441); s.accept_waveform(16000, (y / (np.abs(y).max() + 1e-6) * .6).astype('f4')); R.decode_stream(s); return s.result.text.strip()
for id in sys.argv[1:]:
    J = json.load(open(f'/tmp/tn/{id}.json')); d = np.load(f'/tmp/tn/{id}-dry.npy').mean(1).astype('f8'); tot = hit = 0; seen = set()
    for w in J['words']:
        if w['text'] in seen: continue
        seen.add(w['text']); a, b = int(max(0, w['t'] - .3) * 44100), int((w['e'] + .25) * 44100); h = say(d[a:b]); A, H = S.plain(w['text']), S.plain(h); k = sum(m.size for m in difflib.SequenceMatcher(None, A, H).get_matching_blocks()); tot += len(A); hit += k
        if k / len(A) < .7: print(f"   {w['who']:5} {w['text']}  ->  {h}")
    print(id, f'{hit}/{tot} words heard', round(hit / tot * 100), '%', flush=True)
