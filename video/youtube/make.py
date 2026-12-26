"""Writes the words for YouTube: python3 video/youtube/make.py <folder>
Titles, descriptions and tags come from songs.json, and lyrics, singers and timings from ../../album.js, so run it again if a song or its cast changes. Makes a caption file for every song, one text file with everything, and kit.json, which the upload page is built from."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); s = open(f'{HERE}/../../album.js').read(); ALBUM = json.loads(s[s.index('['):s.rindex(']') + 1]); D = json.load(open(f'{HERE}/songs.json')); OUT = sys.argv[1]; C = D['channel']; NAME = dict(vex='Vex', kit='Kit', ash='Ash', juno='Juno'); os.makedirs(f'{OUT}/Captions', exist_ok=True)
who = lambda l: 'Everyone' if l['who'] == 'all' else ' & '.join(NAME[x] for x in [l['who'], *l.get('with', [])]); clock = lambda t: f'{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}'
kit = []
for i, t in enumerate(ALBUM):
    S = D['songs'][t['id']]; L = [l for l in t['words'] if not l.get('back')]; no = S['file']; srt = []
    for k, l in enumerate(L):
        a = round(l['t'], 2); b = min(l['e'] + 0.35, L[k + 1]['t'] if k + 1 < len(L) else t['length']); srt.append(f"{k + 1}\n{clock(a)} --> {clock(max(b, a + 0.3))}\n{l['text']}\n")
    open(f'{OUT}/Captions/{no}.srt', 'w').write('\n'.join(srt)); lines, prev, sec = [], '', -1
    for l in L:
        if l['s'] != sec: lines.append(''); sec = l['s']; prev = ''
        if who(l) != prev: lines.append(f'[{who(l)}]'); prev = who(l)
        lines.append(l['text'])
    heard = [NAME[n] for n in ('juno', 'ash', 'kit', 'vex') if any(n in (l['who'], *l.get('with', [])) for l in L)]
    desc = '\n'.join([S['hook'], '', 'Made with ElevenMusic', '', f"The whole album: {C['link']}", '', f"Song {i + 1} of 10 on the album Teeth & Neon", f"Style: {t['feel']}", f"Sung by: {', '.join(heard[:-1]) + ' and ' + heard[-1] if len(heard) > 1 else heard[0]}", '', 'LYRICS', *lines[1:], '', 'Teeth & Neon are a band of four foxes: Vex, Kit, Ash and Juno. Made by Arthur Fox. The words were written for the band, the music and voices are AI, made with ElevenMusic (https://elevenmusic.io), and the foxes are animated in code.', '', f"#TeethAndNeon {S['hash']} #animation"])
    title = f"Teeth & Neon - {t['name']} ({'Official Music Video' if S.get('video') else 'Official Lyric Video'})"; tags = f"Teeth & Neon, Teeth and Neon, {t['name']}, {t['name']} lyrics, {S['tags']}, fox band, animated band, lyric video"
    assert len(title) <= 100 and len(desc) <= 5000 and len(tags) <= 500 and not set('<>') & set(title + desc), (title, len(desc), len(tags)); kit.append(dict(id=t['id'], no=no, name=t['name'], title=title, desc=desc, tags=tags, length=t['length']))
json.dump(dict(channel=C, songs=kit), open(f'{OUT}/kit.json', 'w'), ensure_ascii=False)
bar = '=' * 60; open(f'{OUT}/All the text.txt', 'w').write('\n'.join(['CHANNEL DESCRIPTION', bar, C['about'], '', 'CHANNEL KEYWORDS', bar, C['keywords'], '', 'PLAYLIST', bar, C['playlist'], C['playlist_about'], ''] + [x for k in kit for x in (bar, k['no'], bar, '', 'TITLE', k['title'], '', 'DESCRIPTION', k['desc'], '', 'TAGS', k['tags'], '')]))
print([(k['title'], len(k['desc'])) for k in kit], len(C['about']), len(C['keywords']))
