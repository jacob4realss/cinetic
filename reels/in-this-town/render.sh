#!/usr/bin/env bash
# Build a Remotion project from the Cinetic kit, add this reel, and render it.
#   reels/in-this-town/render.sh <new project folder> [main|cast|check] [extra remotion flags, e.g. --scale=0.25]
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
out="${1:?give a project folder outside the repository}"
what="${2:-main}"
shift; shift || true
[ -d "$out" ] || node "$here/../../skills/cinetic/kit/scripts/new-film.mjs" "$out" --name "In this town"
mkdir -p "$out/src/films/town" "$out/out"
cp "$here"/src/*.ts "$here"/src/*.tsx "$out/src/films/town/"
cat > "$out/src/films.ts" <<'F'
import type React from 'react';
import { CastSheet, Film, duration, FPS } from './films/town/Film';
export const FILMS: Record<string, { component: React.FC; duration: number; fps: number; width?: number; height?: number }> = {
  main: { component: Film, duration, fps: FPS, width: 1080, height: 1920 },
  cast: { component: CastSheet, duration: 1, fps: FPS, width: 1080, height: 1920 },
};
F
cd "$out"
if [ "$what" = check ]; then
  node_modules/.bin/esbuild src/films/town/movement-check.ts --bundle --platform=node --format=esm --outfile=out/check.mjs --log-level=warning
  exec node out/check.mjs
fi
mv src/films/town/movement-check.ts out/ 2>/dev/null || true
node node_modules/typescript/bin/tsc --noEmit
if [ "$what" = cast ]; then npx remotion still src/index.ts cast out/cast.png "$@"
else npx remotion render src/index.ts main out/jetpack.mp4 --muted --crf=17 "$@"; fi
