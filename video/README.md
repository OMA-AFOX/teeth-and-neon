# Music videos

`no-signal/` is the first one: a 30-second cut made on 24 December 2026, so Arthur can judge the look before a full-length video is made. He picked the song. It is not on the site.

- `kit.js`: drawing tools. The foxes come from `../foxes.js`, so they always match the album. `lit()` draws foxes on their own layer and lights them for the scene. The car, northern lights and pines are here too.
- `film.js`: one function per shot, and `SHOTS` with when each starts. `draw(t)` paints any moment, always the same way. `EDIT` says which parts of the song are used. Cuts land on bar lines (174 bpm, 1.37945 seconds a bar), and mouths open on each word using the times in `../album.js`.
- `render.py`: `python3 render.py stills 1.0 5.2` saves single frames to `/tmp/film`. `python3 render.py film out.mp4 ../../audio/no-signal.mp3` films it all in about three minutes, at 1920 by 1080 and 30 frames a second. Needs playwright with chromium, and ffmpeg. The master is large because of the film grain, so make a copy with `-crf 24` to share.

The story: a phone that never stops goes in the river, its messages float away, the four signal bars fall one by one, and on the drop the car leaps into a sky full of northern lights. The band dance in the headlights by a lake, then become stars. That last part comes from the words in the song's quiet section.

For the full video, still to draw: Kit's and Vex's verse, the rest of verse one, and the quiet section ("tell them we were only stars").
