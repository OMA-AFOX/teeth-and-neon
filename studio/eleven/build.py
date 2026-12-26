"""Turns finished ElevenMusic songs into the album: python3 studio/eleven/build.py <folder of downloads>

Name each download after its song id (teeth-and-neon.mp3, loud-mouth.wav ...) or keep ElevenMusic's name, as long as it starts with the song's title.
Writes audio/<id>.mp3 for each and ../../album.js, which tells the player who sings each word and when, where each section starts, and how loud every moment is.
Songs with no download keep what they have in album.js, so new songs can go in a few at a time.
--cast only changes who sings each line, from songs.json, and leaves the sound and timing alone.
--preview writes album-preview.js instead, with made-up loudness, to look at every new song's timing before its audio is there. See check.py."""
import json, os, re, subprocess, sys, numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); SR = 44100; LOUD = -11
load = lambda f: json.load(open(os.path.join(HERE, f)))
SONGS, TAKES, PICKS = load('songs.json'), load('takes.json'), load('picks.json')
plain = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower().replace('’', "'").replace('-', ' ')).strip()
# The player dances by section name, so ElevenMusic's names become the ones player.js knows
NAMES = {'Pre-Chorus': 'Pre', 'Final Chorus': 'Last chorus', 'Last Drop': 'Last drop', 'Dance Break': 'Dance', 'Drum Break': 'Break', 'Brass Solo': 'Brass', 'Guitar Solo': 'Solo'}
OWN = {'kerosene': {'Bridge': 'Meltdown', 'Breakdown': 'Quiet'}, 'paper-crown': {'Verse 2': 'Verse 1', 'Verse 3': 'Verse 2', 'Verse 4': 'Verse 2'}}
MINE = {'loud mouth what you gonna do': ['ash', ['juno']], 'loud mouth turn the silence blue': ['ash', ['juno']], 'hey hey hey': ['all']}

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
    """The time of every downbeat. First finds the one tempo, within 1% of the one asked for, that best fits where sounds begin, then lets each beat move a little to follow the playing.
    The downbeat is the one with the bass, the chord changes and the planned section starts on it."""
    m = x.mean(1); hop, n = 441, 2048; F = np.lib.stride_tricks.sliding_window_view(m, n)[::hop] * np.hanning(n); S = np.log1p(30 * np.abs(np.fft.rfft(F, axis=1)[:, :420])); lag = n / 2 / SR + 0.005; end = len(m) / SR
    d = np.maximum(np.diff(S, axis=0), 0); o = d.mean(1); o -= np.convolve(o, np.ones(60) / 60, 'same'); o = maximum_filter1d(np.maximum(o, 0), 3); low = np.maximum(np.diff(S[:, :8].mean(1)), 0); chroma = S[:, 5:200]; change = np.r_[np.zeros(10), np.abs(chroma[20:] - chroma[:-20]).mean(1), np.zeros(9)][: len(low)]; N = len(o)
    at = lambda z, t: z[np.clip(np.round(np.asarray(t) * 100).astype(int), 0, N - 1)].mean(); b, p = max(((at(o, np.arange(p, N / 100 - 0.1, 60 / t)), 60 / t, p) for t in bpm * np.linspace(0.99, 1.01, 401) for p in np.arange(0, 60 / t, 0.02)), key=lambda q: q[0])[1:]
    count = int(end / b) + 8; z = np.minimum(o / (o.std() + 1e-9), 4) + 0.5 * np.minimum(low / (low.std() + 1e-9), 4); line = lambda q: p + b * np.asarray(q, float)
    # does the tempo wander? Follow it beat by beat, taking the strongest path whose spacing stays close to one beat, and use that only if it fits clearly better than the steady tempo
    P = b * 100; back = np.arange(int(P * 0.85), int(P * 1.15) + 1); cost = -2000 * np.log(back / P) ** 2; best, prev = z.copy(), np.full(N, -1)
    for i in range(back[-1], N): c = best[i - back] + cost; j = int(np.argmax(c)); best[i] = z[i] + c[j]; prev[i] = i - back[j]
    i = N - 1 - int(np.argmax(best[::-1][: int(P)])); path = []
    while i >= 0: path.append(i / 100); i = prev[i]
    path = np.array(path[::-1]); k = np.arange(len(path)); fit = np.polyval(np.polyfit(k, path, 1), k); path = fit + np.convolve(np.pad(path - fit, 8, mode='edge'), np.ones(17) / 17, 'valid'); gain = float(at(z, path) / at(z, line(np.arange(int((N / 100 - p) / b))))); steady = gain < 1.3
    if not steady: line = lambda q: np.interp(q, k, path) + np.minimum(0, np.asarray(q)) * b + np.maximum(0, np.asarray(q) - k[-1]) * b
    starts = [t * bpm * b / 60 for t in starts]  # a song played slightly slower than asked reaches its sections slightly later
    near = lambda bars: 5 * float(np.mean([np.cos(2 * np.pi * np.interp(t - lag, bars, np.arange(len(bars)))) for t in starts if bars[0] < t - lag < bars[-1]] or [0]))
    tried = []
    for h in range(8): bars = line(np.arange(h / 2 - 4, count, 4)); inside = bars[(bars >= 0) & (bars < N / 100 - 0.1)]; full = line(np.arange(h / 2 - 4, count, 1)); full = full[(full >= 0) & (full < N / 100 - 0.1)]; tried.append(2 * np.log2(at(change, inside) / change.mean() + 0.1) + 2 * np.log2(at(low, inside) / low.mean() + 0.1) + np.log2(at(o, full) / o.mean() + 0.1) + near(bars))
    bars = line(np.arange(int(np.argmax(tried)) / 2 - 4, count, 4)) + lag; first = int(np.argmax(bars >= -0.03)); bars = bars[first:]; return [float(v) for v in bars[: int(np.argmax(bars >= end)) + 1 if (bars >= end).any() else None]], steady, gain, tried

