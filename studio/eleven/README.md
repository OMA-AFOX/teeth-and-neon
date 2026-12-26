# How the songs are made, and how the foxes stay in time

Written on 24 December 2026 for whoever works on this next.

## Where this stands

25 December 2026: **all ten songs are the new ones**, and the first version's instrumentals are gone. Loud Mouth has been through three styles. Arthur turned down rap rock (takes A, B) and wasn't keen on drumline pop (C, D), so it is now dark disco (F), sung low rather than shouted. With that one on the album he said Loud Mouth is "way better now" (26 December), so it stays. He was also sent a trip-hop version (G) to compare. To use G instead: put its share id in `picks.json`, set the tempo to 88 and `feel` to Trip-hop, and check the beat and the voices. His favourites so far are Teeth & Neon, Static, Paper Crown and No Signal, the moody and melodic ones.

On 26 December 2026 Arthur re-listened to everything: "they all sound like hits". Favourites: No Signal, Teeth & Neon, Static and Loud Mouth. Least liked: Kerosene, for its rock and shouting. He finds Glasshouse's lyrics weak, and says what's missing overall is soul: words that come out of each fox's own history. He also wants each fox's voice more consistent on the next album, whatever the genre.

**The running order** was changed the same day, because he felt the album didn't progress. It now follows one night. It arrives loud (Teeth & Neon, Loud Mouth), catches fire (Matchstick, Kerosene), gets talked about (Glasshouse), ends up alone with a phone and then with no mask (Static, Paper Crown), throws the phone away and leaves (No Signal), gets lost with friends (Last Train), and sees the morning (Stay Till the Sun). The order is the order of `songs.json`.

## What comes next

**The first album is finished. Don't change its songs or words.** Arthur said so on 26 December 2026: his notes on lyrics, histories and voices are for the next songs and the next album.

Arthur wants a second album (26 December 2026). His brief: give each fox a detailed history they overcame, so there is something broken driving them that seeps into the lyrics. His own start on Vex: abandoned by his father, looked after himself and his mum, grew up in a rough neighbourhood, shrugs it off, sees the good in people, with some darkness in him. He also wants a better progression between songs, a variety of genres, and voices that stay the same.

A first draft of all four histories, a rewritten Glasshouse and a plan for ten songs is in his Claude document "Teeth & Neon: who they are". He hasn't approved any of it yet. Once he has, put the agreed version in this repo.

For the voices, ElevenMusic has a feature called Vocals (July 2026) that keeps one voice across songs. Nobody has tried it here yet. Find out first whether two of them can share a song.

## The short version

