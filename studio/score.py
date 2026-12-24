"""Writes out every vocal line as a score for SoulX-Singer: which sounds, on which notes, for how long."""
import json, hashlib, re, numpy as np, singer as S, cmudict
D = cmudict.dict(); SR = 24000; HOP = 480
def sounds(w):
    """The sounds in a word, with stress marks. Follows the studio's own spellings where it has one"""
    if w in S.EXTRA:
        out, first = [], True
        for p in S.EXTRA[w].split():
            if p in S.VOWELS: out.append(p + ('1' if first else '0')); first = False
            else: out.append(p)
        return out
    want = [re.sub(r'\d', '', p) for p in S.phones(w)]
    for p in D.get(w, []):
        if [re.sub(r'\d', '', x) for x in p] == want: return p
    if D.get(w): return D[w][0]
    first = True; out = []
    for p in want: out.append(p + ('1' if first and p in S.VOWELS else '0' if p in S.VOWELS else '')); first = first and p not in S.VOWELS
    return out
def owner(text): # which word each syllable belongs to
    return [i for i, w in enumerate(S.plain(text)) for _ in S.vowels(S.phones(w))]
def item(text, times, ends, pitch, f0=None, lead=.06, pre=.5, post=.5):
    ws = S.plain(text); own = owner(text); n = len(own); assert n == len(times) == len(pitch), (text, n, len(times)); P = ['en_' + '-'.join(sounds(w)) for w in ws]
    on = [t + pre - (lead if (k == 0 or own[k] != own[k - 1]) and sounds(ws[own[k]])[0][:2] not in S.VOWELS else 0) for k, t in enumerate(times)]; off = [e + pre for e in ends]; ph, du, no, ty, tx = ['<SP>'], [], [0], [1], ['<SP>']; at = 0.0
    for k in range(n):
        if k == 0: du.append(on[0] - at)
        elif on[k] - off[k - 1] > .09: du.append(off[k - 1] - at); at = off[k - 1]; ph.append('<SP>'); no.append(0); ty.append(1); tx.append('<SP>'); du.append(on[k] - at)
        else: du.append(on[k] - at)
        at = on[k]; ph.append(P[own[k]]); no.append(int(pitch[k])); ty.append(3 if k and own[k] == own[k - 1] else 2); tx.append(ws[own[k]])
    du += [off[-1] - at, post]; ph.append('<SP>'); no.append(0); ty.append(1); tx.append('<SP>'); s = lambda a: ' '.join(map(str, a)); total = sum(du)
    d = dict(index='x', language='English', time=[0, int(total * 1000)], duration=s(f'{x:.4f}' for x in du), text=s(tx), phoneme=s(ph), note_pitch=s(no), note_type=s(ty))
    d['f0'] = s(f'{x:.1f}' for x in f0) if f0 is not None else ''
    return d
def key(*a):
    r = lambda x: [r(y) for y in x] if isinstance(x, (list, tuple, np.ndarray)) else round(float(x), 2) + 0.0 if isinstance(x, (int, float, np.number)) else x
    return hashlib.md5(json.dumps(r(a)).encode()).hexdigest()[:16]
