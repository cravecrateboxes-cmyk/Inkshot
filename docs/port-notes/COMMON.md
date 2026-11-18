# Inkshot port: rules for every agent (read fully before anything else)

## Mission
Inkshot is a Godot 4.4.1 game at /home/user/inkshot (project in /home/user/inkshot/game). It must reproduce the browser game INKBOLT
(three.js r128, source at /home/user/inkbolt_/Source, READ-ONLY) EXACTLY: same look, same motion, same feel, then better.
The owner rejected the previous Godot build as "AI slop": enemies were static black blobs that slid after the player with no animation, guns and
hands looked and handled nothing like Inkbolt, the world was grey blocks, the tab-menu item pictures were redrawn badly. The cause: Inkbolt's look,
motion and handling live in its runtime JS, and that JS had not been ported. It is being ported now, part by part. Your job is a FAITHFUL PORT of
one part. The JS source IS the spec. Port constants, formulas, curves, colours and timings verbatim. Do not approximate, simplify, redesign,
"improve" or invent placeholders. Where Godot differs from three.js compensate so the result on screen matches. If something truly cannot be
ported, say so in your report; never hide a gap. The owner is waiting and usage is limited: work efficiently, port large pieces in one go, batch
your renders, do not re-verify what earlier agents already proved, but never trade away fidelity.

## Already ported and proven (use it; do not redo it; read the notes of the areas you touch)
Notes for every area are in <scratch>/notes/<area>.md.
- look: game/scripts/look/ink_look.gd (class InkLook: convert(), skin_weapon(), family_material(), begin_level(), install_post(), COLOUR RULE,
  display_buffer), ink_post.gd, shaders in game/shaders/. Matches Inkbolt to about 1/255 on arms, guns, troopers, robots. EVERYTHING drawn in 3D goes
  through InkLook. Do not edit game/scripts/look or game/shaders/*.gdshader(inc) at top level; add shaders under game/shaders/<your area>/.
- audio: game/scripts/audio/sfx.gd (class Sfx, static). notes/audio.md lists EVERY Inkbolt sound call site (file:line, event, arguments): hook up
  each one that falls in the JS you port, same moment, same arguments.
- world: game/scripts/zones/ (class ZoneWorld, load_level(id)): Inkbolt's box world (query, ray, sight lines, floor_at), nav grid, flow fields,
  gates, trails, lifts, doors; bit-equal with Inkbolt on the test maps. Levels are exported from Inkbolt's own builder by tools/world/export_world.js
  into game/data/inkbolt/world/. In the repo now: greybox ("Toy Town"), mountains ("Pine Ridge"), roboticslab.
- weapons: game/scripts/weapons/ (InkWeapons = weapons.js, weapon_system.gd, launchers, throwables, projectiles, gear). 97 of 100 reference frames match.
- fx: game/scripts/fx/ (InkFX = fx.js, boom.gd, dmgnum.gd, status.gd, skillfx.gd, drops.gd / wdrops.gd visuals, screen_ink.gd).
- rules/data: game/scripts/core/ink/*.gd and game/data/inkbolt/*.json (tested against Inkbolt with 12,000 fixture cases).
- reference shots of today's Inkbolt: /home/user/inkshot/reference/shots/<category>/ + manifest.json (camera, FOV, weapon, state per shot),
  tools/ref/*.js (Playwright capture scripts to take more), tools/sbs.py (side-by-sides, --grid, --crop, --diff).

## Naming convention
Ported functions are the snake_case of the JS name with the same argument order; JS option-object keys stay Dictionary keys with the same spelling;
one GDScript file per JS file with the same base name where practical. Code of another area that may not exist yet is called through ONE small
adapter file in your area, guarded with has_method.

## Running things (shared, slow box: 4 CPU cores, software rendering, several agents at once)
- Godot: /home/user/inkshot/tools/gd.sh import | run <args> | shot <args>
    tools/gd.sh import                      re-import assets and refresh the class_name cache (locked; NEVER delete game/.godot)
    tools/gd.sh run res://scenes/x.tscn     headless (logic tests; no rendering)
    tools/gd.sh shot res://scenes/x.tscn -- --your-args     real rendering via xvfb + lavapipe at 1280x720 (40 s or more per launch)
  A bench scene saves its own screenshots and quits. Batch MANY shots per launch. Always grep output for "SCRIPT ERROR", "Parse Error" and "ERROR:";
  a run with script errors is a failure even if it exits 0. Errors in files outside your ownership can be another agent mid-edit: wait and retry.
- Inkbolt shots: cd /home/user/inkbolt_/Source && node <script> <outdir> ... (Playwright + Chromium preinstalled; never "playwright install").
  The game needs 3 minutes or more to boot in software GL: many shots per launch, timeouts 15 min+, outdir under <scratch>. Never write
  inside /home/user/inkbolt_ (git -C /home/user/inkbolt_ status --short must stay empty).
- ALWAYS open your side-by-sides with the Read tool (1600 px wide or less). Left = Inkbolt, right = Godot. For MOTION compare frame strips at the
  same time fractions and compare numbers dumped from the running Inkbolt page (page.evaluate) against Godot.
- Disk is tight (about 6 GB free). Temp files in <scratch>/<area>/; delete large ones when done.

## Rules
- Stay inside the files you own. Requests for changes elsewhere go in your report.
- No git state changes (no commit, stash, checkout, reset). The orchestrator commits.
- GDScript traps: ":=" cannot infer from Variant/Dictionary values (annotate types); a script error aborts a test silently, so tests assert a minimum
  number of checks ran; "gravity" clashes with a built-in member; typed arrays need assign(); "load" is a built-in name.
- No AI model names anywhere in files. Plain technical comments only.
- Must hold 60 fps on an Apple A18 Pro laptop: keep Inkbolt's cheap techniques (pools, no per-frame allocation storms).
- Honesty rule: never write "matches" about anything you did not see match in a side-by-side you opened. List every remaining difference.
- If you were told a previous agent was interrupted: its partial work is in your owned files with no final report. FIRST take inventory (read the
  files, run its benches and tests, look for notes in <scratch>/notes/ and temp files in <scratch>/<area>/), then CONTINUE from there. Do not start over.
- Final report: what works, files written, absolute paths of proof images, every known gap, interface notes. Write the same to <scratch>/notes/<area>.md.