1. The words are ours. They were written for the first version of the album in `../songs.py` and haven't changed.
2. [ElevenMusic](https://elevenmusic.io) (model v2.5) makes each whole song, vocals and band together, from a description and those words. Both are in `prompts/`, one file per song, exactly as they were typed in.
3. Each song's page there also holds a time for every word and a length for every section. Those are saved in `takes.json`, for every take, not only the ones used.
4. `picks.json` says which take each song uses.
5. `build.py` puts the audio and those times together into `../../album.js`, and the player does the rest.

## Files

- `prompts/<id>.md`: the description, the words with their tags, and the length setting. Chaos was off, and the title was the song's name.
- `takes.json`: `sections` is ElevenMusic's own plan (tag, length in ms, words split by `/`, the style of that section). `words` is `word|start ms|end ms`. A word with no length was planned but not sung.
- `songs.json`: name, tempo, colour and blurb for each song, and who sings each line. This is where the singer names on screen come from.
- `picks.json`: song id to the share id of the take in use.
- `build.py` and `look.py`: described below. `who.py` hears who really sings each part, see The band.

## Rebuilding

Download the picked takes from ElevenMusic, put them in one folder and run:

```
pip install numpy scipy      # and have ffmpeg
python3 studio/eleven/build.py <folder>
```

It matches files by title, warns if a file's length doesn't fit the picked take, evens out the loudness to -11 LUFS, writes `audio/<id>.mp3`, and rebuilds `album.js`. A file called `<id>-instrumental.mp3` is optional, and turns on the Vocals button for that song.

Songs with no file keep what they had, so new songs can go in a few at a time and the album always works. A song made with ElevenMusic has `eleven: 1`, which puts the credit on the page while it plays.

**Then look at it.** `python3 studio/eleven/look.py` opens the album, stops every song on a line in every section, and saves a sheet of pictures per song to `/tmp/look`. It also checks that every line shows at its time and fits the screen. Add `--phone` for a phone, or song ids for only those songs. `python3 studio/eleven/voices.py <folder>` checks the words against the singing: in the first three songs they were within 0.04 seconds all the way through.

To check the words and dances before there is any audio, run `build.py --preview` and then `look.py --preview`. All ten songs passed that on 24 December 2026, on a desktop and a phone.

## How the picture follows the music

`album.js` has, for each song:

- `words`: every sung line, with `t` and `e` (start and end), `who` sings it, `with` whom, `w` (the start of each word) and `s` (its section). The singer steps forward, opens their mouth on each word, and the words light up from this.
- `off` and `bar`: the time of the first downbeat and the length of a bar. Every dance step is counted from these. `build.py` finds them by listening. It tries tempos within 1% of the one we asked for, then picks the downbeat that has the bass, the chord changes and the section starts on it.
- `grid`: only there if the song's tempo wanders. It holds the start of every bar, and the player follows it instead. `build.py` decides by itself, and prints which it chose.
- A song can come out slightly slower or faster than asked. Teeth & Neon is a steady 145, not 146. The section times in `takes.json` are ElevenMusic's plan at the asked tempo, so `build.py` stretches them to the real one. The word times are from the real singing and need no change.
- `skips`: for a band that drops beats, as `[seconds, how many beats]`, set by hand in `songs.json`. The drumline Loud Mouth had half a bar missing just before verse 2, and Kerosene comes back a beat off for its last chorus. The words show this best: rapped lines nearly always start on a downbeat, so if they start on beat 1 in one verse and beat 3 in the next, beats were dropped in between.
- This was tested on the first version's ten songs, where the right answer is known, both as they are and with their speed bent by up to 0.8%. The tempo was right every time, and bars were usually within 0.02 seconds, slipping by up to 0.3 in some quiet passages when the speed was bent. The one miss was Glasshouse, half a beat early because of its shuffle. If a song looks off the beat, add `"nudge": 0.5` (in beats) to it in `songs.json`. `build.py` prints CHECK when it isn't sure.
- `later` in `songs.json`: sections that should begin a bar after the plan's nearest one, by number from 0. Kerosene's choruses need it, because the band stops for a moment first and the big dance would start in the silence.
- `secs`: name, first bar, number of bars and start in seconds. **The names matter.** `player.js` picks the dance from them: Chorus, Drop, Dance, Brass, Riff, Solo, Meltdown and "Last ..." are big; Intro, Bridge, Hush, Quiet, Drift and Outro sway; Pre and Build bounce; anything else grooves. `NAMES` and `OWN` in `build.py` turn ElevenMusic's names into these.
- `e` and `lo`: loudness and bass, 20 times a second, as one character each. Lights and speakers move to them.

Each song's stage is in `scenes.js`, under its id. Some change as the song goes on: the sun rises through Stay Till the Sun, and the paper crown gets wet from the bridge onwards (`part` in `player.js`).

## The band

Say the same thing about each singer every time, so they stay the same people:

- **Juno**: confident young British woman, close, breathy, gritty
- **Ash**: warm raspy man
- **Vex**: deep menacing or dry male rapper
- **Kit**: quick cheeky young male rapper
- All of them: very human, loud and upfront, with audible breaths

Tag every section with who sings it, as in `[Verse 1 - Vex, deep male rap]`. ElevenMusic doesn't promise the same voice twice, so listen for it.

**Show the fox you hear, not the one you asked for.** On 24 December 2026 Arthur noticed Juno rapping with a man's voice. ElevenMusic had been asked for four voices, but in most songs it gave one man all the men's verses, and four of Juno's verses too. The audio stayed and the foxes were cast again to match, with these rules:

- **Juno**: every woman's voice, and never a man's
- **Ash**: the men's singing
- **Vex**: the low, heavy rap
- **Kit**: the quicker, higher rap
- **One voice, one fox**: if the same man does a whole verse, the same fox stays for it, even if the words were written for two

For every new song, before it goes live: run `python3 studio/eleven/who.py <id>` (it says what it needs at the top), change the names in `songs.json` where it disagrees, then run `python3 studio/eleven/build.py --cast`. That changes only who sings, never the sound or the timing. Listen when `woman` is near 0.5: a whisper, a shout or a lot of singers together can't be told apart this way. In the choruses both sing, so the number means little there. Closest calls so far: Glasshouse verse 2 (Kit, then Ash), Paper Crown's opening "Ooh" (Ash), who leads Loud Mouth's choruses (Ash, with Juno), and the last line of Last Train (Juno). In the last four songs the words were written for one fox and sung by another in seven places, among them Kerosene, where one man raps everything (Kit), and Stay Till the Sun, where Juno sings all of verse 1 and one man raps all of verse 2 (Vex).

## All the takes

These links only open for the account that made them, unless they are shared.

| Song | Takes |
| --- | --- |
| Teeth & Neon | **[A](https://elevenmusic.io/tracks/qJr3pREbRPqKDcYn) 2:59, 0 words missed** (picked)<br>[B](https://elevenmusic.io/tracks/ZOUKrkbgXxCwhpB0) 2:59, 14 words missed |
| Loud Mouth | [A](https://elevenmusic.io/tracks/DEBXqQ6IoT9wz5t4) 3:04, 3 words missed, rap rock, turned down<br>[B](https://elevenmusic.io/tracks/IMVF1ytgWm8DKu1W) 3:04, 3 words missed, rap rock, turned down<br>[C](https://elevenmusic.io/tracks/VOrquGBhkgkjMl48) 3:00, 4 words missed, drumline pop<br>[D](https://elevenmusic.io/tracks/pDsKNEPT3-UfucPB) 3:00, 0 words missed, drumline pop, turned down<br>[E](https://elevenmusic.io/tracks/uGuuxYCAud6UqN87) 3:10, 2 words missed, dark disco<br>**[F](https://elevenmusic.io/tracks/3FANgAOARSOZMciX) 3:10, 0 words missed, dark disco** (picked)<br>[G](https://elevenmusic.io/tracks/tHUCFtWb43wlnmYh) 3:55, 1 words missed, trip-hop, sent to Arthur to compare<br>[H](https://elevenmusic.io/tracks/5MhSoowPWtnycVpY) 3:55, 7 words missed, trip-hop |
| Static | **[A](https://elevenmusic.io/tracks/_Jkx7kQy5mg4KTkH) 3:04, 0 words missed** (picked)<br>[B](https://elevenmusic.io/tracks/SJxVBhGi3D73g9rM) 3:04, 4 words missed |
| Matchstick | [A](https://elevenmusic.io/tracks/6N2Ca_YTSFCDEAuq) 3:10, 17 words missed<br>[B](https://elevenmusic.io/tracks/II75RkNsPvE5RCs7) 3:10, 17 words missed<br>[C](https://elevenmusic.io/tracks/8IUigiEpgFzZKciH) 3:30, 6 words missed<br>**[D](https://elevenmusic.io/tracks/aHfPVPoFC_hc3CZP) 3:30, 4 words missed** (picked) |
| Paper Crown | **[A](https://elevenmusic.io/tracks/nCnEh3N2zxuEdLOc) 3:00, 9 words missed** (picked)<br>[B](https://elevenmusic.io/tracks/GGZGrFeJgG-qG4ae) 3:00, 13 words missed |
| No Signal | **[A](https://elevenmusic.io/tracks/uF8KDF0T7BbkrdaR) 3:01, 0 words missed** (picked)<br>[B](https://elevenmusic.io/tracks/RBkwCsE3YGmWOcnh) 3:01, 2 words missed |
| Glasshouse | **[A](https://elevenmusic.io/tracks/qAmv0HdFarA7A7II) 3:00, 4 words missed** (picked)<br>[B](https://elevenmusic.io/tracks/NGayD8AsQsXTZbhY) 3:00, 13 words missed |
| Kerosene | **[A](https://elevenmusic.io/tracks/GOD-6gZhKEqH1Dba) 3:00, 3 words missed** (picked)<br>[B](https://elevenmusic.io/tracks/WBU5cBbuo9EDDtWs) 3:00, 9 words missed |
| Last Train to Nowhere | [A](https://elevenmusic.io/tracks/_PedmYmKJwrJ6vCb) 3:00, 18 words missed<br>**[B](https://elevenmusic.io/tracks/TCzyGpS6fTxxkYYs) 3:00, 0 words missed** (picked) |
| Stay Till the Sun | [A](https://elevenmusic.io/tracks/_I1AJ9_mo5WeqXIr) 3:00, 15 words missed<br>[B](https://elevenmusic.io/tracks/gJ4nd6d6oruWQh4B) 3:00, 15 words missed<br>[C](https://elevenmusic.io/tracks/3JhE-N06GWh8WUh2) 3:45, 2 words missed<br>**[D](https://elevenmusic.io/tracks/gMiP-KOFp5Kp_NVZ) 3:45, 0 words missed** (picked) |

"Missed" counts single words in the timing data. One or two are usually slips in the timing. A run of them is a line that wasn't sung, and `build.py` leaves it off the screen. This was checked from the data, not by ear.

## Adding or changing a song

1. Write the words, tag the sections, and make it on ElevenMusic. Two takes come back each time.
2. Give it enough time. At 3:00, Matchstick and Stay Till the Sun both lost lines from a chorus, and the same words at 3:30 and 3:45 didn't. Slow songs need the most: Stay Till the Sun missed lines at 3.5 seconds a line and sang them all at 4.75.
3. Open the take's page while signed in. The page's data has `words_timestamps` and `composition_plan.chunks`. Copy them into `takes.json` in the same shape.
4. Put the take in `picks.json`, download it, and run `build.py`. A new song also needs an entry in `songs.json` and a stage in `scenes.js`.

## ElevenMusic's limits (free plan, December 2026)

- 25 songs a day, two at a time, and 5 downloads and 5 stem splits a day. Pro was $9.99 a month, with no limit on downloads.
- Free songs may be used commercially if they carry the credit "Made with ElevenMusic". It is in `index.html`: keep it.
- It can't put a new singer on an instrumental you upload and let you download the result. That is why the first version's instrumentals weren't kept.

## What was tried before

1. **Version 1** (`../songs.py`, `../band.py`, `../singer.py`): everything made in code, with Kokoro's speaking voice bent into singing. The songs and instrumentals were liked, the voices sounded robotic. It is what is in the repo's history before this change.
2. **SoulX-Singer and VoxCPM2** on a rented graphics card (branch `claude/human-voice`): the right notes and clear words, but each line was made alone and laid over the band, and it still sounded poor. Turned down.
3. **ElevenMusic**, whole songs at once: liked straight away.

The lesson: let one model make the voice and the band together. A good voice pasted onto a finished instrumental never sat right.
