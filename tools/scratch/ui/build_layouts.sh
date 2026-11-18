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
