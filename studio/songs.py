"""Teeth & Neon: ten songs. Words, tunes, chords and beats.

A tune is a note for every syllable. A note is a step of the scale (1 to 7, ' for the octave above, a comma for the one below),
and *4 means it lasts four sixteenths; without that it lasts two. r is a rest. A line with no tune is rapped, over that many bars."""
def V(bar, who, text, tune=None, bars=1, **o):
    if tune is None: return (bar, who, text, bars, o)
    rh, ns = '', []; half = 2 if o.pop('half', 0) else 1
    for t in tune.split():
        n, _, k = t.partition('*'); k = int(k or 2) // half
        if n == 'r': rh += '.' * k
        else: rh += 'x' + '-' * (k - 1); ns.append(n)
    return (bar, who, text, rh, ' '.join(ns), o)
def rap(bar, who, lines, bars=1, **o): return [V(bar + i * bars, who, l, None, bars, **o) for i, l in enumerate(lines.strip().split('\n'))]
def sing(bar, who, rows, bars=2, **o):
    """rows: 'words | tune', one line of the song each"""
    out = []
    for i, r in enumerate(rows.strip().split('\n')): t, n = r.split('|'); out.append(V(bar + i * bars, who, t.strip(), n, **o))
    return out
def sec(name, bars, chords, **k): return dict(name=name, bars=bars, chords=chords, **k)
SONGS = []

# 1 ------------------------------------------------------------------------------------------------ dark trap with brass
c = 'Fm Db Ab Eb'
trap = dict(hard='x......x..x..... x.....x...x..x..', snare='........X....... ........X.......', clap='........x....... ........x.......', hat='x.x.x.x.x.x3x.x. x.xxx.x.x.2.x3x.', ohat='................ ..............x.')
hook = sing(0, 'juno', """
We come alive when the lights go low | 3 3 3 5*6 4 3 4*4 3*4 1*6
Teeth and neon, that's all they know | 5*4 5 7*4 5*6 4 3 4*4 2*6
You locked the gate, we learned to climb | 3 3 3 5*8 4 4*4 3*4 1*6
Teeth and neon, every time | 5*4 5 1'*4 7*6 5*4 4*4 5*6
""", **{'with': ['ash']})
chant = [V(b, 'all', t, None, 1, last=8, vol=.9) for b, t in ((0, 'Teeth and neon!'), (2, 'Bite down, bite down!'), (4, 'Teeth and neon!'), (6, 'Light up, light up!'))]
drop = dict(tune=[('brass', 'x--x--x-x--x--x- x--x--x-....x-x- x--x--x-x--x--x- x--x--x-x-x-x-x-', '1 1 3 1 1 7, 6, 6, 1 2 3 3 3 5 3 3 4 7, 7, 2 7, 2 3 4', dict(oct=-1, vol=1.2)), ('scream', 'x-----x-x-----x- x-----........x- x-----x-x-----x- x---x---x-------', "5 5 7 5 4 5 1' 7 5 5 4 2 7", dict(vol=.7, pan=.1))])
SONGS.append(dict(id='teeth-and-neon', name='Teeth & Neon', bpm=146, key=65, scale='minor', low=29, feel='Dark trap with brass', about='Four foxes arrive in a city that locks its doors.', colour=['#ff2d6f', '#1b0a2e'], pump=.1, duck=.45, form=[
 sec('Intro', 4, c, arp=[('zither', '1.3.2.4.1.3.2.3.', dict(lo=60))], pad=.7, fx='rise', vox=[V(2, 'vex', 'Lights out.', None, 1, last=6, tail=4, echo=.6)]),
 sec('Verse 1', 16, c, drums=trap, bass=[('b808', 'x-----.x--x-.... x-----x-..x--g-.')], arp=[('zither', '1...3...2.....4.', dict(lo=60, vol=.8))], fx='crash boom', vox=rap(0, 'vex', """
City on mute till I walk through the door
Streetlights blink like they've seen me before
You put up a fence, so I put up a score
Count all your chickens, then count me one more""", 2) + rap(8, 'kit', """
Tail like a match and I'm striking the pavement
Dogs on the leash and they're barking for payment
You want the smoke but you never could taste it
Born in the dark so I never got faded
They got a lock and I got a new angle
They got a wire and I got a new tangle
Quick little shadow, a flash on the brick
Gone before anyone hears the lock click""")),
 sec('Pre', 8, 'Db Eb Fm Fm', drums=dict(snap='........x.......', kick='x...............'), pad=1, play=[('pluck', 'x--x--x-x--x--x-', dict(vol=.6))], fx='rise roll', stop=12, open=(500, 9000), vox=sing(0, 'juno', """
Ooh, can you hear it coming | 5*8 3 4 5*4 4 2*4 2*6
Low under the floor | 1*4 1 3 2 1*12
Ooh, there's a hunger humming | 6*8 5 5 6*4 5 4*4 4*6
And it wants more | 3 4 5*8 5*12""")),
 sec('Chorus', 8, c, drums=dict(trap, crash='x...............' + '.' * 48), bass=[('b808', 'x-----.x--x-.... x-----x-..x--g-.')], play=[('saw', 'x-----x-----x---', dict(vol=1.1))], big=True, fx='crash boom', vox=hook),
 sec('Drop', 8, c, drums=dict(trap, cow='....x.......x...'), bass=[('b808', 'x--x--x-x--x--x- x-----x-..x--g-.', dict(vol=1.05))], fx='crash boom', vox=chant, **drop),
 sec('Verse 2', 12, c, drums=dict(hard=trap['hard'], snap='........x.......', hat='x.x.x.x.x.x.x.x.'), bass=[('b808', 'x-----.x--x-.... x-----x-..x--g-.')], arp=[('zither', '1...3...2.....4.', dict(lo=60, vol=.7))], vox=rap(0, 'ash', """
They said keep your head down and keep it polite
I kept my head down to sharpen the bite""", 2) + rap(4, 'vex', """
Now look who's hungry at quarter to three
Whole town's locked up, and it's locked in with me""", 2) + rap(8, 'kit', """
Fur on the collar and a bad reputation
Eyes in the alley like a lit constellation
Pull up, pull out, never need an invitation
You run the city, we run the foundation""")),
 sec('Pre', 8, 'Db Eb Fm Fm', drums=dict(snap='........x.......', kick='x...............'), pad=1, play=[('pluck', 'x--x--x-x--x--x-', dict(vol=.6))], fx='rise roll', stop=12, open=(500, 9000), vox=sing(0, 'juno', """
Ooh, can you hear it coming | 5*8 3 4 5*4 4 2*4 2*6
Low under the floor | 1*4 1 3 2 1*12
Ooh, there's a hunger humming | 6*8 5 5 6*4 5 4*4 4*6
And it wants more | 3 4 5*8 5*12""")),
 sec('Chorus', 8, c, drums=dict(trap), bass=[('b808', 'x-----.x--x-.... x-----x-..x--g-.')], play=[('saw', 'x-----x-----x---', dict(vol=1.1))], big=True, fx='crash boom', vox=hook),
 sec('Drop', 8, c, drums=dict(trap, cow='....x.......x...'), bass=[('b808', 'x--x--x-x--x--x- x-----x-..x--g-.', dict(vol=1.05))], fx='crash boom', vox=chant, **drop),
 sec('Bridge', 8, 'Db Ab Eb Fm', pad=1, arp=[('bell', '1...2...3...2...', dict(lo=65))], padsound='choir', fx='fall rise', vox=sing(0, 'juno', """
Mama said the night would eat me whole | 3 3 3 4*4 5 5 4 3*4 1*8
So I learned to love the dark | 3 3 5*4 5 4*4 3 2*10
Mama said the wild ones keep no soul | 3 3 3 4*4 5 7 5 4*4 5*8
So I swallowed every spark | 5 5 6*4 5 4*4 4 5*12""")),
 sec('Chorus', 8, c, drums=dict(trap, ride='x...x...x...x...'), bass=[('b808', 'x-----.x--x-.... x-----x-..x--g-.')], play=[('saw', 'x-----x-----x---', dict(vol=1.15))], arp=[('bell', '1.2.3.4.3.2.3.4.', dict(vol=.6, lo=72))], big=True, up=2, fx='crash boom', vox=hook),
 sec('Last drop', 8, c, up=2, drums=dict(trap, cow='....x.......x...'), bass=[('b808', 'x--x--x-x--x--x- x-----x-..x--g-.', dict(vol=1.05))], fx='crash boom', vox=chant, **drop),
 sec('Outro', 3, 'Fm Fm Fm', up=2, arp=[('zither', '1.3.2.4.1.3.2.3.', dict(lo=60))], fx='boom fall', vox=[V(1, 'vex', 'Good night.', None, 1, last=6, tail=4, echo=.6)])]))

