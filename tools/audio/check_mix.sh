#!/usr/bin/env bash
# Checks the Godot mixer (game/scripts/audio/sfx.gd) against Inkbolt's own audio graph.
#   tools/audio/check_mix.sh <outdir>
# 1. builds the scenario (tools/audio/make_mix_scenario.py: real call sites, 55 s)
# 2. renders it with Inkbolt's audio.js in headless Chromium (OfflineAudioContext)       -> <outdir>/inkbolt.wav
# 3. plays it through Sfx in headless Godot and records the Master bus                  -> <outdir>/godot.wav
# 4. compares the two window by window                                                  -> <outdir>/mix_compare.txt, .png
# Nothing is written inside the Inkbolt tree. Takes about two minutes (Godot plays the scenario in real time).
set -euo pipefail
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
OUT="$(mkdir -p "${1:?usage: check_mix.sh <outdir>}" && cd "$1" && pwd)"
python3 "$HERE/tools/audio/make_mix_scenario.py" "$HERE/game/assets/audio/manifest.json" "$OUT/scenario.json"
node "$HERE/tools/audio/render_inkbolt_sfx.js" scenario "$OUT/scenario.json" "$OUT/inkbolt.wav"
"$HERE/tools/gd.sh" run res://scenes/test/audio_mix_capture.tscn -- --scenario="$OUT/scenario.json" --out="$OUT/godot.wav" 2>&1 | tee "$OUT/godot.log" | grep -E "capture|ERROR|Parse Error" || true
if grep -qE "SCRIPT ERROR|Parse Error" "$OUT/godot.log"; then echo "Godot run had script errors" >&2; exit 1; fi
python3 "$HERE/tools/audio/compare_mix.py" "$OUT/scenario.json" "$OUT/inkbolt.wav" "$OUT/godot.wav" --out "$OUT/mix_compare.txt" --plot "$OUT/mix_compare.png" --quiet
echo "table: $OUT/mix_compare.txt   picture: $OUT/mix_compare.png"
