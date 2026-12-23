"""Writes ../album.js: everything the player needs to know about each song"""
import json, songs, os
out = []
for T in songs.SONGS:
    f = f'/tmp/tn/{T["id"]}.json'
    if not os.path.exists(f): continue
    J = json.load(open(f)); W = []
    for w in J['words']:
        d = dict(t=round(w['t'], 2), e=round(w['e'], 2), who=w['who'], text=w['text'].replace("'", '’'), w=[round(x, 2) for x in w['w']])
        if w['with_']: d['with'] = w['with_']
        if w['back']: d['back'] = 1
        W.append(d)
    out.append(dict(id=T['id'], name=T['name'], feel=T['feel'], about=T['about'], hot=T.get('hot', T['colour'][0]), bpm=T['bpm'], bar=J['bar'], length=J['length'], secs=J['secs'], words=sorted(W, key=lambda x: x['t']), e=J['e'], lo=J['lo']))
open(os.path.join(os.path.dirname(__file__) or '.', '..', 'album.js'), 'w').write('// Made by studio/list.py\nexport const ALBUM = ' + json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('},{"id"', '},\n{"id"') + ';\n'); print(len(out), 'songs')
