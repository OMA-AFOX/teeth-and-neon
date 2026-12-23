# Teeth & Neon

A ten-song pop album by a band of four foxes, live at https://afox.im/experiments/teeth-and-neon/.

There are no samples and no recordings. `studio/songs.py` holds the words, tunes, chords and beats, `studio/band.py` makes the instruments and mixes them, and `studio/singer.py` turns speech from the open Kokoro voice model into singing and rapping.

To render it again: `gcc -O3 -march=native -ffast-math -shared -fPIC studio/dsp.c -o studio/dsp.so -lm`, `pip install numpy scipy kokoro-onnx pocketsphinx pyworld`, put the Kokoro model files in a folder named by `KOKORO`, then run `python3 studio/make.py` and `python3 studio/list.py`. `studio/check.py` checks that every syllable has a note, and `studio/hear.py` asks a speech recogniser whether the words are clear.

The player is `player.js`, with the band in `foxes.js` and a set for each song in `scenes.js`.
