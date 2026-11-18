# Prompt for the next session (paste as the first message)

You are continuing work on **Inkshot**, a Godot 4.4.1 first-person shooter (this repository, branch `main`; project in `game/`).
A previous session was paused on purpose mid-task. Finish what it was building. Read this whole message, then
`docs/port-notes/COMMON.md` and the other files in `docs/port-notes/`, before touching anything.

## What the owner wants right now
One **very good playable map** that fits the setting of Sector 1 (Farmlands: a farm valley near the city of Halden), with
**enemies here and there**, delivered as a Mac app the owner can test. Not the full campaign, not the story. The game itself
(hands, guns, enemies, effects, HUD, menus, sound, the world) must look and feel like the owner's earlier browser game
**Inkbolt**, or better. The owner threw out the previous Godot build as "AI slop" (see
`docs/port-notes/proof/old-build-vs-inkbolt.jpg`: left is Inkbolt, right is the rejected build) and is angry about it.
The bar is AAA finish. Anything sloppy, placeholder or half-done on screen is a failure.

## Hard rules from the owner
- **Do not build Inkbolt's maps into Inkshot.** Three Inkbolt maps (greybox, mountains, roboticslab) were ported only as a
  test bed for the look (`game/scripts/zones/`, `game/data/inkbolt/world/`). They are not content. Reuse their rendering
  technology and the art pieces, never their layouts.
- Maps are open and spacious (Titanfall 2 environments with a Roboquest feel). No enclosed arenas, no walls as borders.
- No builds to the owner until screenshots hold up next to Inkbolt reference shots. Show screenshots first.
- No four-legged or dog-like robots. No faces on robots. Human soldiers wear face-covering helmets.
- No violence against civilians. No junk or trash theming. Bosses (later) are real war mechs.
- No AI model names in any repository file. No pull request unless asked. Commit and push to `main` at milestones.
- The owner's email is private. Never print, log or commit secrets or keys.
- Each Mac build replaces the last one under the same name (`Inkshot.app`).

## How the work is done (this is what fixed the quality problem)
Inkbolt's look, motion and handling live in its runtime JavaScript, not in its model files. The method is a **faithful
port**: the JS is the spec; constants, formulas, curves, colours and timings are ported verbatim, then proven with
side-by-side pictures (Inkbolt left, Godot right, same camera) and with numbers dumped from the running Inkbolt page.
Never claim a match you have not seen in a side-by-side you opened. Look at every proof image yourself.
- Inkbolt's source is the repository `cravecrateboxes-cmyk/inkbolt_` (branch `claude/charming-heisenberg-f3j35w`), folder
  `Source/`. Attach it read-only next to this repo (the notes assume `/home/user/inkbolt_`). Never write into it.
- Reference screenshots of today's Inkbolt are in `reference/shots/` with `manifest.json` (camera, FOV, weapon, state per
  shot). `tools/ref/*.js` retake them (Playwright, headless Chromium). `tools/sbs.py` builds side-by-sides.
- `tools/gd.sh import | run | shot` runs Godot headless or with software Vulkan rendering for screenshots. It expects the
  Godot 4.4.1 Linux binary at `/home/user/godot-bin/Godot_v4.4.1-stable_linux.x86_64` (or set `GODOT=`). A fresh machine
  needs: that binary, `xvfb`, Mesa's lavapipe Vulkan driver, and for the Mac export the 4.4.1 export templates in
  `~/.local/share/godot/export_templates/4.4.1.stable/`. Run `tools/gd.sh import` once after cloning.
- In `docs/port-notes/*.md` the token `<scratch>` means the previous session's temporary folder, which is gone. Its useful
  helper scripts were saved to `tools/scratch/<area>/`; its proof images were not kept (a few are in
  `docs/port-notes/proof/`). Use a new temporary folder outside the repo for renders.

