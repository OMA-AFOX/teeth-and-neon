"""Turns finished ElevenMusic songs into the album: python3 studio/eleven/build.py <folder of downloads>

Name each download after its song id (teeth-and-neon.mp3, loud-mouth.wav ...) or keep ElevenMusic's name, as long as it starts with the song's title.
Writes audio/<id>.mp3 for each and ../../album.js, which tells the player who sings each word and when, where each section starts, and how loud every moment is.
Songs with no download keep what they have in album.js. --preview fills in made-up loudness for them instead, to look at the timing before the audio is there."""
import json, os, re, subprocess, sys, numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); SR = 44100; LOUD = -11
load = lambda f: json.load(open(os.path.join(HERE, f)))
SONGS, TAKES, PICKS = load('songs.json'), load('takes.json'), load('picks.json')
plain = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower().replace('’', "'").replace('-', ' ')).strip()
# The player dances by section name, so ElevenMusic's names become the ones player.js knows
NAMES = {'Pre-Chorus': 'Pre', 'Final Chorus': 'Last chorus', 'Last Drop': 'Last drop', 'Dance Break': 'Dance', 'Brass Solo': 'Brass', 'Guitar Solo': 'Solo'}
OWN = {'kerosene': {'Bridge': 'Meltdown', 'Breakdown': 'Quiet'}, 'paper-crown': {'Verse 2': 'Verse 1', 'Verse 3': 'Verse 2', 'Verse 4': 'Verse 2'}}
MINE = {'loud mouth what you gonna do': ['all'], 'loud mouth turn the silence blue': ['all'], 'hey hey hey': ['all']}

def lines(song, take):
    """Each sung line with its singer and the start of every word. Words ElevenMusic left out have no length, so they go."""
    words = [w.rsplit('|', 2) for w in take['words']]; words = [(w, int(a) / 1000, int(b) / 1000) for w, a, b in words]; out, at, known = [], 0, [(plain(l[0]), l[1:]) for l in SONGS[song]['lines']]; total = sum(1 for s in take['sections'] for l in s['lyrics'].split('/') if l and l[0] != '{'); n = 0
    for k, s in enumerate(take['sections']):
        for text in s['lyrics'].split('/'):
            if not text or text[0] == '{': continue
            m = len(text.split()); got = words[at:at + m]; at += m
            assert plain(' '.join(w for w, _, _ in got)) == plain(text), (song, text, got)
            same = [(abs(i / len(known) - n / total), who) for i, (t, who) in enumerate(known) if t == plain(text)]; who = min(same, key=lambda x: x[0])[1] if same else MINE[plain(text)]; n += 1
            sung = [i for i, (_, a, b) in enumerate(got) if b - a > 0.021]
            if len(sung) < m / 2: print(f'  {song}: not sung: {text}'); continue
            gone = [i for i in range(m) if i not in sung]; keep = sung if len(gone) > 1 else range(m); got = [got[i] for i in keep]  # one silent word is just a slip of the timing; more were skipped
            for i in range(len(got) - 2, -1, -1):  # breaths and long gaps can be counted into a word, so no start may pass the next
                if got[i][1] > got[i + 1][1]: got[i] = (got[i][0], got[i + 1][1], got[i][2])
            if len(got) < m: print(f'  {song}: partly sung: {text} -> {" ".join(w for w, _, _ in got)}')
            d = dict(t=round(got[0][1], 2), e=round(max(b for _, _, b in got), 2), who=who[0], text=' '.join(w for w, _, _ in got).replace("'", '’'), w=[round(a, 2) for _, a, _ in got], s=k)
            if len(who) > 1: d['with'] = who[1]
            out.append(d)
    assert at == len(words), (song, at, len(words)); return out

def beats(x, bpm, starts=()):
    """The first downbeat and the exact bar length: tries every tempo within 1% and every starting point against where sounds begin.
    The downbeat is the one with the bass, the chord changes and the planned section starts on it."""
    near = lambda p, b: 5 * float(np.mean([np.cos((s - lag - p) / (4 * b) * 2 * np.pi) for s in starts])) if len(starts) else 0
    m = x.mean(1); hop, n = 441, 2048; F = np.lib.stride_tricks.sliding_window_view(m, n)[::hop] * np.hanning(n); S = np.log1p(30 * np.abs(np.fft.rfft(F, axis=1)[:, :420])); d = np.maximum(np.diff(S, axis=0), 0); o = d.mean(1); o -= np.convolve(o, np.ones(60) / 60, 'same'); o = maximum_filter1d(np.maximum(o, 0), 3); low = np.maximum(np.diff(S[:, :8].mean(1)), 0); lag = n / 2 / SR + 0.005
    score = lambda b, p, z=o, step=1: z[np.minimum(len(z) - 1, np.round((np.arange(p, len(z) / 100 - 0.1, b * step)) * 100).astype(int))].mean(); best = max(((score(60 / t, p), t, p) for t in bpm * np.linspace(0.99, 1.01, 401) for p in np.arange(0, 60 / t, 0.02)), key=lambda q: q[0]); _, t, p = best; b = 60 / t; _, p = max((score(b, q), q) for q in np.arange(p - 0.03, p + 0.031, 0.005) if q >= 0) if p > 0.03 else best[::2]
    chroma = S[:, 5:200]; change = np.r_[np.zeros(10), np.abs(chroma[20:] - chroma[:-20]).mean(1), np.zeros(9)][: len(low)]; step = lambda k: p + k * b / 2; q = lambda k: score(b, step(k), change, 4) / change.mean() + score(b, step(k), low, 4) / low.mean() + score(b, step(k), o, 1) / o.mean() * 0.5 + near(step(k), b); tried = [round(float(q(j)), 2) for j in range(8)]; p = step(int(np.argmax(tried))); drift = []
    for a in range(0, int(len(o) / 100) - 20, 20):  # does the beat hold still all the way through?
        z = np.zeros_like(o); z[a * 100:(a + 20) * 100] = o[a * 100:(a + 20) * 100]; c = [(score(b, p + e, z), e) for e in np.arange(-0.12, 0.121, 0.01) if p + e >= 0]; drift.append(round(float(max(c)[1]), 2))
    return (p + lag) % (4 * b), 4 * b, t, drift, tried

