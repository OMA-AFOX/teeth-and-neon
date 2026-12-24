# The new voices (trial)

Not live yet: only the title song has been redone, on the branch `claude/human-voice`. Arthur is listening to it first.

- **Singing:** [SoulX-Singer](https://github.com/Soul-AILab/SoulX-Singer) (Apache 2.0) sings our words on our notes. `voice.py`
- **Rapping:** [VoxCPM2](https://github.com/OpenBMB/VoxCPM) (Apache 2.0) speaks each line in a rapping style, and the words are stretched gently on to the beat. `rapper.py`
- **Whose voices:** short clips from [VocalSet](https://zenodo.org/records/1442513), Wilkins, Seetharaman, Wahl and Pardo, 2018, CC BY 4.0. The credit has to appear with the album. `cast.json` says which singer is which fox.

Both need a graphics card. A rented A40 with the image `runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404` works.

1. Here: `SING=list python3 make.py <song>`, and copy `/tmp/vox/jobs/<song>.json` to `scores/`.
2. On the card: `python get_samples.py`, `python voice.py prompts`, then `voice.py sing` (from the SoulX-Singer folder) and `rapper.py`, with the text of `cast.json`. The rapper needs `rubberband-cli`, and its own Python environment with `voxcpm`. The singer needs `transformers==4.41.2`, `numpy<2` and `audiobox_aesthetics`.
3. Copy the recordings to `/tmp/vox/out/`, then `SING=human python3 make.py <song>`.

Learned so far: several takes of each lead line are worth it, and the singer matters most for how clear the words are. Fast raps only work if the sample itself is sped up first, which the rapper does by itself.