## State at the pause
Done and proven (do not redo; read the notes):
| Area | Where | Proof |
|---|---|---|
| Ink look (toon, outlines, gun skins, rarity finishes, post) | `game/scripts/look/`, `game/shaders/` | about 1/255 per pixel on arms, guns, troopers, robots; first review's findings fixed; the re-review never ran |
| Gun handling (17 guns, 4 melee, frag can) | `game/scripts/weapons/` | 97 of 100 reference frames match; 100,474 checks pass |
| Effects | `game/scripts/fx/` | 34 scenes compared; not yet independently reviewed |
| Sound (48 sounds) | `game/scripts/audio/`, `game/assets/audio/` | 421 checks pass; `docs/port-notes/audio.md` lists all 139 call sites |
| Map-look technology (surface shader, sky, haze, sun shadow, decals, clutter) | `game/scripts/zones/zone_look.gd`, `zone_shadows.gd`, `game/shaders/world/` | test-bed maps match Inkbolt from the same camera |
| Rules and data (damage, loot, skills, saves ...) | `game/scripts/core/ink/`, `game/data/inkbolt/` | 12,000 fixture cases |

Tests at the pause: `weapons_tests`, `zones_tests`, `audio_tests`, `combat_tests`, `operation_tests` pass.
`enemies_tests` runs with **8 of 371 checks failing** (port unfinished).

Unfinished, in priority order. Each was interrupted mid-work with no final report: take inventory first (read the files,
run their benches and tests), then continue; do not start over.
1. **Enemies** (`game/scripts/enemies/`: `ai.gd`, `robot.gd`, `troops.gd`, `trooperrig.gd`, `jets.gd`, `hpbars.gd`,
   `enemy_world.gd` ...; bench `scripts/bench/enemies_bench.gd`, `enemies_ref.js`). Goal: every Inkbolt enemy assembled,
   animated, moving and fighting exactly as in Inkbolt (`ai.js`, `troops.js`, `trooperrig.js`, `jets.js`, `status.js`,
   `hpbars.js`). This was the owner's worst complaint ("black blobs that follow you with no movement"). Needs motion
   strips and part/bone transform numbers against Inkbolt for every type, and the behaviour tests green.
2. **The Farmlands map as a real place** (not started beyond converting candidate kits into `game/assets/models/kits/`:
   windfarm, frontier, garden, railyard, castle, stronghold, airfield7, nuclearplant, plus mountains). Today
   `game/scripts/levels/farmlands.gd` on `game/scripts/world/terrain.gd` is the rejected build: blocks, cone trees, flat
   colour. Build a `FarmlandsWorld` that: runs the map-look technology on an open heightmap terrain without ZoneWorld
   (textured, inked ground with grass / dirt road / field / rock, clutter, decals, sky dome, haze, sun shadows that follow
   the player, post); composes a village around a square, fields with crop rows and hedgerows, roads, a stream and bridge,
   windmills on the ridge, a relay camp, a factory yard, an evac field, from the studio's own kit pieces at their authored
   scale and collision (render contact sheets and use only pieces that look good in the open; build missing pieces in code
   with the same finish); borders made of wooded hills and a far mountain backdrop, never a wall or a void; three landmarks
   on the skyline from the drop point; cover every 8 to 12 m where fights happen; nowhere more than about 30 m of bare
   ground. Keep the anchors of `farmlands.gd` (DROP, VILLAGE, RELAY, FACTORY, WINDMILLS, EVAC). The owner was told the props
   come from the existing art library in a completely new layout; if the owner asks for all-new models, switch.