def read(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, 'f4').reshape(-1, 2)
def level(f): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-hide_banner', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
def shape(y):
    h = SR // 20; n = len(y) // h; q = lambda a: ''.join(chr(48 + int(min(42, v / (a.max() + 1e-9) * 42))) for v in a); r = lambda z: np.sqrt((z[: n * h].reshape(-1, h) ** 2).mean(1)); return q(r(y.mean(1))), q(r(sosfilt(butter(4, 140, fs=SR, output='sos'), y.mean(1))))

def cast():
    f = os.path.join(ROOT, 'album.js'); raw = open(f).read(); album = json.loads(raw[raw.index('['):raw.rindex(';')])
    for a in album:
        if not a.get('eleven'): continue
        new = lines(a['id'], next(t for t in TAKES if t['share'] == PICKS[a['id']])); assert len(new) == len(a['words']), a['id']; n = 0
        for w, l in zip(a['words'], new):
            assert w['text'] == l['text'], (a['id'], w['text'], l['text']); n += (w['who'], w.get('with')) != (l['who'], l.get('with')); w['who'] = l['who']; w.pop('with', 0)
            if 'with' in l: w['with'] = l['with']
        print(a['id'], n, 'lines changed singer')
    save(album, f)
def save(album, f): open(f, 'w').write('// Made by studio/eleven/build.py\nexport const ALBUM = ' + json.dumps(album, ensure_ascii=False, separators=(',', ':')).replace('},{"id"', '},\n{"id"') + ';\n')

