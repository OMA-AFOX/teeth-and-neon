# Music videos

`no-signal/` is the first one: the whole song, three minutes, drawn in code. Arthur picked the song, liked a 30-second cut ("fantastic") on 24 December 2026, and asked for the full version. He called the full one "fantastic" too, and it went on the site's Video section on 25 December 2026.

It's watched at `../no-signal/` (live: afox.im/experiments/teeth-and-neon/no-signal/): `no-signal.mp4`, a smaller `no-signal-720.mp4` for phones, `poster.jpg`, and `lyrics.vtt`, made from the words in `album.js`. The card on the experiments page is `public/experiments-art/no-signal-video.jpg` in arthur-fox-consulting. Both pictures come from `cover.js`: `film.cover(1200, 800)` in the console gives the card, with its play button and MUSIC VIDEO tag, which he asked for so that it's clear what it is.

The page gives phones one plain file with nothing to choose between, because Arthur could not load the first version (two `<source>`s and a caption track) on his phone on 25 December 2026. This version loaded for him. The exact cause was never confirmed.

If a scene changes, film again with `--keep`, then make the two copies with ffmpeg in two passes: `-vf hqdn3d=3:2:5:5 -b:v 1850k -maxrate 4000k -bufsize 8M`, and `-vf hqdn3d=3:2:5:5,scale=1280:720 -b:v 850k -maxrate 1900k -bufsize 3800k`, both with `-movflags +faststart` and 192k AAC sound. The first filter softens the film grain, which otherwise doubles the size. Keep every file under 50 MB, or GitHub complains.

## Files

- `kit.js`: drawing tools. The foxes come from `../foxes.js`, so they always match the album. `lit()` draws foxes on their own layer and lights them for the scene. The car, northern lights and pines are here too.
- `film.js`: the shots from the 30-second cut, and the helpers every shot uses (`mouth`, `beat`, `pump`, `closeUp`, `clearing` ...).
- `full.js`: the shots the full video adds, in the order they appear.
- `main.js`: the running order. `FULL` says which bar each shot starts on. One bar is 1.37945 seconds (174 bpm) and the film runs with the song from its first moment, so every cut lands on a bar line. `draw(t)` paints any moment, always the same way.
- `cover.js`: the card and the poster.
- `render.py`: `stills 1.0 5.2` saves single frames, `film out.mp4 ../../audio/no-signal.mp3` films everything, `cut30` in place of `film` makes the short cut. 1920 by 1080, 30 frames a second. Needs playwright with chromium, and ffmpeg. The master is large because of the film grain, so make a copy to share.

Open `no-signal/index.html` through any local web server and call `film.draw(75)` in the console to look at a moment.

## How it follows the song

Mouths open on each word, and the fox who sings is the one `../album.js` names, so a change of cast there changes the video too. Juno sings verse one and the choruses, Kit and Vex rap a verse each, Ash sings "higher, higher". In the last chorus everyone sings along. Some pictures wait for a word: the phone meets the water on "river", the deer lines up with the crack on "horn", the stamp comes down on "better", the needle drops on "nothing".

## The story

| Bars | Song | Picture |
| --- | --- | --- |
| 0 | Intro | A city that never stops talking. Four foxes in a red car, and a phone that won't stop |
| 8 | Verse one, Juno | The phone goes in the river. The road is a ribbon, the moon is a drum. The old map, the crack in the windscreen that makes a unicorn, signs that say close, boots on the dash |
| 24 | Higher, higher, Ash | The climb, and the four signal bars fall down |
| 32 | Chorus | The car leaps into the northern lights. The whole world calls and nobody picks up |
| 48 | Verse two, Kit | Flat, bright and quick: map, grid, chain and record fly off as he names them |
| 56 | Verse two, Vex | Masts that walk and search in red, crows asleep on the phone lines, an empty post he steps out of, a tape in the trees |
| 64 | Higher again | Up the mountain and off the edge, in front of the moon |
| 72 | Chorus | The lights become a road in the sky. A small planet of their own |
| 88 | Drift, Juno | The foxes are constellations. They go out one by one, fall, and are sitting round a fire: "stars that stopped sending out a light, to be warmer where we are" |
| 104 | Last chorus | Round the fire till the sun comes up. In the city the messages pop and the windows go dark |
| 120 | Outro | The road at dawn. Downstream, the phone has washed up and a frog moves in |

`foxes.js` gained moods for this: `soft` relaxes the eyes, `joy` closes them in a smile, `rest` closes them gently. The album player doesn't use them yet.
