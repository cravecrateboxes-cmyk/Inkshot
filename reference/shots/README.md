# Inkbolt reference shots

Fresh screenshots of the CURRENT Inkbolt build (three.js, `/home/user/inkbolt_/Source/dev.html`), taken with the scripts in
`tools/ref/`. They are the target the Godot port is compared against. Every image has an entry in `manifest.json`
with what is needed to reproduce the same shot in Godot (plan / zone, world camera position, yaw, pitch, vertical FOV,
weapon, clip + time, rarity, enemy type + state, viewport). Read `manifest.json -> conventions` first.

All images are 1280x720 JPEG (quality 90) unless the entry has `cropPx` (a crop at native pixels) or `kind: strip / sheet`
(several frames joined). Left edge of a strip = earliest frame.

| folder | what | script |
| --- | --- | --- |
| `viewmodel/` | arms + gun: every gun and melee weapon at hip idle (`manifest.json -> weaponHipIdle` maps every weapon id to its file); pistol / SMG / rifle / shotgun / sniper / launcher (pip buzz rivet scrapper needle hothead) also sprint, reload (53 %), slide, ADS and the firing frame; katana swings; AR-22 Rivet and P-12 Warden at all five rarity tiers; `strip-*.jpg` motion strips (fire, reload, swap, sprint, ADS, throw, strike) | `tools/ref/viewmodel.js` |
| `enemies/` | all 11 enemy types alone: `<type>-front.jpg` + `<type>-34.jpg` (three-quarter) at 6 m, `<type>-turnaround.jpg` (front / three-quarter / back from 2.8 m, cropped to the enemy), `<type>-strip.jpg` (6 frames of the live enemy fighting: walk, tell, attack, recover); lineup; crawler + blade bot late-game skins | `tools/ref/enemies.js` |
| `hud/` | HUD in play: clean, fight, hurt / reload / pickup, enemy health bars, damage numbers, loot drop + pickup card, weapon drop prompt, sniper scope | `tools/ref/hud.js` |
| `fieldkit/` | Tab menu (Inventory, Skills, Character) at 1280x720 and 1920x1080, item cards, every item thumbnail (`thumbs/*.png`: the game's own pictures, transparent, one per gun x rarity tier + melee + gear; `thumbs/index.json`), main menu (first run, with a save, dev build), pause, settings, results, fail, between-levels loader, level intro | `tools/ref/fieldkit.js` |
| `vfx/` | muzzle flash, tracers, impacts, robot wrecks, blast, frag can, rocket, shock / acid, chain lightning, Undercover cloak; key frames at full size + multi-frame strips (far effects cropped to the screen centre at native pixels) | `tools/ref/vfx.js` |
| `maps/` | mountains (level 1 "Pine Ridge", snow), greybox ("Toy Town"), roboticslab (map 67): four clean camera spots each (z0-long, z0-back, z0-open, z1-long: no HUD, no viewmodel, no enemies) + `<plan>-all-on.jpg` (HUD, viewmodel, first wave). Each entry carries the map's sky / fog / sun / look / post values (`mapInfo`) | `tools/ref/maps.js` |

## Comparing

    python3 tools/sbs.py reference/shots/viewmodel/rivet-idle.jpg <godot shot.png> out.jpg --title "rivet idle"
    python3 tools/sbs.py --grid out.jpg  refA godotA  refB godotB  --crop 0.4,0.3,0.6,0.7

Left is always INKBOLT, right INKSHOT. `--crop x,y,w,h` (fractions) applies to both sides, `--diff` adds a difference panel.

## Regenerating

Playwright + Chromium are preinstalled; the scripts never write inside the Inkbolt checkout. Always shoot into a scratch
folder first, look at the result, then collect:

    RAW=<scratch dir>/raw
    cd tools/ref
    node viewmodel.js $RAW/viewmodel          # about 20 min on the shared box (software GL)
    node enemies.js   $RAW/enemies            # about 35 min
    node hud.js       $RAW/hud                # about 10 min
    node fieldkit.js  $RAW/fieldkit           # about 10 min
    node vfx.js       $RAW/vfx                # about 15 min
    node maps.js      $RAW/maps               # about 12 min (three page loads)
    python3 build_library.py $RAW             # copies into reference/shots/, merges into manifest.json (additive: what is
                                              # already in the library and not re-shot stays), checks for blank frames
                                              # (tools/ref/exclude.txt lists in-between frames left out; --all keeps them)

Each script's header comment lists its options. The useful ones for one more shot:

    SHOTS=hornet:Reload:0.4,twintap:Idle:0:ads,brick:Idle:0::purple node viewmodel.js $RAW/x   # weapon:clip:time[:sprint|slide|ads][:tier]
    FIRE=brick,longtom node viewmodel.js $RAW/x                                                # live firing frame
    STRIPS=buzz-reload,needle-fire SET=none node viewmodel.js $RAW/x                           # motion strips
    TYPES=hawk,jet ONLY=strips SECONDS=14 node enemies.js $RAW/x
    ONLY=dmgnums node hud.js $RAW/x ;  ONLY=skills,character node fieldkit.js $RAW/x ;  ONLY=blast,rocket node vfx.js $RAW/x
    VIEW=1920,1080 ONLY=inventory node fieldkit.js $RAW/x     # another window size
    node maps.js $RAW/x castle metro          # any plan id in IB.LEVEL_PLANS;  SPOTS=spots.json for hand-placed cameras

`tools/ref/lib.js` has the shared pieces (static server, boot, fixed-step frame loop, JPEG + manifest writer, strip joiner)
for a new script: see the notes at its top.

## What the manifest does not hide

- Weapon ids `cancannon` and `popflash` have NO viewmodel in Inkbolt (no model, not playable): there is nothing to shoot.
  `frag` has no viewmodel of its own either: it is the can the support hand throws (`viewmodel/frag-throw40.jpg`,
  `strip-rivet-throw.jpg`).
- Flyers (drone, hawk, jet) are brought down to about eye level for the portraits (entry.enemyPos has the height); in play they hover at their own height
  (entry.hoverInPlay). The strips show them at their real height.
- At 6 m and a 100 degree field of view an enemy is small in the frame (that is the true in-game size); the flat Hawk seen
  edge-on is hard to make out in `hawk-front.jpg` / `hawk-34.jpg`: use its turnaround and strip.
- Enemy strips use a tracking camera that is not the player's eye: camera-facing effects in them face the player.
- Trooper armour colour / helmet / torso, jet element and blade-bot weapon are rolled at spawn; the roll used is in
  entry.variant.
- The frag can on the ground (fuse light + red reach ring) is not in the library: in the staged throw it lands behind
  cover. `vfx/grenade-air.jpg` and the `grenade-blast` frames are.
- `fieldkit/title-dev-build.jpg` is the dev page's title (maxed dev save + level picker from devmax.js), kept only so
  nobody copies it by mistake; `title-first-run.jpg` and `title-continue.jpg` are the shipped screens.
- Software GL renders the same shaders as a GPU, but timing-driven CSS animations in HUD shots were paused at a fixed time
  (entry.cssAnimationsPausedAtMs) to make them repeatable.
