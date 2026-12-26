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

## The YouTube channel

Arthur asked on 26 December 2026 for everything needed to put the songs on YouTube. The channel is https://www.youtube.com/channel/UCf9Qs0CiubilRG-pftYCE2A (@TeethNeon), and he does the uploading himself. No Signal goes up as its music video. The other nine have lyric videos, filmed from the album's own stages.

- `stage/main.js`: the lyric videos. It uses `../album.js`, `../foxes.js` and `../scenes.js`, so a new song, cast or stage changes its video too. `plan()` picks the shots: a new one when someone else sings, when the song changes section, or on a bar line every four or five seconds, and a cut puts everyone in place so nobody walks through anybody. `camera()` says where each kind of shot points. The first five seconds carry the song's name and "Made with ElevenMusic".
- `stage/render.py`: `sheet static` saves one picture per shot to look over, `film static kerosene` films them, about five minutes a song on two cores. The films are 140 to 280 MB each, so they are not kept here.
- `stage/art.js` and `art.py <folder>`: the profile picture, banner, watermark and ten thumbnails. Phones show only the middle 1546 by 423 of the banner, so the name and all four foxes fit inside it. `--guide` draws that box.
- `youtube/songs.json`: the channel's text, and the hook, tags and hashtag for each song.
- `youtube/make.py <folder>`: caption files, titles, descriptions and tags, with lyrics and singers from `album.js`.
- `youtube/page.py <folder> <out.html>`: the page he copies it all from.

To make the kit again: `make.py`, then `art.py`, then `page.py`, all on the same folder. If a song's recording changes, film it again too.

Rules that apply: ElevenMusic's free plan allows commercial use only with a "Made with ElevenMusic" credit, and doesn't allow release on streaming services such as Spotify (terms read 26 December 2026). YouTube lists AI-generated music among the things to declare when uploading.

For YouTube, No Signal was encoded again from the film's own parts at about 9 Mbit/s, sharper than the copies on the site.
# Teeth & Neon

`teeth-and-neon/` is the second one, for the title track. On 26 December 2026 Arthur asked for a video like No Signal's. So far it is a 30-second cut for his opinion: bars 30 to 48, in one piece, nothing published. It borrows `../no-signal/kit.js`; its own tools (neon tubes, wet streets, rain, the city) are in `tools.js`, the shots in `film.js`, the order in `main.js`, and `render.py sheet 1 2 3` makes one contact sheet to check before filming.

The idea: a city that locks its doors and puts up a NO FOXES sign. Eyes wake up in a drain, the NO burns out, they climb the gate, bite the skyline on each "bite", surprise a chicken shop, and light the whole city up with their own face. Pictures wait for words: the grins on "more", NO dies on "low", the sign on "teeth" and "neon", the jaws on "bite", the city on "light".
