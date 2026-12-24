# Dear New York

`SCRIPT.md` is the full script. This folder builds the 13-second test entirely in code: the characters, sets, acting,
camera, lip-sync, music and effects. No paid service is used. `img/` holds the design references only.

| File | What it does |
|---|---|
| `timing.py` | one clock for picture and sound: cuts, line timings, mouth shapes |
| `kit.py` | smooth shapes, materials, hair, lights, camera |
| `people.py`, `body.py`, `walter.py`, `horse.py` | the cast |
| `sets.py` | the living room and the 1920 street |
| `film.py` | acting and rendering, one shot per run (A, B, C, D) |
| `sound.py` | music, effects and the voice mix |
| `post.py` | colour, glow, dust, captions, final encode |
| `motion.py` | finds frozen frames and one-frame pops |
| `voice/` | the chosen voice takes and `gen.py`, which made them (Qwen3-TTS VoiceDesign, runs locally) |

Build:

1. Python 3.13: `pip install bpy numpy scipy scikit-image opencv-python-headless pillow soundfile`, plus ffmpeg.
2. Preview: `python film.py A pv 216 4 1` (repeat for B, C, D), then `python motion.py pv`.
3. Final: `OPT="max_bounces=3 denoising_prefilter=FAST denoising_quality=BALANCED" python film.py A hq 720 7 1`
   (repeat for B, C, D). Finished frames are skipped, so a stopped render resumes.
   Expect close to two hours in total on 4 CPU cores.
4. `python sound.py`, then `python post.py hq dear-new-york.mp4`.

## Full film
`plan.py` is the clock (shots and lines), `scenes.py <shot> out 720 7 1` renders one shot, `sound_film.py` makes the sound, `post_film.py` finishes and encodes. `nyc.py` is the 1920 New York street, `props.py` the small objects, `rig.py` the acting tools. Voices: `voice/genref.py`, then `voice/genvo.py`, then `voice/pick.py`.
`film.py`, `timing.py`, `sound.py` and `post.py` are the earlier 13-second test.