def main(folder, preview):
    raw = open(os.path.join(ROOT, 'album.js')).read(); old = {a['id']: a for a in json.loads(raw[raw.index('['):raw.rindex(';')])}; files = os.listdir(folder) if folder else []; out = []
    for i, (id, song) in enumerate(SONGS.items()):
        take = next(t for t in TAKES if t['share'] == PICKS[id]); f = next((os.path.join(folder, x) for x in sorted(files) if re.search(r'\.(mp3|wav|m4a|flac)$', x, re.I) and 'instrumental' not in x.lower() and re.sub(r'[^a-z]', '', x.lower()).startswith((id.replace('-', ''), re.sub(r'[^a-z]', '', song['name'].lower())))), None)
        if not f and not preview: out.append(old[id]); print(id, 'kept as it was'); continue
        words = lines(id, take); bar = 240 / song['bpm']; inst = None; length = take['ms'] / 1000
        if f:
            to = os.path.join(ROOT, 'audio', id + '.mp3'); gain = LOUD - level(f)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vn', '-map_metadata', '-1', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.89:level=false', '-ar', str(SR), '-b:a', '192k', '-metadata', f'title={song["name"]}', '-metadata', 'artist=Arthur Fox', '-metadata', 'album=Teeth & Neon', '-metadata', f'track={i + 1}/10', '-metadata', 'comment=Made with ElevenMusic', to], check=True)
            inst = next((os.path.join(folder, x) for x in files if x.lower().startswith(id + '-instrumental')), None)  # optional: turns on the player's Vocals button for this song
            if inst: subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', inst, '-vn', '-map_metadata', '-1', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.89:level=false', '-ar', str(SR), '-b:a', '160k', to[:-4] + '-instrumental.mp3'], check=True)
            y = read(to); length = round(len(y) / SR, 2); bars, steady, wander, sure = beats(y, song['bpm'], np.cumsum([s['ms'] / 1000 for s in take['sections']])[:-1]); e, lo = shape(y); bar = float(np.median(np.diff(bars))); a, b = sorted(sure)[-2:]
            if song.get('nudge'): bars = [v + song['nudge'] * bar / 4 for v in bars]
            for t, n in song.get('skips', []): bars = [v for v in bars if v < t - 0.1] + [v - n * bar / 4 for v in bars if v - n * bar / 4 >= t - 0.1]  # the band drops n beats here
            print(f'{id}: {length}s, {240 / bar:.2f} bpm, first downbeat {bars[0]:.2f}s, gain {gain:+.1f} dB, {"steady tempo" if steady else "the tempo wanders, following it bar by bar"} ({wander:.2f}), downbeat scores {[round(float(v), 1) for v in sure]}')
            if b - a < 1.5 and 'nudge' not in song: print(f'  CHECK: the downbeat could also be {(sure.index(a) - sure.index(b)) / 2:+.1f} beats away. If the foxes look off the beat, set "nudge" to that for {id} in songs.json')
            if abs(length - take['ms'] / 1000) > 2: print(f'  WARNING: this file is {length}s but take {take["take"]} is {take["ms"] / 1000}s. Is it the other take?')
        else:
            bars, steady = [i * bar for i in range(int(length / bar) + 2)], True; t = np.arange(int(length * 20)) / 20; q = lambda v: ''.join(chr(48 + int(x)) for x in v); k = (t / bar * 4) % 1; e, lo = q(24 + 12 * (1 - k)), q(34 * (1 - k) ** 2)
        secs, at = [], 0
        pace = bar * song['bpm'] / 240
        for k, s in enumerate(take['sections']):
            tag = s['tag'].strip('[]'); name = OWN.get(id, {}).get(tag) or NAMES.get(tag, tag); b = float(np.interp(at * pace, bars, range(len(bars)))); b = 0 if not k else round(b) + (k in song.get('later', [])) if f else round(b, 2); begin = 0 if not k else float(np.interp(b, range(len(bars)), bars))  # sections change on a bar line. later: numbers of the sections that begin a bar after the plan's nearest one
            if k and secs[-1][0] == name: secs[-1][4].append(k)
            else: secs.append([name, b, 0, round(begin, 2), [k]])
            at += s['ms'] / 1000
        for a, b in zip(secs, secs[1:] + [[0, (length - bars[0]) / bar]]): a[2] = round(b[1] - a[1], 2)
        for w in words: w['s'] = next(j for j, s in enumerate(secs) if w['s'] in s[4])
        out.append(dict(id=id, **{k: song[k] for k in ('name', 'feel', 'about', 'hot', 'bpm')}, bar=round(bar, 5), off=round(bars[0], 3), **({} if steady else {'grid': [round(v, 2) for v in bars]}), length=length, eleven=1, **({'skips': song['skips']} if song.get('skips') and f else {}), **({'inst': 1} if inst else {}), secs=[s[:4] for s in secs], words=words, e=e, lo=lo))
    save(out, os.path.join(ROOT, 'album-preview.js' if preview else 'album.js')); print(len(out), 'songs')
if __name__ == '__main__': a = [x for x in sys.argv[1:] if x[:2] != '--']; cast() if '--cast' in sys.argv else main(a[0] if a else None, '--preview' in sys.argv)