3. **Putting the real game into that map** (not started). Keep `game/scripts/player/player.gd` and its movement set, which
   the owner liked (run, jump, double jump, slide, slide-hop, wall-run, mantle, grapple), and add Inkbolt's sprint, stamina,
   camera and landing feel from `player.js` / `game.js`. Route the level through InkLook (level look, post on the cameras,
   no StandardMaterial3D left in the level), initialise InkFX so no old `Fx` placeholder is reached, feed `Sfx.set_listener`,
   replace the old placeholder enemies with the ported ones posted as garrisons at the camps, with an open-world
   implementation of `enemy_world.gd` (Inkbolt's own nav grid and flow-field code from `game/scripts/zones/` over terrain
   plus obstacle boxes; no different pathfinder). Port the still-missing rules from `game.js`: the logic of `drops.js` and
   `wdrops.js`, canister damage, skills in use, hit-stop, camera shake, cycleMelee, pause / death / results through the
   menus. Inkbolt's wave / zone / gate flow is not wanted. The mission pieces that already exist (objectives, alarm, relay,
   cores, cards, BOLT call-in) may stay, but the owner only needs the map and enemies to test.
4. **UI** (`game/scripts/ui/`: new `thumbs.gd`, `ink_css.gd`, `ink_dom.gd`; older first-pass `hud.gd`, `field_kit.gd`,
   `item_card.gd`, `ink_ui.gd`; bench `scripts/bench/ui_bench.gd`). The owner said the tab-menu pictures "were redrawn and
   looked terrible": item pictures must be rendered from the real models with the look (`thumbs.js`; Inkbolt's own exports
   to compare against are in `reference/shots/fieldkit/thumbs/`). Every screen must match Inkbolt's (`hud.js`,
   `loothud.js` including the sniper scope overlay, `tabmenu.js`, `gear.js`, `skillicons.js`, `menus.js`, `loader.js`, and
   the CSS files).
5. **Final check and delivery.** Screenshots from the running map (drop-point vista, village, a fight with a robot and a
   trooper at about 8 m, firing with tracer / impact / damage number, an explosion, a loot drop and its card, the field
   kit, pause) set next to the closest Inkbolt reference shots. Have an independent reviewer that did not write the code
   judge them and default to fail; fix what it finds. Check the frame rate budget for an Apple A18 Pro laptop. Send the
   screenshots to the owner first. Only then export the Mac app (`game/export_presets.cfg`: universal, ad-hoc signed,
   output `builds/Inkshot-mac.zip` containing `Inkshot.app`; exclude tests, benches and fixtures from the export).

## Working notes
- Ported functions are named the snake_case of the JS name with the same argument order; one GDScript file per JS file.
- Known traps are listed in `docs/port-notes/COMMON.md` (GDScript type inference, silent test aborts, Godot re-baking
  animation tracks, display-referred colour, the `load` name).
- The previous session ran several agents in parallel with strict file ownership per area and independent reviewers. That
  worked well, but it hit the account's 5-hour usage limit once; keep parallel work to what the limit allows and commit
  often so nothing is lost.
- **AWS: the owner wants the AWS boxes used** to speed the work up, and has said not to worry about the bill. Three boxes
  exist, all stopped at the pause: one GPU box (g5.2xlarge) and two CPU boxes (m6i.2xlarge). `tools/aws/gpu.py` controls
  them (`status`, `launch [n]`, `run <file.sh>`, `put` / `get`, `stop`, `terminate`, `cleanup`; read its header and the
  `job` / `cpujob` helpers). It takes the limited AWS key from the environment variables that are already set for this
  environment; never print, log or commit the key. Put the slow rendering there: Inkbolt reference shots (the browser game
  takes 3 minutes or more to boot in software GL here, seconds on a GPU) and Godot screenshot runs (lavapipe here). Set the
  box up once (Godot 4.4.1, Node, Playwright's Chromium, both repos synced), wrap it so `tools/gd.sh shot` and the
  `tools/ref` scripts can run remotely, and check one render matches a local one before relying on it. The boxes were set
  up earlier for Blender work on Inkbolt, so check what is installed first. Stop the boxes whenever they sit idle. When all
  work is finished, terminate everything with `cleanup` and remind the owner to rotate the AWS key.
