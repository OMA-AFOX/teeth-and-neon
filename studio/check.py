import songs, singer as S, band as B, re
bad = 0
for T in songs.SONGS:
    st = 15 / T['bpm']; n = sum(s['bars'] for s in T['form']); print(f"{T['name']:24} {n:4} bars {int(n*16*st//60)}:{int(n*16*st%60):02}")
    at = 0; seen = set()
    for s in T['form']:
        for snd, pat, tune, *o in s.get('tune', []):
            a, b = len(B.hits(pat.replace(' ', ''))), len(tune.split())
            if a != b: print('  tune', s['name'], snd, a, 'hits', b, 'notes'); bad += 1
        for k, v in list(s.get('drums', {}).items()) + [(x[0], x[1]) for x in s.get('bass', []) + s.get('play', []) + s.get('arp', []) + s.get('tune', [])]:
            if len(v.replace(' ', '')) % 16: print('  length', s['name'], k, len(v.replace(' ', ''))); bad += 1
    for s in T['form']:
        L_ = sorted([(b * 16, who, text, (len(r[0]) if isinstance(r[0], str) else r[0] * 16 - 1)) for b, who, text, *r in s.get('vox', [])])
        for x, y in zip(L_, L_[1:] + [(s['bars'] * 16 + 4, 0, '', 0)]):
            if x[0] + x[3] > y[0] + .1 and x[2] not in seen: print(f"  {s['name']}: '{x[2]}' runs over by {x[0] + x[3] - y[0]:.0f}"); seen.add(x[2]); bad += 1
        for b, who, text, *r in s.get('vox', []):
            o = r[-1]; 
            try: c = S.count(text)
            except KeyError as e: print('  no word', e, '|', text); bad += 1; continue
            if isinstance(r[0], str):
                ns = r[1].split(); L = len(r[0])
                if c != len(ns): print(f"  {s['name']}: '{text}' has {c} syllables, {len(ns)} notes"); bad += 1
                # clashes on long notes
                ch = s['chords'].split(); q = 0
                for (q0, ln, _), x in zip(B.hits(r[0]), ns):
                    if ln < 4: continue
                    root, tones = B.chord(ch[int(b + q0 / 16) % len(ch)]); m = (T['key'] + B.degree(x, T['scale'])) % 12; iv = (m - root) % 12
                    if any((iv - t) % 12 == 1 for t in tones) and iv not in tones and (text, q0) not in seen: seen.add((text, q0)); print(f"  {s['name']}: clash, bar {b+q0/16:.1f} note {x} on {ch[int(b + q0 / 16) % len(ch)]} in '{text}'"); 
            else:
                if c > r[0] * 16 - 3: print('  too fast', c, text); bad += 1
print('bad', bad)
