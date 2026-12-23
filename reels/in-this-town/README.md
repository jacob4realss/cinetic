# In this town

Reusable 3D characters for the "In this town" reels, plus a 17.5-second film: everyone has a jetpack, except me.

| File | What it holds |
| --- | --- |
| `src/rig.ts` | The cast (`CAST`: colours, hair, clothes), the rig, faces, jetpacks and Grandma's rocket chair |
| `src/motion.ts` | Gaits with feet locked to the ground, jumps under gravity, easing |
| `src/scenes.ts` | The six shots. Settings to tune: `WALK`, `RUN`, `BRAKE` (speed, step time, heel, lift), `TRY1`, `TRY2` (launch speed, crouch), `FLAP`, `CUTS` |
| `src/set.ts` | The shop street and the back yard |
| `src/Film.tsx` | Captions, the film and the cast picture |
| `src/movement-check.ts` | Measures foot slide, ground contact and joint snaps without drawing |
| `sound.py`, `sound.json` | The soundtrack, timed from the footfalls and jumps |

```sh
reels/in-this-town/render.sh ~/films/town check               # seconds: measure the movement
reels/in-this-town/render.sh ~/films/town main --scale=0.25   # quick preview
reels/in-this-town/render.sh ~/films/town main                # 1080 x 1920, 60 fps, silent
reels/in-this-town/render.sh ~/films/town cast                # the cast picture
```

Sound: in the project folder run `node scripts/sfx.mjs music mixkit-pop-track-03-729` and `node scripts/sfx.mjs get mixkit-2070`, then `python sound.py <bed.mp3> <mixkit-2070.wav> sound.wav`, and join it to the film with ffmpeg. The music is "Pop Track 03" by Lily J and the thud is "Light impact on the ground", both from Mixkit under its free licences. If you change the timing, update `sound.json` from `SOUND` in `scenes.ts`.

To add a character, add an entry to `CAST` and its key to the list in `buildWorld`. Ginger, Big T, Bun Girl and Cap Kid are working names. The first 10-second version is in git history (commit "Add In this town characters and a ten-second jetpack test").
