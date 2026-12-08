#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p out/frames out/logs
# Choose the installed display/render device explicitly in your calling shell.
for entry in fiber:72 fiber-end:36 terrain:48 slice:36 splitter:72 sigil:36; do
  shot="${entry%:*}"
  count="${entry#*:}"
  blender -b --factory-startup -t 4 --python src/scenes.py -- --shot "$shot" --range "0:$count" --width 1920 --samples 32 --threads 4 --out "out/frames/$shot" > "out/logs/render-$shot.log" 2>&1
  test "$(find "out/frames/$shot" -name 'frame-*.png' | wc -l)" -eq "$count"
done
node src/render-score.mjs score.json out/magicnet-score --plan plan.json > out/audio-render.json
python3 src/finish.py