def read(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, 2)
def level(f): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
def shape(y):
    h = SR // 20; n = len(y) // h; q = lambda a: ''.join(chr(48 + int(min(42, v / (a.max() + 1e-9) * 42))) for v in a); r = lambda z: np.sqrt((z[: n * h].reshape(-1, h) ** 2).mean(1)); return q(r(y.mean(1))), q(r(sosfilt(butter(4, 140, fs=SR, output='sos'), y.mean(1))))

def main(folder, preview):
    raw = open(os.path.join(ROOT, 'album.js')).read(); old = {a['id']: a for a in json.loads(raw[raw.index('['):raw.rindex(';')])}; files = os.listdir(folder) if folder else []; out = []
    for i, (id, song) in enumerate(SONGS.items()):
        take = next(t for t in TAKES if t['share'] == PICKS[id]); f = next((os.path.join(folder, x) for x in sorted(files) if re.search(r'\.(mp3|wav|m4a|flac)$', x, re.I) and 'instrumental' not in x.lower() and re.sub(r'[^a-z]', '', x.lower()).startswith((id.replace('-', ''), re.sub(r'[^a-z]', '', song['name'].lower())))), None)
        if not f and not preview: out.append(old[id]); print(id, 'kept as it was'); continue
        words = lines(id, take); bar = 240 / song['bpm']; off = 0; inst = None; length = take['ms'] / 1000
        if f:
            to = os.path.join(ROOT, 'audio', id + '.mp3'); gain = LOUD - level(f)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vn', '-map_metadata', '-1', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.89:level=false', '-ar', str(SR), '-b:a', '192k', '-metadata', f'title={song["name"]}', '-metadata', 'artist=Arthur Fox', '-metadata', 'album=Teeth & Neon', '-metadata', f'track={i + 1}/10', '-metadata', 'comment=Made with ElevenMusic', to], check=True)
            inst = next((os.path.join(folder, x) for x in files if x.lower().startswith(id + '-instrumental')), None)  # optional: turns on the player's Vocals button for this song
            if inst: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', inst, '-vn', '-map_metadata', '-1', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.89:level=false', '-ar', str(SR), '-b:a', '160k', to[:-4] + '-instrumental.mp3'], check=True)
            y = read(to); length = round(len(y) / SR, 2); off, bar, bpm, drift, sure = beats(y, song['bpm'], np.cumsum([s['ms'] / 1000 for s in take['sections']])[:-1]); e, lo = shape(y); print(f'{id}: {length}s, {bpm:.2f} bpm, first downbeat {off:.2f}s, gain {gain:+.1f} dB, drift every 20s {drift}, downbeat scores {sure}')
            if abs(length - take['ms'] / 1000) > 2: print(f'  WARNING: this file is {length}s but take {take["take"]} is {take["ms"] / 1000}s. Is it the other take?')
        else:
            t = np.arange(int(length * 20)) / 20; q = lambda v: ''.join(chr(48 + int(x)) for x in v); k = (t / bar * 4) % 1; e, lo = q(24 + 12 * (1 - k)), q(34 * (1 - k) ** 2)
        secs, at = [], 0
        for k, s in enumerate(take['sections']):
            tag = s['tag'].strip('[]'); name = OWN.get(id, {}).get(tag) or NAMES.get(tag, tag); b = (at - off) / bar; b = round(b) if f and k else round(b, 2)  # sections change on a bar line
            if k and secs[-1][0] == name: secs[-1][3].append(k)
            else: secs.append([name, b, 0, [k]])
            at += s['ms'] / 1000
        for a, b in zip(secs, secs[1:] + [[0, (length - off) / bar]]): a[2] = round(b[1] - a[1], 2)
        for w in words: w['s'] = next(j for j, s in enumerate(secs) if w['s'] in s[3])
        out.append(dict(id=id, **{k: song[k] for k in ('name', 'feel', 'about', 'hot', 'bpm')}, bar=round(bar, 5), off=round(off, 3), length=length, **({'inst': 1} if inst else {}), secs=[s[:3] for s in secs], words=words, e=e, lo=lo))
    open(os.path.join(ROOT, 'album.js'), 'w').write('// Made by studio/eleven/build.py\nexport const ALBUM = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('},{"id"', '},\n{"id"') + ';\n'); print(len(out), 'songs')
if __name__ == '__main__': a = [x for x in sys.argv[1:] if x[:2] != '--']; main(a[0] if a else None, '--preview' in sys.argv)
