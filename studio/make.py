"""python3 make.py [song ids]   renders each song with vocals and without, and writes album.js for the player"""
import sys, json, os, time, numpy as np, band as B, songs, human
OUT = os.path.join(B.HERE, '..', 'audio'); os.makedirs(OUT, exist_ok=True); os.makedirs('/tmp/tn', exist_ok=True)
def one(T, quick=False):
    t0 = time.time(); B.CACHE.clear(); x, info = B.render(T); y = B.master(x, T.get('loud', -9.8)); p = info['parts']; g = lambda a: 10 * np.log10((a ** 2).mean() + 1e-12)
    print(T['id'], 'parts dB', {k: round(g(v) - g(x), 1) for k, v in p.items()}, 'tone', B.bands(y), 'loud', round(B.loud(y), 1), 'peak', round(float(np.abs(y).max()), 2), round(time.time() - t0), 's', flush=True); np.save(f'/tmp/tn/{T["id"]}-dry.npy', info['dry'].astype('f4')); np.save(f'/tmp/tn/{T["id"]}.npy', y.astype('f4'))
    if not quick:
        i = [s['id'] for s in songs.SONGS].index(T['id']) + 1; tags = (f"title={T['name']}", 'artist=Arthur Fox', 'album=Teeth & Neon', f'track={i}/10'); B.save(f'{OUT}/{T["id"]}.mp3', y, '160k', tags); z, _ = B.render(T, vocals=False); z = B.master(z, T.get('loud', -9.8) - .6); B.save(f'{OUT}/{T["id"]}-instrumental.mp3', z, '128k', (tags[0] + ' (instrumental)',) + tags[1:])
    h = int(B.SR / 20); e = np.sqrt((y[: len(y) // h * h].mean(1).reshape(-1, h) ** 2).mean(1)); lo = np.sqrt((B.filt(y.mean(1), None, 140)[: len(y) // h * h].reshape(-1, h) ** 2).mean(1)); q = lambda a: ''.join(chr(48 + int(min(42, v / (a.max() + 1e-9) * 42))) for v in a)
    json.dump(dict(id=T['id'], words=[{k: v for k, v in w.items()} for w in info['words']], secs=info['secs'], bar=info['bar'], bpm=T['bpm'], length=round(len(y) / B.SR, 2), e=q(e), lo=q(lo)), open(f'/tmp/tn/{T["id"]}.json', 'w')); return y
if __name__ == '__main__':
    quick = '-q' in sys.argv; ids = [a for a in sys.argv[1:] if a[0] != '-']
    for T in songs.SONGS:
        if ids and T['id'] not in ids: continue
        if human.MODE == 'list': B.render(dict(T, form=[{k: v for k, v in s.items() if k in ('name', 'bars', 'chords', 'loop', 'up', 'big', 'vox')} for s in T['form']])); human.save(T['id'])
        else: one(T, quick); print('   lines without the new voice:', len(human.missing)) if human.missing else None
