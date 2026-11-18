#!/usr/bin/env bash
# Shared Godot runner for headless tools, tests and screenshots (Linux CI box, software Vulkan).
#   tools/gd.sh import                 re-import assets (serialised with a lock; never delete game/.godot)
#   tools/gd.sh run <godot args>       headless run (tests, tools); no window, no rendering
#   tools/gd.sh shot <godot args>      real rendering through xvfb + lavapipe at 1280x720 (W/H env to change)
set -euo pipefail
G="${GODOT:-/home/user/godot-bin/Godot_v4.4.1-stable_linux.x86_64}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
cmd="${1:-}"; shift || true
case "$cmd" in
  import) flock /tmp/inkshot-import.lock "$G" --headless --path "$HERE/game" --import "$@" ;;
  run)    "$G" --headless --path "$HERE/game" "$@" ;;
  shot)   W="${W:-1280}"; H="${H:-720}"
          VK_ICD_FILENAMES=/usr/share/vulkan/icd.d/lvp_icd.json xvfb-run -a -s "-screen 0 ${W}x${H}x24" \
            "$G" --path "$HERE/game" --rendering-driver vulkan --resolution "${W}x${H}" "$@" ;;
  *) echo "usage: tools/gd.sh import|run|shot ..." >&2; exit 2 ;;
esac