# 2 ------------------------------------------------------------------------------------------------ rap rock
c = 'E5 E5 G5 A5'; h2 = 'C5 D5 E5 G5'
rock = dict(kick='x...x..xx.x..... x...x..x..x.x...', rock='....X.......X...', hat='x.x.x.x.x.x.x.x.'); big = dict(kick='x..x..x.x.x..x..', rock='....X.......X...', crash='x.......x.......', ohat='..x...x...x...x.')
riff = [('chug', 'x.xx.xx.x.xx.x.x')]; wall = [('guitar', 'x-----x-----x---')]
hook = [V(0, 'all', 'Loud mouth!', None, 1, last=4, tail=3)] + sing(1, 'ash', """
What you gonna do | 5 5 4 3*4 1*4""", 2) + sing(2, 'ash', """
Every word I swallowed coming back for you | 5 5 5 5 6 5 4*4 3 3 3*4 1*4""") + [V(4, 'all', 'Loud mouth!', None, 1, last=4, tail=3)] + sing(5, 'ash', """
Turn the silence blue | 5 5 7 5*4 4*4""", 2) + sing(6, 'ash', """
If you can't stand it, sing it too | 5 5 1'*4 7 5*4 4 3*4 1*8""")
SONGS.append(dict(id='loud-mouth', name='Loud Mouth', bpm=160, key=64, scale='minor', low=28, gtr=40, feel='Rap rock', about='For everyone who was ever told to keep it down.', colour=['#ffb000', '#2b0909'], duck=.15, pump=.06, bduck=.4, mix=dict(music=.95), hall=1.4, form=[
 sec('Intro', 8, c, drums=dict(kick='x...x...x...x...', hat='x.x.x.x.x.x.x.x.'), play=riff, fx='roll', vox=[V(3, 'kit', 'Turn it up!', None, 1, last=8, tail=4), V(7, 'all', 'Turn it up!', None, 1, last=6, tail=4)]),
 sec('Verse 1', 16, c, drums=rock, bass=[('grit', 'x.xx.xx.x.xx.x.x')], play=[('chug', 'x.xx.xx.x.xx.x.x', dict(vol=.75))], fx='crash', vox=rap(0, 'kit', """
Teacher said sit, so I stood on the table
Said use your words, so I used every label
Doctor said hush, put a hand on my mouth
I bit down once and I let it all out""", 2) + rap(8, 'vex', """
Quiet is a room with a lock on the door
Quiet never paid for the food or the floor
You want a whisper, go talk to the wall
I was the echo that answered the hall""", 2)),
 sec('Pre', 8, h2, drums=dict(tom='x..x..x.x..x..x.', kick='x...x...x...x...'), bass=[('grit', 'x-x-x-x-x-x-x-x-')], play=[('clean', 'x-x-x-x-x-x-x-x-', dict(vol=.7))], fx='rise roll', stop=12, vox=sing(0, 'ash', """
Tell me I'm too much, too much, too much | 3 3 3 3 5*4 3 5*4 3 5*4
Funny how you still sing along | 5 4 3 4 5*4 4 3 4*8
Tell me I'm too much, too much, too much | 3 3 3 3 5*4 3 5*4 3 6*4
Then why do you know every word | 5 5*4 5 5 7*4 7 5 5*8""")),
 sec('Chorus', 16, h2, drums=big, bass=[('grit', 'x-x-x-x-x-x-x-x-')], play=wall, tune=[('solo', 'x---x-x-x---x--- x-------x---x--- x---x-x-x---x--- x---------------', "5 6 5 4 3 4 3 1 3 4 5 7 5 5", dict(vol=.5, oct=0, pan=-.3))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('Verse 2', 16, c, drums=dict(rock, hat='xxx.xxx.xxx.xxx.'), bass=[('grit', 'x.xx.xx.x.xx.x.x')], play=[('chug', '........x.xx.x.x', dict(vol=.8))], vox=rap(0, 'juno', """
Smile for the camera, smile for the boss
Smile till it hurts and then smile at the cost
I took my smile and I turned it to teeth
Now they all listen when I start to speak""", 2) + rap(8, 'kit', """
Talk, talk, talk, they can talk to the hand
I got a choir and a kick and a band
Nobody gave me the microphone, no
I took it home and I taught it to grow""", 2)),
 sec('Pre', 8, h2, drums=dict(tom='x..x..x.x..x..x.', kick='x...x...x...x...'), bass=[('grit', 'x-x-x-x-x-x-x-x-')], play=[('clean', 'x-x-x-x-x-x-x-x-', dict(vol=.7))], fx='rise roll', stop=12, vox=sing(0, 'ash', """
Tell me I'm too much, too much, too much | 3 3 3 3 5*4 3 5*4 3 5*4
Funny how you still sing along | 5 4 3 4 5*4 4 3 4*8
Tell me I'm too much, too much, too much | 3 3 3 3 5*4 3 5*4 3 6*4
Then why do you know every word | 5 5*4 5 5 7*4 7 5 5*8""")),
 sec('Chorus', 16, h2, drums=big, bass=[('grit', 'x-x-x-x-x-x-x-x-')], play=wall, tune=[('solo', 'x---x-x-x---x--- x-------x---x--- x---x-x-x---x--- x---------------', "5 6 5 4 3 4 3 1 3 4 5 7 5 5", dict(vol=.5, oct=0, pan=-.3))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('Breakdown', 12, 'E5', drums=dict(kick='x...............', rim='....x.......x...'), bass=[('sub', 'x---------------')], fx='fall', vox=rap(0, 'vex', """
Listen. You hear that?
That is what fear sounds like.""", 2, keep=.7) + rap(6, 'all', """
One voice in a quiet room
Is a match in a paper moon""", 2) + [V(10, 'all', 'So make some noise!', None, 1, last=12)]),
 sec('Riff', 8, c, drums=dict(kick='x..x..x.x..x..x.', rock='........X.......', crash='x...............'), bass=[('grit', 'x.xx.xx.x.xx.x.x')], play=[('guitar', 'x.x-.x-.x.x-.x-.')], fx='crash boom roll', vox=[V(1, 'all', 'Hey!', None, 1, tail=4), V(3, 'all', 'Hey!', None, 1, tail=4), V(5, 'all', 'Hey!', None, 1, tail=4)]),
 sec('Chorus', 16, h2, up=1, drums=dict(big, ride='x.x.x.x.x.x.x.x.'), bass=[('grit', 'x-x-x-x-x-x-x-x-')], play=wall, tune=[('solo', 'x---x-x-x---x--- x-------x---x--- x---x-x-x---x--- x---------------', "5 6 5 4 3 4 3 1 3 4 5 7 5 5", dict(vol=.55, oct=1, pan=-.3))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('End', 2, 'E5 E5', up=1, drums=dict(kick='x.x.x...........', crash='x...............'), play=[('guitar', 'x.x.x-----------')], vox=[V(.5, 'kit', 'Loud mouth.', None, 1, last=4, tail=4, echo=.6)])]))

# 3 ------------------------------------------------------------------------------------------------ synth pop
c = 'Am F C G'
four = dict(kick='x...x...x...x...', clap='....x.......x...', hat='..x...x...x...x.', shaker='xoxoxoxoxoxoxoxo'); roll = [('reese', 'x.xxx.xxx.xxx.xx')]
hook = sing(0, 'juno', """
You're just static, static in my head | 1 1 5*4 3*4 5*4 3 4 3 1*8
All that magic, left on read | 3*4 4 5*4 3*4 5 4 2*8
I turn the dial but it's you instead | 1 1 1 5*4 3 4 5*4 4 3*8
Static, static, static in my head | 5*4 3*4 5*4 3*4 7*4 5 4 3 1*6
""", **{'with': ['ash']})
SONGS.append(dict(id='static', name='Static', bpm=122, key=69, scale='minor', low=33, feel='Synth pop', about='Three little dots, and then nothing.', colour=['#37e6ff', '#0b1540'], duck=.72, pump=.13, hall=2.4, form=[
 sec('Intro', 4, c, play=[('saw', 'x-.x-.x-x-.x-.x-', dict(vol=.7))], open=(250, 2500), arp=[('chip', '1.2.3.4.3.2.3.2.', dict(vol=.7))], fx='rise'),
 sec('Verse 1', 16, c, drums=dict(kick='x...x...x...x...', hat='..x...x...x...x.'), bass=[('slap', 'x..x..x.x..x..x.')], play=[('ep', 'x-------x-------', dict(vol=.8))], fx='crash', vox=sing(0, 'ash', """
Your name lights up my ceiling at two | 3 3 4 5*4 3 3 4*4 3 1*6
Three little dots and then nothing from you | 3 3 3 4*4 3 1 3*4 3 1 7,*6
I fall asleep with the phone in my hand | 3 4 5 5*4 3 3 5*4 4 3 4*6
Dreaming in messages I'll never send | 3 3 3 4*4 3 1 3*4 3 2 2*6""") + sing(8, 'juno', """
You leave the door half open again | 3, 3, 5, 1*4 7, 1 1 3*4 1*4
Half of a lover and half of a friend | 1 1 7, 1*4 5, 5, 1*4 7, 5, 6,*6
Every time I start to tune you out | 1 1 1 3*4 1 3*4 4 3 5*6
You come through clear and you turn me around | 5 5 4 5*4 3 3 4*4 3 2 2*6""")),
 sec('Pre', 8, 'F G Am Am', drums=dict(clap='....x.......x...', hat='..x...x...x...x.'), pad=1, bass=[('sub', 'x-------x-------')], fx='rise roll', stop=12, open=(600, 12000), vox=sing(0, 'juno', """
And I can't hear a thing but you | 1 1 3*4 3 1 3*4 4 5*10
Coming through, coming through | 5 4 5*8 5 4 3*8
And I can't feel a thing but you | 1 1 3*4 3 1 3*4 5 7*10
Coming through | 7 5 5*20""")),
 sec('Chorus', 16, c, drums=dict(four, ohat='..x...x...x...x.'), bass=roll, play=[('saw', 'x-.x-.x-x-.x-.x-', dict(vol=1))], arp=[('chip', '1.2.3.4.3.2.3.2.', dict(vol=.8))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('Verse 2', 8, c, drums=dict(kick='x...x...x...x...', snap='....x.......x...', hat='x.xxx.xxx.xxx.xx'), bass=[('slap', 'x..x..x.x..x..x.')], fx='fall', vox=rap(0, 'kit', """
Read at eleven, you'll answer me never
Said that you'd call me, I guess you meant ever
I got a heart like a radio tower
Sending out love by the minute, the hour""") + rap(4, 'vex', """
I don't do jealous, I don't do the chase
But I keep refreshing that look on your face
Tell me it's over or tell me it's on
I'm down to one bar and the battery's gone""")),
 sec('Pre', 8, 'F G Am Am', drums=dict(clap='....x.......x...', hat='..x...x...x...x.'), pad=1, bass=[('sub', 'x-------x-------')], fx='rise roll', stop=12, open=(600, 12000), vox=sing(0, 'juno', """
And I can't hear a thing but you | 1 1 3*4 3 1 3*4 4 5*10
Coming through, coming through | 5 4 5*8 5 4 3*8
And I can't feel a thing but you | 1 1 3*4 3 1 3*4 5 7*10
Coming through | 7 5 5*20""")),
 sec('Chorus', 8, c, drums=dict(four, ohat='..x...x...x...x.'), bass=roll, play=[('saw', 'x-.x-.x-x-.x-.x-', dict(vol=1))], arp=[('chip', '1.2.3.4.3.2.3.2.', dict(vol=.8))], big=True, fx='crash boom', vox=hook),
 sec('Bridge', 8, 'F C G Am', pad=1, play=[('ep', 'x-------x-------')], arp=[('bell', '1...3...2...4...', dict(vol=.7))], fx='fall rise', vox=sing(0, 'ash', """
So hang up, or hold on | 3 5*4 5*6 3 5*4 5*8
Just don't leave me in between | 3 4 5*4 4 3 4*4 1*8
One word is a whole song | 3 5*6 4 4 5*4 7*8
When you're living on a screen | 5 4 5*4 4 2*4 2 1*10""")),
 sec('Chorus', 16, c, up=2, drums=dict(four, ohat='..x...x...x...x.', ride='x...x...x...x...'), bass=roll, play=[('saw', 'x-.x-.x-x-.x-.x-', dict(vol=1.1))], tune=[('lead', 'x---x---x---x--- x---x---x------- x---x---x---x--- x---------------', "5 3 5 3 4 3 1 3 5 1' 7 5", dict(vol=.45, pan=.2))], arp=[('chip', '1.2.3.4.3.2.3.2.', dict(vol=.8))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('Outro', 3, 'Am F Am', up=2, play=[('saw', 'x-.x-.x-x-.x-.x-', dict(vol=.7))], open=(4000, 200), fx='fall', vox=[V(1, 'juno', 'Static', '5*8 3*8', echo=.7)])]))

# 4 ------------------------------------------------------------------------------------------------ latin trap
c = 'Dm Bb Gm A7'
dem = dict(kick='x...x...x...x...', snare='...x..x....x..x.', conga='..x..x.x..x..xx.', shaker='xoxoxoxoxoxoxoxo'); lat = dict(soft='x...x...x...x...', rim='...x..x....x..x.', shaker='x.x.x.x.x.x.x.x.')
hook = sing(0, 'juno', """
Strike me like a matchstick | 5*4 5 5 4 3 1*4
Da da dum, da da dum | 1 3 5*3 r*1 1 3 4*3
Burn a little, laugh quick | 4*4 4 4 3 2 7,*4
Da da dum, da da dum | #7, 2 4*3 r*1 #7, 2 5*3
If we're going up, we're going up together | 5*1 5*1 5*1 5*1 6*2 5*1 5*1 5*1 6*2 5*1 4*1 3*2
Nobody ever stayed warm forever | 4*1 4*1 4*2 5*1 4*1 3*2 3*2 2*1 3*1 4*3
Strike me like a matchstick | 5*4 5 5 6 5 4*4
Da da dum, da da dum | #7, 2 4*3 r*1 #7, 2 5*3
""", 1)
SONGS.append(dict(id='matchstick', name='Matchstick', bpm=100, key=62, scale='minor', low=26, feel='Latin trap', about='Two bad ideas meet on a dance floor.', colour=['#ff5a1f', '#33062a'], duck=.4, pump=.1, form=[
 sec('Intro', 4, c, play=[('clean', 'x..x..x.x..x..x.', dict(vol=.9, strum=.012))], drums=dict(shaker='xoxoxoxoxoxoxoxo', snap='....x.......x...'), fx='rise', vox=sing(2, 'juno', 'Da da dum, da da dum | #7, 2 4*4 r*2 #7, 2 1*6', echo=.5)),
 sec('Verse 1', 8, c, drums=lat, bass=[('b808', 'x--x--x-x-----x-')], play=[('clean', 'x..x..x.x..x..x.', dict(vol=.7, strum=.012))], fx='crash', vox=rap(0, 'vex', """
You look like a bad idea I already had
Smile like a getaway, eyes like the cash
Everyone here playing safe on the floor
You look like the reason they lock up the store""") + rap(4, 'kit', """
I should be sensible, I should be home
I should be anywhere else on my own
But the bassline is asking and you're saying yes
And I never could walk past a beautiful mess""")),
 sec('Pre', 4, 'Gm A7', drums=dict(clap='x...x...x...x...'), pad=.9, fx='rise roll', stop=12, open=(500, 9000), vox=sing(0, 'ash', """
One little spark and the room gets small | 4*4 4 4 5*4 r*2 5 4 5 5*4 5*6
Two in the dark and we lose it all | 5*4 5 5 6*4 r*2 6 5 6 #7*4 #7*6""")),
 sec('Chorus', 8, c, drums=dem, bass=[('b808', 'x--x--x-x--x--x-')], play=[('brass', 'x..x..x.x..x..x.', dict(vol=.8))], arp=[('zither', '1.2.3.2.4.3.2.3.', dict(vol=.7))], big=True, fx='crash boom', vox=hook),
 sec('Dance', 8, c, drums=dict(dem, cow='x..x..x.x..x..x.'), bass=[('b808', 'x--x--x-x--x--x-')], tune=[('lead', 'x-x-x---..x-x-x- x-x-x---..x---.. x-x-x---..x-x-x- x-x-x---x---....', "1 3 5 5 4 3 6 5 4 3 4 5 6 5 4 3 #7, 2 #7, 5,", dict(vol=.9))], fx='crash', vox=[V(1.5, 'all', 'Hey!', None, 1, tail=3), V(3.5, 'all', 'Hey!', None, 1, tail=3), V(5.5, 'all', 'Hey!', None, 1, tail=3), V(7, 'vex', 'Again.', None, 1, last=2, tail=3)]),
 sec('Verse 2', 8, c, drums=lat, bass=[('b808', 'x--x--x-x-----x-')], play=[('clean', 'x..x..x.x..x..x.', dict(vol=.7, strum=.012))], vox=rap(0, 'kit', """
Ten little matches asleep in a box
You tip your head and the whole building rocks
I count to nine and you're already gone
One in your fingers, your eyes say come on""") + rap(4, 'juno', """
I don't leave numbers, I don't leave a note
I leave a small hole in the arm of your coat
If anyone asks you, I never was here
Just a smell in the curtains, a ring in your ear""")),
 sec('Pre', 4, 'Gm A7', drums=dict(clap='x...x...x...x...'), pad=.9, fx='rise roll', stop=12, open=(500, 9000), vox=sing(0, 'ash', """
One little spark and the room gets small | 4*4 4 4 5*4 r*2 5 4 5 5*4 5*6
Two in the dark and we lose it all | 5*4 5 5 6*4 r*2 6 5 6 #7*4 #7*6""")),
 sec('Chorus', 8, c, drums=dem, bass=[('b808', 'x--x--x-x--x--x-')], play=[('brass', 'x..x..x.x..x..x.', dict(vol=.8))], arp=[('zither', '1.2.3.2.4.3.2.3.', dict(vol=.7))], big=True, fx='crash boom', vox=hook),
 sec('Bridge', 8, 'Bb F Gm A7', pad=1, play=[('piano', 'x-------x-------', dict(root=1))], fx='fall rise', vox=sing(0, 'ash', """
Blow me out and light me again | 5*4 5 5*6 r*2 4 5 4 3 4*6
I've been worse and I've been your friend | 3 3 5*6 r*2 3 4 5 5 4*8
Blow me out, I'll wait in the smoke | 5*4 5 5*6 r*2 5 7*4 5 4 5*6
Love is just the oldest joke | 4*4 4 5*4 4 #7,*4 2 2*8""")),
 sec('Chorus', 8, c, up=1, drums=dict(dem, ohat='..x...x...x...x.'), bass=[('b808', 'x--x--x-x--x--x-')], play=[('brass', 'x..x..x.x..x..x.', dict(vol=.85))], arp=[('zither', '1.2.3.2.4.3.2.3.', dict(vol=.7))], big=True, fx='crash boom', vox=hook),
 sec('Dance', 4, c, up=1, drums=dict(dem, cow='x..x..x.x..x..x.'), bass=[('b808', 'x--x--x-x--x--x-')], tune=[('lead', 'x-x-x---..x-x-x- x-x-x---..x---.. x-x-x---..x-x-x- x-x-x---x---....', "1 3 5 5 4 3 6 5 4 3 4 5 6 5 4 3 #7, 2 #7, 5,", dict(vol=.9))], fx='crash', vox=[V(1.5, 'all', 'Hey!', None, 1, tail=3)]),
 sec('Outro', 2, 'Dm Dm', up=1, play=[('clean', 'x..x..x.x-------', dict(vol=.9, strum=.012))], vox=sing(0, 'juno', 'Da da dum | #7, 2 1*8', echo=.7))]))

# 5 ------------------------------------------------------------------------------------------------ slow R&B
c = 'Bbmaj7 Gm7 Ebmaj7 F7'
slow = dict(soft='x.....x...x.....', snap='....x.......x...', hat='x.x.x.x.x.x.x.xx'); full = dict(kick='x.....xx..x.....', clap='....x.......x...', hat='x.xxx.x.x.xxx.x3', ohat='..............x.')
hook = sing(0, 'juno', """
Paper crown, paper crown | 5 5 5*6 r*2 6 5 3*6
Rain coming down and it's coming apart | 5 5 5 6*4 3 3 5*4 3 2 1*6
Paper crown, paper crown | 1 1 1'*6 r*2 6 5 6*6
You never wanted the king, just the heart | 5 6 5 4*4 3 2 4*4 3 2 5*6
""", 1, half=1, **{'with': ['ash']}) + sing(4, 'juno', """
Paper crown, paper crown | 5 5 5*6 r*2 6 5 3*6
Look at me now with my hands in the air | 5 5 5 6*4 3 3 5*4 3 2 1*6
Paper crown, paper crown | 1 1 1'*6 r*2 6 5 6*6
I put it down and you're still standing there | 5 6 5 4*4 3 2 4*4 3 2 1*6
""", 1, half=1, **{'with': ['ash']})
SONGS.append(dict(id='paper-crown', name='Paper Crown', bpm=84, key=58, scale='major', low=27, feel='Slow R&B', about='Pretending to be a king, and being loved anyway.', colour=['#ffd97a', '#3a1d5c'], duck=.3, pump=.1, swing=.2, wet=.28, hall=2.6, form=[
 sec('Intro', 4, c, play=[('ep', 'x-----x---x-----')], pad=.4, fx='rise', vox=sing(2, 'juno', 'Ooh | 5*4', 2, vol=.6) and [V(2, 'ash', 'Ooh, ooh', '5*6 6*4', vol=.6, echo=.6), V(3, 'ash', 'Ooh', '3*12', vol=.6, echo=.6)]),
 sec('Verse 1', 8, c, drums=slow, bass=[('sub', 'x-----x---x-----')], play=[('ep', 'x-----x---x-----')], fx='crash', vox=sing(0, 'ash', """
I cut a crown out of yesterday's news | 3 5 5 5*4 3 2 3 2 1 2*4
Wore it to dinner in somebody's shoes | 3 3 3 5*4 3 2 3 2 1 1*4
Everyone clapped and they called me a king | 5 5 5 6*4 5 3 5*4 3 2 3*4
Nobody noticed I don't own a thing | 3 3 3 5*4 3 2 3 2 1 2*4""", 1, half=1) + sing(4, 'juno', """
I practised my laugh in the back of a cab | 5 6 5 5 6*4 5 3 5 3 2 3*4
Rehearsed all the stories I never quite had | 3 5 3 3 5*4 3 2 3 2 1 1*4
You looked right at me and you said, take it off | 5 6 6 6 1' 6 5 6 5 3 5*4
You don't have to win to be someone I love | 3 5 5 5 6*4 5 3 4 3 2 2*4""", 1, half=1)),
 sec('Chorus', 8, c, drums=full, bass=[('b808', 'x-----x---x-----')], play=[('saw', 'x-----x---x-----', dict(vol=.55)), ('ep', 'x-----x---x-----')], arp=[('bell', '1...3...2...4...', dict(vol=.6))], big=True, fx='crash', vox=hook),
 sec('Verse 2', 8, c, drums=slow, bass=[('sub', 'x-----x---x-----')], play=[('ep', 'x-----x---x-----')], vox=rap(0, 'vex', """
I said that I'm fine in eleven different voices
Built me a castle from all the wrong choices
Moat full of missed calls and a gate made of pride
Big empty throne room and no one inside""", 1, speed=.95) + rap(4, 'kit', """
Dad had a crown and he wore it to work
Came home with nothing but holes in his shirt
Told me that kings never cry in the car
Now I know just what those long drives are""", 1, speed=.95)),
 sec('Chorus', 8, c, drums=full, bass=[('b808', 'x-----x---x-----')], play=[('saw', 'x-----x---x-----', dict(vol=.55)), ('ep', 'x-----x---x-----')], arp=[('bell', '1...3...2...4...', dict(vol=.6))], big=True, fx='crash', vox=hook),
 sec('Bridge', 8, 'Ebmaj7 F7 Gm7 Bbmaj7', pad=.8, padsound='choir', play=[('piano', 'x-------x-------', dict(root=1))], fx='fall rise', vox=sing(0, 'juno', """
Let it rain, let it rain | 5 5 6*8 r*4 5 5 2'*8
I can stand here with no name | 3 3 5*4 5 6*4 5 3*12
Let it rain on the king | 5 5 6*8 6 5 2'*12
There is no one here to be but me | 5 5 6*4 5 5 6 5 3*4 1*8""")),
 sec('Chorus', 8, c, up=2, drums=dict(full, ride='x...x...x...x...'), bass=[('b808', 'x-----x---x-----')], play=[('saw', 'x-----x---x-----', dict(vol=.7)), ('ep', 'x-----x---x-----')], arp=[('bell', '1.2.3.2.1.2.3.4.', dict(vol=.6))], pad=.5, padsound='choir', big=True, fx='crash boom', vox=hook),
 sec('Outro', 4, c, up=2, play=[('ep', 'x-----x---x-----')], fx='fall', vox=[V(0, 'juno', 'Paper crown', '5 5 5*10', echo=.6), V(2, 'ash', 'Paper crown', '3 2 1*12', echo=.6)])]))

# 6 ------------------------------------------------------------------------------------------------ drum and bass
c = 'F#m D A E'
dnb = dict(kick='x.........x.....', snare='....X.......X...', hat='x.xxx.x.x.xxx.x.', ride='x...x...x...x...'); half = dict(soft='x...............', rim='........x.......', hat='x...x...x...x...')
hook = sing(0, 'juno', """
No signal, no signal | 5*4 3*4 5*8 5*4 4*4 3*8
Nobody can find us now | 3 3 3 4*4 3 1*4 2*12
No signal, no signal | 5*4 3*4 5*8 7*4 5*4 5*8
Only you and me and the sound | 5 4 3*4 3 4*4 4 3 2*12
No signal, no signal | 5*4 3*4 5*8 5*4 4*4 3*8
Let the whole world call and call | 3 3 3*4 3 4*4 3 1*12
No signal, no signal | 5*4 3*4 5*8 7*4 1'*4 7*8
We don't need the world at all | 5 5 4*4 3 4*4 3 1*12
""")
SONGS.append(dict(id='no-signal', name='No Signal', bpm=174, key=66, scale='minor', low=30, feel='Drum and bass', about='A phone goes in the river and a car leaves town.', colour=['#7dff6a', '#04231f'], duck=.35, pump=.07, hall=2.6, form=[
 sec('Intro', 8, c, pad=1, arp=[('clean', '1.2.3.4.3.2.3.2.', dict(lo=60, vol=.7))], open=(500, 6000), fx='rise'),
 sec('Verse 1', 16, c, drums=half, bass=[('sub', 'x---------------')], arp=[('clean', '1.2.3.4.3.2.3.2.', dict(lo=60, vol=.6))], fx='fall', vox=sing(0, 'juno', """
Threw my phone in the river on the way out of town | 1 1 3*4 1 1 3 1 1 1 3*4 1 3 4*4
Watched a thousand opinions go quietly down | 3 3 5 4 4 3 3 1*4 3 2 2 2*4
Now the road is a ribbon and the sky is a drum | 1 1 3*4 1 1 3 1 1 1 3*4 1 3 3*4
And nobody alive knows the place that we're from | 5 5 5 4 3 4*4 4 3 4*4 3 1 1*4""".replace(' \n', '\n')) + sing(8, 'ash', """
There's a map in the glovebox from before we were born | 3 3 5*4 3 3 5 3 3 4 5*4 3 3 4*4
And a crack in the windscreen in the shape of a horn | 3 3 4*4 3 1 3 1 1 3 4*4 3 1 2*4
Every sign says we're close, but it never says where | 3 3 5*4 3 3 5*4 r*2 3 3 5 5 5 7*4
You put your feet on the dash and your hands in my hair | 5 5 5 4 3 4 3 3 3 4*4 3 1 2*4""")),
 sec('Build', 8, 'D E F#m E', drums=dict(clap='x...x...x...x...'), pad=1, fx='rise roll', stop=12, open=(400, 12000), vox=sing(0, 'ash', """
Higher, higher | 5*8 5*8
Till the bars all drop | 5 5 7*4 5*4 4*12
Higher, higher | 7*8 7*8
Let it drop | 5*4 5*4 1'*12""")),
 sec('Chorus', 16, c, drums=dnb, bass=[('reese', 'x-----x-..x---x-')], play=[('saw', 'x-------..x-----', dict(vol=.8))], arp=[('bell', '1.2.3.4.3.2.3.2.', dict(vol=.6))], big=True, fx='crash boom', vox=hook),
 sec('Verse 2', 16, c, drums=dict(kick='x.........x.....', snare='....X.......X...', hat='x.x.x.x.x.x.x.x.'), bass=[('reese', 'x-----..x-----..', dict(vol=.9))], fx='crash', vox=rap(0, 'kit', """
Off the map, off the grid, off the chain, off the record
If they ask where we went, say we went and got better
Got a tank full of nothing and a head full of weather
If we're lost then we're lost, but we're lost all together""", 2) + rap(8, 'vex', """
Tower to tower, they're looking for me
I'm in the pines where the phone lines sleep
Nothing to post and there's no one to please
I left a voicemail on tape in the trees""", 2)),
 sec('Build', 8, 'D E F#m E', drums=dict(clap='x...x...x...x...'), pad=1, fx='rise roll', stop=12, open=(400, 12000), vox=sing(0, 'ash', """
Higher, higher | 5*8 5*8
Till the bars all drop | 5 5 7*4 5*4 4*12
Higher, higher | 7*8 7*8
Let it drop | 5*4 5*4 1'*12""")),
 sec('Chorus', 16, c, drums=dnb, bass=[('reese', 'x-----x-..x---x-')], play=[('saw', 'x-------..x-----', dict(vol=.8))], arp=[('bell', '1.2.3.4.3.2.3.2.', dict(vol=.6))], big=True, fx='crash boom', vox=hook),
 sec('Drift', 16, 'D A E F#m', pad=1, padsound='choir', play=[('piano', 'x-------x-------', dict(root=1))], fx='fall rise roll', vox=sing(0, 'juno', """
And when they find us, if they find us | 5 5 4 5*4 3*4 r*2 4 3 5*4 3*6
Tell them we were only stars | 3 4 5*4 5 7*4 5 5*12
That stopped sending out a light | 5 5*4 5 4 3*4 3 4*12
To be warmer where we are | 3 4 5*4 4 4*4 3 1*12""", 4)),
 sec('Chorus', 16, c, up=2, drums=dict(dnb, ohat='..x...x...x...x.'), bass=[('reese', 'x-----x-..x---x-')], play=[('saw', 'x-------..x-----', dict(vol=.95))], arp=[('bell', '1.2.3.4.3.2.3.2.', dict(vol=.7))], big=True, fx='crash boom', vox=hook),
 sec('Outro', 6, 'F#m D A E F#m F#m', up=2, arp=[('clean', '1.2.3.4.3.2.3.2.', dict(lo=60, vol=.7))], pad=.8, open=(6000, 400), fx='boom fall')]))

# 7 ------------------------------------------------------------------------------------------------ UK garage
c = 'Gm7 Cm7 F7 Bbmaj7'
ukg = dict(kick='x.........x.....', clap='....x.......x...', hat='..x..xx...x..xx.', rim='.......x..x....x', shaker='x.x.x.x.x.x.x.x.')
hook = sing(0, 'juno', """
You live in a glasshouse, glasshouse, baby | 3 5*4 4 3 5*4 3*4 5*4 3 4 3
Throwing those stones like you don't know | 4*4 3 1 4*4 r*2 3 4 3*4 1*6
Living in a glasshouse, glasshouse, lately | 5 4 3 3 5*4 3*4 5*4 3 7 5
Crack, crack, there it goes | 5*4 r*4 5*4 r*4 5 4 3*8
""", **{'with': ['ash']})
SONGS.append(dict(id='glasshouse', name='Glasshouse', bpm=132, key=67, scale='minor', low=31, swing=.32, feel='UK garage', about='A word with whoever keeps throwing stones.', colour=['#b48bff', '#101040'], duck=.4, pump=.08, hall=1.8, form=[
 sec('Intro', 8, c, play=[('organ', '..x..x....x..x..')], drums=dict(shaker='x.x.x.x.x.x.x.x.', rim='.......x..x....x'), fx='rise', vox=[V(7, 'juno', 'Crack, crack', '5*4 r*4 5*4', echo=.6)]),
 sec('Verse 1', 16, c, drums=ukg, bass=[('growl', 'x--..x-...x--.x-', dict(vol=.75))], play=[('organ', '..x..x....x..x..', dict(vol=.8))], fx='crash', vox=sing(0, 'juno', """
I heard you said my name again last night | 1 3 3 4*4 3 1 3 4 3*4 1*4
Pretty little rumour in a pretty light | 1 3 3 3 4*4 3 1 3 4 3 5*4
Baby, I can see you through the wall | 3 3 5 4 3 4*4 3 1 1*6
You don't have a curtain there at all | 1 3 3 3 4 2*4 1 7, 1*6""") + rap(8, 'kit', """
Stones in your pocket and dirt on your shoe
Everyone's looking at me, look at you
Polishing windows from morning to noon
Funny how loud you are inside a balloon""", 2)),
 sec('Pre', 8, 'Ebmaj7 F7 Gm7 Gm7', drums=dict(clap='....x.......x...', hat='..x...x...x...x.'), pad=.9, bass=[('sub', 'x-------x-------')], fx='rise roll', stop=12, open=(500, 10000), vox=sing(0, 'ash', """
So go on, throw it | 3 5*4 5*8 3*4 5*8
You were always going to show it | 3 3 5*4 4 5 4 3 4*4 5*6
Go on, throw it | 7*4 7*8 5*4 7*8
And we both know that you know it | 5 5 5*4 5 7 5 5*4 5*8""")),
 sec('Chorus', 16, c, drums=dict(ukg, ohat='..x...x...x...x.'), bass=[('growl', 'x--..x-...x--.x-')], play=[('saw', '..x--x-...x--x..', dict(vol=.9)), ('organ', '..x..x....x..x..', dict(vol=.7))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('Verse 2', 16, c, drums=ukg, bass=[('growl', 'x--..x-...x--.x-', dict(vol=.75))], play=[('ep', 'x-------..x-----', dict(vol=.8))], vox=rap(0, 'vex', """
I sweep the floor of my own front room
Own all my dirt and I own my own broom
You got a chandelier, I got a view
I see the sky and I see right through you""", 2) + sing(8, 'ash', """
You keep a list of every fall | 3 3 5*4 3 4 3 4*4 1*6
I keep a hammer in the hall | 1 3 5*4 3 4 3 2*4 1*6
And I would never, but I could | 3 3 5*4 5 7*4 5 5 4*6
Be careful how you wear that good | 4 5*4 4 3 4 3 4*4 5*6""")),
 sec('Pre', 8, 'Ebmaj7 F7 Gm7 Gm7', drums=dict(clap='....x.......x...', hat='..x...x...x...x.'), pad=.9, bass=[('sub', 'x-------x-------')], fx='rise roll', stop=12, open=(500, 10000), vox=sing(0, 'ash', """
So go on, throw it | 3 5*4 5*8 3*4 5*8
You were always going to show it | 3 3 5*4 4 5 4 3 4*4 5*6
Go on, throw it | 7*4 7*8 5*4 7*8
And we both know that you know it | 5 5 5*4 5 7 5 5*4 5*8""")),
 sec('Chorus', 8, c, drums=dict(ukg, ohat='..x...x...x...x.'), bass=[('growl', 'x--..x-...x--.x-')], play=[('saw', '..x--x-...x--x..', dict(vol=.9)), ('organ', '..x..x....x..x..', dict(vol=.7))], big=True, fx='crash boom', vox=hook),
 sec('Break', 8, c, drums=dict(ukg, cow='...x..x....x..x.'), bass=[('growl', 'x-x-.x-.x-.x-.x-', dict(vol=1.1))], tune=[('scream', 'x-.x-.x-....x-x- x-.x-.x-........ x-.x-.x-....x-x- x---x---x-------', "1 3 4 5 7 5 4 3 1 3 4 7 5 4 3 1", dict(vol=.7))], fx='crash roll', vox=[V(3, 'vex', 'There it goes.', None, 1, last=6, tail=4), V(7, 'all', 'There it goes!', None, 1, last=6, tail=4)]),
 sec('Chorus', 16, c, up=1, drums=dict(ukg, ohat='..x...x...x...x.', ride='x...x...x...x...'), bass=[('growl', 'x--..x-...x--.x-')], play=[('saw', '..x--x-...x--x..', dict(vol=1)), ('organ', '..x..x....x..x..', dict(vol=.7))], arp=[('bell', '1.2.3.2.4.3.2.3.', dict(vol=.5))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('Outro', 4, 'Gm7 Cm7 F7 Gm7', up=1, play=[('organ', '..x..x....x..x..')], fx='fall', vox=[V(1, 'juno', 'Crack, crack', '5*4 r*4 1*8', echo=.7)])]))

# 8 ------------------------------------------------------------------------------------------------ hyperpop
c = 'E B C#m A'
hyp = dict(hard='x...x...x...x...', clap='....x.......x...', ohat='..x...x...x...x.', hat='xxxxxxxxxxxxxxx3'); gal = dict(kick='x..x..x.x..x..x.', snap='....x.......x...', hat='x.x.x.x.x.x.x.x3')
hook = sing(0, 'juno', """
I'm kerosene, kerosene, strike me and run | 3 5 5 5*4 5 5 5*4 6*4 5 3 3*4
A hundred red suns in the shape of someone | 3 5 5 5*4 5*4 3 3 6*4 5 3 5*4
So light me up, light me up, don't be afraid | 3 1' 7 1'*4 7 6 5*4 6*4 5 3 3*4
I've only been waiting my whole life to blaze | 3 4 4 4*4 5 5 3*4 3*4 3 2 1*4
""")
SONGS.append(dict(id='kerosene', name='Kerosene', bpm=152, key=64, scale='major', low=28, feel='Hyperpop', about='Too much of everything, and proud of it.', colour=['#ff6ad5', '#2a0038'], duck=.75, pump=.11, hall=1.6, echo=3, form=[
 sec('Intro', 4, c, arp=[('chip', '1234321234323212', dict(vol=1))], fx='rise', vox=[V(3, 'juno', 'Kerosene', '5 5 1\'*6', echo=.5, formant=1.1)]),
 sec('Verse 1', 16, c, drums=gal, bass=[('b808', 'x--x--x-x--x--x-')], arp=[('chip', '1.3.2.4.1.3.2.4.', dict(vol=.7))], fx='crash', vox=rap(0, 'kit', """
Everyone told me to simmer right down
So I poured myself all over this town
I got a shine that you can't rub off
I got a laugh like a warning cough""", 2) + sing(8, 'ash', """
I tried being water, I tried being stone | 1 3 3 3 5*4 3 r*2 3 5 3 3 2*4
I tried being quiet and good on my own | 1 3 3 3 5*4 3 r*2 3 5 3 2 3*4
But everything pretty I ever have made | 3 5 5 5 6*4 5 r*2 5 6 5 3 5*4
Was made in the heat of a beautiful blaze | 3 4 4 4 6*4 4 r*2 4 5 4 3 2*4""")),
 sec('Pre', 8, 'A B C#m B', drums=dict(clap='x...x...x...x...'), play=[('pluck', 'x.x.x.x.x.x.x.x.', dict(vol=.7))], fx='rise roll', stop=12, open=(400, 14000), vox=sing(0, 'juno', """
Tick, tick, tick, here it comes | 5*4 5*4 5*4 r*2 5 6 5*8
Tick, tick, tick, cover your drums | 6*4 6*4 6*4 r*2 6 6 1' 7*6
Tick, tick, tick, count me in | 1'*4 1'*4 1'*4 r*2 7 6 5*8
Three, two, one | 5*4 r*4 6*4 r*4 7*4""")),
 sec('Chorus', 16, c, drums=hyp, bass=[('b808', 'x-x-x-x-x-x-x-x-')], play=[('saw', 'x-.x-.x-.x-.x-x-', dict(vol=1.1))], tune=[('lead', '................ x-x-x-x-x---x--- ................ x-x-x-x-x-------', "5 6 5 3 5 3 5 6 7 1' 5", dict(vol=.6))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('Verse 2', 8, c, drums=gal, bass=[('b808', 'x--x--x-x--x--x-')], arp=[('chip', '1.3.2.4.1.3.2.4.', dict(vol=.7))], fx='fall', vox=rap(0, 'vex', """
Careful with matches, I'm nine tenths of flame
Wrote it in smoke when they asked for my name""", 2) + rap(4, 'juno', """
Cute little candle, I'm more like the sun
Try to blow me out, honey, everyone's done""", 2)),
 sec('Pre', 8, 'A B C#m B', drums=dict(clap='x...x...x...x...'), play=[('pluck', 'x.x.x.x.x.x.x.x.', dict(vol=.7))], fx='rise roll', stop=12, open=(400, 14000), vox=sing(0, 'juno', """
Tick, tick, tick, here it comes | 5*4 5*4 5*4 r*2 5 6 5*8
Tick, tick, tick, cover your drums | 6*4 6*4 6*4 r*2 6 6 1' 7*6
Tick, tick, tick, count me in | 1'*4 1'*4 1'*4 r*2 7 6 5*8
Three, two, one | 5*4 r*4 6*4 r*4 7*4""")),
 sec('Chorus', 16, c, drums=hyp, bass=[('b808', 'x-x-x-x-x-x-x-x-')], play=[('saw', 'x-.x-.x-.x-.x-x-', dict(vol=1.1))], tune=[('lead', '................ x-x-x-x-x---x--- ................ x-x-x-x-x-------', "5 6 5 3 5 3 5 6 7 1' 5", dict(vol=.6))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('Meltdown', 8, 'C#m C#m A A', drums=dict(hard='x.......x.......', rock='....X.......X...', crash='x...............'), bass=[('b808', 'x-------x---g---', dict(vol=1.1))], play=[('guitar', 'x-------x-x-x---', dict(vol=.8))], fx='boom', vox=rap(0, 'all', """
Burn, burn, burn, burn""", 2, last=24) + rap(4, 'all', """
Burn, burn, burn, burn""", 2, last=24)),
 sec('Quiet', 8, 'A E B C#m', pad=.8, play=[('piano', 'x-------x-------', dict(root=1))], fx='rise', stop=12, vox=sing(0, 'juno', """
And if I burn right down to the floor | 3 5 5 6*4 5 6 5 3*4 5*6
I will have lit up the room once more | 5 6 5 5 7*4 7 5 5*4 3*8
And someone will find in the ash and the grey | 3 4*4 4 4 6*4 4 3 5*4 4 3 2*4
One little ember that wants to stay | 3 3 3 5 5*4 4 4*4 2 1*8""")),
 sec('Chorus', 16, c, up=2, drums=dict(hyp, ride='x...x...x...x...'), bass=[('b808', 'x-x-x-x-x-x-x-x-')], play=[('saw', 'x-.x-.x-.x-.x-x-', dict(vol=1.15))], arp=[('chip', '1234321234323212', dict(vol=.6))], tune=[('lead', '................ x-x-x-x-x---x--- ................ x-x-x-x-x-------', "5 6 5 3 5 3 5 6 7 1' 5", dict(vol=.6))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('Out', 1, 'E', up=2, arp=[('chip', '1234321234323212', dict(vol=1))], fx='boom', vox=[V(0, 'juno', 'Kerosene', '5 5 1\'*6', echo=.6)])]))

# 9 ------------------------------------------------------------------------------------------------ funky, sunny
c = 'Gmaj7 A7 F#m7 Bm7'
fun = dict(kick='x..x..x...x.....', clap='....x.......x...', hat='x.xxx.x.x.xxx.x.', tom='..............x.', shaker='xoxoxoxoxoxoxoxo'); light = dict(kick='x.......x.x.....', snap='....x.......x...', hat='x.x.x.x.x.x.x.x.')
hook = sing(0, 'ash', """
Take the last train to nowhere with me | 5 6 1'*4 6*4 5 5 6*4 5 3*6
Every seat is a window seat | 3 3 5*4 3 3 5*4 6 5*8
We got chips and a melody | 5 6 1'*4 6 5 6 5 3*8
Last train, last train, nowhere to be | 5*4 3*4 5*4 3*4 5 3 2 2*6
""", **{'with': ['juno']})
SONGS.append(dict(id='last-train', name='Last Train to Nowhere', bpm=112, key=62, scale='major', low=30, swing=.14, feel='Funk pop', about='Four friends, one missed train and no hurry at all.', colour=['#ffcf3f', '#123a6b'], duck=.35, pump=.09, hall=1.7, form=[
 sec('Intro', 4, c, play=[('clean', '..x..x.x..x.x..x', dict(vol=.9))], drums=dict(snap='....x.......x...', shaker='xoxoxoxoxoxoxoxo'), fx='rise'),
 sec('Verse 1', 16, c, drums=light, bass=[('slap', 'x..x..o.x.x..5.o')], play=[('clean', '..x..x.x..x.x..x', dict(vol=.7))], fx='crash', vox=sing(0, 'ash', """
We missed the last train by a minute or two | 3 5 5 6*4 5 3 3 5 3 2 3*4
You laughed so hard that you lost a shoe | 3 5 5*4 5*4 3 2 5 3 3*6
Nobody's mad, there is nowhere to be | 3 3 3 5*4 r*2 3 3 5 3 2 3*4
Four silly foxes and one set of keys | 3 5 5 6 5*4 3 2 3*4 2 1*4""") + sing(8, 'juno', """
The city is humming a tune in its sleep | 5, 1 1 1 3*4 1 1 3 1 6, 5,*4
There's rain on the rails and there's gum on our feet | 1 3 3 3 5*4 3 3 5 3 2 3*4
You split up the snacks like a treasure, a prize | 3 5 5 5 6*4 5 3 6 5 3 5*4
With half of the moon in the white of your eyes | 3 4 4 4 6*4 4 3 4 3 2 2*4""")),
 sec('Pre', 4, 'Em7 A7', drums=dict(clap='x...x...x...x...', kick='x...x...x...x...'), bass=[('slap', 'x.x.x.x.x.x.x.x.')], pad=.7, fx='rise roll', stop=12, vox=sing(0, 'juno', """
And I don't want to know what time it is | 3 4 5*4 4 3 4 5*4 4 3 4*6
If it isn't time for this | 5 5 6 6 1'*4 7 1'*10""")),
 sec('Chorus', 8, c, drums=fun, bass=[('slap', 'x..x..o.x.x..5.o')], play=[('clean', '..x..x.x..x.x..x', dict(vol=.7)), ('brass', '......x-......x-', dict(vol=.8))], arp=[('bell', '1...3...2...4...', dict(vol=.5))], big=True, fx='crash boom', vox=hook),
 sec('Verse 2', 8, c, drums=light, bass=[('slap', 'x..x..o.x.x..5.o')], play=[('clean', '..x..x.x..x.x..x', dict(vol=.7))], vox=rap(0, 'kit', """
Platform nine with a broken machine
Vex found a coin from two thousand fifteen
Juno is dancing with somebody's dog
Ash wrote a chorus on glass in the fog""") + rap(4, 'vex', """
I don't do sunshine, I don't do cute
But I'll hold the bags and I'll hum like a flute
Tell anybody and I will deny
That I saw the sun come up, and I cried""")),
 sec('Pre', 4, 'Em7 A7', drums=dict(clap='x...x...x...x...', kick='x...x...x...x...'), bass=[('slap', 'x.x.x.x.x.x.x.x.')], pad=.7, fx='rise roll', stop=12, vox=sing(0, 'juno', """
And I don't want to know what time it is | 3 4 5*4 4 3 4 5*4 4 3 4*6
If it isn't time for this | 5 5 6 6 1'*4 7 1'*10""")),
 sec('Chorus', 8, c, drums=fun, bass=[('slap', 'x..x..o.x.x..5.o')], play=[('clean', '..x..x.x..x.x..x', dict(vol=.7)), ('brass', '......x-......x-', dict(vol=.8))], arp=[('bell', '1...3...2...4...', dict(vol=.5))], big=True, fx='crash boom', vox=hook),
 sec('Brass', 8, c, drums=dict(fun, cow='x...x...x...x...'), bass=[('slap', 'x..xo.x.x..xo.5.')], tune=[('brass', "x-.x-.x---..x-x- x-.x-.x---...... x-.x-.x---..x-x- x-x-x-x-x---....", "4 6 1' 6 5 5 6 5 3 5 7 5 3 6 5 3 5 6", dict(vol=1.5))], fx='crash', vox=[V(3, 'all', 'All aboard!', None, 1, last=6, tail=4), V(7, 'kit', 'Mind the gap!', None, 1, last=6, tail=4)]),
 sec('Breakdown', 4, 'Gmaj7 A7', drums=dict(clap='x...x...x...x...'), fx='rise roll', stop=14, vox=sing(0, 'all', """
Last train, last train, nowhere to be | 5*4 3*4 5*4 3*4 5 3 2 2*6
Last train, last train, nowhere to be | 5*4 3*4 5*4 3*4 5 3 5 5*6""", vol=.7)),
 sec('Chorus', 16, c, up=2, drums=dict(fun, ohat='..x...x...x...x.'), bass=[('slap', 'x..x..o.x.x..5.o')], play=[('clean', '..x..x.x..x.x..x', dict(vol=.7)), ('brass', '......x-......x-', dict(vol=.9)), ('saw', 'x-------x-------', dict(vol=.5))], arp=[('bell', '1...3...2...4...', dict(vol=.5))], big=True, fx='crash boom', vox=hook + [(b + 8,) + tuple(r) for b, *r in hook]),
 sec('Outro', 4, 'Gmaj7 A7 Dmaj7 Dmaj7', up=2, play=[('clean', '..x..x.x..x.x..x', dict(vol=.9))], drums=dict(snap='....x.......x...'), fx='fall', vox=[V(2, 'juno', 'Nowhere to be', '5 3 2 1*10', echo=.6)])]))

# 10 ----------------------------------------------------------------------------------------------- the last song
c = 'C G Am F'
anth = dict(kick='x.....x.x.......', rock='....X.......X...', hat='x.x.x.x.x.x.x.x.', crash='x...............' + '.' * 48); soft = dict(soft='x.......x.......', rim='....x.......x...', shaker='x.x.x.x.x.x.x.x.')
hook = sing(0, 'juno', """
Stay till the sun comes, stay till the light | 5*4 3 5 5*4 5*2 1'*4 7 5 5*4
Don't let the good ones end with the night | 7*4 5 5 5*4 5*2 6*4 5 5 5*4
If all that we are is a moment, alright | 3 5*4 5 5 6*4 5 3 5 3 3 5*4
Then stay till the sun comes, stay | 5 6*4 5 5 6*4 5*2 1*12
""", 1, half=1, **{'with': ['ash']})
hook2 = sing(4, 'juno', """
Stay till the sun comes, stay till it's gold | 5*4 3 5 5*4 5*2 1'*4 7 5 5*4
Give me one story nobody has told | 7*4 5 5 5*4 5 6*4 5 5 5 5*2
And when we are ash and the music is dust | 3 5*4 5 5 6*4 5 3 5 3 3 5*4
There will still be a light on for us | 5 6*4 5 5 6*4 5*2 5 5 1*8
""", 1, half=1, **{'with': ['ash']})
SONGS.append(dict(id='stay-till-the-sun', name='Stay Till the Sun', bpm=78, key=60, scale='major', low=29, gtr=36, feel='Slow anthem', about='The party is over and nobody wants to say so.', colour=['#ff9a62', '#1a2350'], duck=.15, pump=.08, wet=.32, hall=3.0, ring=4, form=[
 sec('Intro', 2, 'C F', play=[('piano', 'x---x---x---x---', dict(root=1))]),
 sec('Verse 1', 8, 'C G Am F', play=[('piano', 'x---x---x---x---', dict(root=1))], pad=.35, vox=sing(0, 'juno', """
The bottles are empty, the speakers are dead | 1*1 3*1 3*1 3*2 3*1 2*1 2*2 5*1 3*1 2*1 3*3
There's glitter asleep on the side of your head | 1*1 2*1 2*1 2*2 2*1 1*1 7,*2 2*1 2*1 1*1 2*3
And nobody's saying the thing that we know | 1*1 3*1 3*1 3*2 3*1 2*1 3*2 5*1 3*1 1*1 1*3
That morning is coming and somebody goes | 3*1 4*1 4*1 4*2 4*1 3*1 1*2 3*1 2*1 1*1 1*3""", 1) + sing(4, 'ash', """
You're counting the scratches along the guitar | 3*1 5*1 5*1 5*2 5*1 3*1 3*2 6*1 5*1 3*1 5*3
I'm counting the reasons you won't take the car | 3*1 5*1 5*1 5*2 5*1 3*1 2*2 5*1 3*1 2*1 2*3
There's coffee, there's rain and the roads are asleep | 3*1 5*1 5*1 5*2 6*1 5*1 5*2 6*1 5*1 3*1 5*3
There's one more bad dance that we promised to keep | 3*1 4*1 4*1 4*2 6*1 4*1 4*2 5*1 4*1 3*1 1*3""", 1)),
 sec('Chorus', 8, c, drums=soft, bass=[('sub', 'x-------x-------')], play=[('piano', 'x---x---x---x---', dict(root=1)), ('clean', 'x-------x-------', dict(vol=.6, strum=.02))], pad=.6, big=True, fx='crash', vox=hook + hook2),
 sec('Verse 2', 8, c, drums=dict(soft, hat='x.x.x.x.x.x.x.x.'), bass=[('sub', 'x-----x-x-------')], play=[('piano', 'x-------x-------', dict(root=1))], arp=[('clean', '1.2.3.2.4.2.3.2.', dict(lo=60, vol=.6))], vox=rap(0, 'vex', """
I never say much, so I'll say it one time
I walked in alone and I leave with a line
Four pairs of footprints asleep in the snow
I'd know every one of you anywhere, so""", 1, speed=.92) + rap(4, 'kit', """
Slow down the clock, put a chair on the door
I got a joke that you've not heard before
And if you all laugh then I'll tell it again
And if you all leave I will tell it to them""", 1, speed=.92)),
 sec('Chorus', 8, c, drums=anth, bass=[('grit', 'x-x-x-x-x-x-x-x-')], play=[('guitar', 'x-------x-------', dict(vol=.7)), ('piano', 'x---x---x---x---', dict(root=1))], pad=.7, big=True, fx='crash boom', vox=hook + hook2),
 sec('Solo', 4, 'F G Am C', drums=anth, bass=[('grit', 'x-x-x-x-x-x-x-x-')], play=[('guitar', 'x-------x-------', dict(vol=.65))], tune=[('solo', "x---x-x-x------- x---x-x-x---x--- x---x-x-x---x-x- x---------------", "6 5 6 1' 7 6 5 2 5 6 5 6 1' 7 6 5", dict(vol=1.1, oct=0))], pad=.6, fx='crash'),
 sec('Hush', 4, 'F C G Am', play=[('piano', 'x-------x-------', dict(root=1))], pad=.4, padsound='choir', fx='fall rise roll', stop=12, vox=sing(0, 'juno', """
Teeth and neon, fading slow | 5*4 5 6*4 5*4 r*2 5 3 5*6
All the lights I used to know | 3*4 3 5*4 3*4 r*2 3 2 3*6
Look like stars when you're this far down | 5*4 5 7*4 5 r*2 5 6 5 5*4
Look like morning over town | 6*4 6 1'*4 6 r*2 6 5 5*4""", 1, half=1)),
 sec('Chorus', 8, c, up=2, drums=dict(anth, ride='x...x...x...x...', tom='..............xx'), bass=[('grit', 'x-x-x-x-x-x-x-x-')], play=[('guitar', 'x-------x-------', dict(vol=.75)), ('piano', 'x---x---x---x---', dict(root=1))], pad=.8, padsound='choir', arp=[('bell', '1...3...2...4...', dict(vol=.5))], big=True, fx='crash boom', vox=hook + hook2),
 sec('Outro', 4, 'C G F C', up=2, play=[('piano', 'x---x---x---x---', dict(root=1))], pad=.4, vox=[V(0, 'ash', 'Stay, stay', '5*8 3*8', echo=.5), V(2, 'juno', 'Stay', '1*14', echo=.6)])]))
