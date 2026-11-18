#!/bin/bash
# Inkbolt DOM dumps -> game/assets/ui/layout/*.json (see game/scripts/bench/ui_layout_build.py)
#   build_layouts.sh <dump root>   with <root>/dom (dom_dump2.js + dom_hud.js), <root>/domv (dom_variants.js: v-* -> hud-v-*),
#                                  <root>/domm (dom_menus.js: <screen>@<state> variants of the main screens)
set -e
R="$1"; G=/home/user/Inkshot/game/assets/ui; B=/home/user/Inkshot/game/scripts/bench/ui_layout_build.py
T=$(mktemp -d)
cp "$R"/dom/*.json "$T"/ 2>/dev/null || true
rm -f "$T"/save*.json "$T"/_manifest.json "$T"/skillicons.json "$T"/lootcard-items.json
if [ -d "$R/domv" ]; then for f in "$R"/domv/v-*.json; do b=$(basename "$f"); cp "$f" "$T/hud-$b"; done; cp "$R"/domv/v-loot-items.json /home/user/Inkshot/game/scripts/bench/data/ui_loot_items.json 2>/dev/null || true; rm -f "$T"/hud-v-loot-items.json; fi
if [ -d "$R/domm" ]; then cp "$R"/domm/*@*.json "$T"/ 2>/dev/null || true; for f in "$R"/domm/settings-*.json "$R"/domm/results-nolvup.json; do [ -f "$f" ] && [[ "$f" != *@* ]] && cp "$f" "$T"/; done; fi
python3 "$B" "$T" "$G" | tail -3
cp "$R"/dom/img_*.png "$G"/ 2>/dev/null || true
rm -rf "$T"
du -sh "$G"/layout
# the field kit at 1920 x 1080 (dom_dump2.js ONLY=kit with W=1920 H=1080) -> layout/1080/
if [ -d "$R/dom1080" ]; then
  T2=$(mktemp -d); mkdir -p "$T2/src"
  for f in "$R"/dom1080/inventory.json "$R"/dom1080/card-*.json "$R"/dom1080/skills*.json "$R"/dom1080/character.json; do cp "$f" "$T2/src/"; done
  python3 "$B" "$T2/src" "$T2/out" | tail -1
  mkdir -p "$G/layout/1080"; cp "$T2"/out/layout/*.json "$G/layout/1080/"; rm -rf "$T2"
fi
du -sh "$G"/layout
# keep only what the screens load (the other captures stay in the dump folder as proof references)
for f in "$G"/layout/*.json; do
  b=$(basename "$f" .json)
  case "$b" in
    hud-v-*|card-*|character|fail|inventory|inventory-worn-shield-card|level-intro|loader|pause|peek-gun|peek-item|results|results-nolvup|settings|settings-video|settings-audio|settings-controls|settings-gameplay|skills|skills-spent|title-continue|title-first-run) ;;
    *) rm -f "$f" ;;
  esac
done
du -sh "$G"/layout
