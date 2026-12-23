# In this town

Reusable 3D characters for the "In this town" reels, plus a 10-second test: everyone has a jetpack, except me.

| File | What it holds |
| --- | --- |
| `src/rig.ts` | The cast (`CAST`: colours, hair, clothes), the rig, faces, jetpacks and Grandma's rocket chair |
| `src/set.ts` | The shop street and the back yard |
| `src/scenes.ts` | The five shots: every pose and camera move as a function of time |
| `src/Film.tsx` | Captions, the film and the cast picture |

```sh
reels/in-this-town/render.sh ~/films/town main --scale=0.25   # quick preview
reels/in-this-town/render.sh ~/films/town main                # 1080 x 1920, 60 fps, silent
reels/in-this-town/render.sh ~/films/town cast                # the cast picture
```

To add a character, add an entry to `CAST` and its key to the list in `buildWorld`. Ginger, Big T, Bun Girl and Cap Kid are working names.
