# New map brief (maps 46–72)

How to add one campaign map from [MAPS-46-72.md](MAPS-46-72.md). The patterns come from two recent, high-quality maps: **Topsy Toyworks** (`toyfactory`, map 42) and **Scoops & Cream** (`icecream`, map 39). Open their files next to yours and copy the structure.

Paths are relative to `Source/` unless they start with `<repo>/`.

## 0. Your map's id

Every map 46–72 already has a reserved id: its campaign slot in `src/data/levelplans.js` (`ORDER`, mirrored in `IB.CAMPAIGN_SLOTS`) and its look slot in `src/data/looks.js`. Use it for the theme id, the plan id, the kit family `kit-<id>`, the piece prefix `KIT_<ID>_` and every file name below.

| # | id | # | id | # | id |
|---|---|---|---|---|---|
| 46 | `mesa` | 55 | `lecturehall` | 64 | `windfarm` |
| 47 | `bigkitchen` | 56 | `railyard` | 65 | `nuclearplant` |
| 48 | `titanworks` | 57 | `derelictlab` | 66 | `bazaar` |
| 49 | `jungleruins` | 58 | `volcanoforge` | 67 | `roboticslab` |
| 50 | `oilrig` | 59 | `drydock` | 68 | `cruiseship` |
| 51 | `secondcity` | 60 | `uptown` | 69 | `towersite` |
| 52 | `bayou` | 61 | `lighthouse` | 70 | `ghosttown` |
| 53 | `hydrodam` | 62 | `skiresort` | 71 | `lithiumsite` |
| 54 | `garage` | 63 | `undersea` | 72 | `commandcore` |

A map joins the campaign as soon as its theme file registers a plan with that id: **do not edit `ORDER`**. Until every earlier map exists, your map plays at its place among the built ones. For example, if 46 is not built yet, map 47 plays as level 46. Tests must therefore read the level from the plan (`IB.LEVEL_PLANS.<id>.level`), or use `IB.CAMPAIGN_SLOTS.indexOf('<id>') + 1` for the final level. Never hard-code the level.

## 1. Files

New files, all yours. Nobody else touches them.

| File | Copy from |
|---|---|
| `blender/fam_kit_<id>.py` (+ helper modules `<pfx>_base.py`, `<pfx>_struct.py`, `<pfx>_detail.py` ...) | `blender/fam_kit_toyfactory.py`, `tf_*.py` |
| `src/data/themes/<id>.js` | `src/data/themes/toyfactory.js`, `icecream.js` |
| `tools/<id>_zones.py` → `src/data/zones/<id>_1.txt`, `<id>_2.txt` | `tools/toyfactory_zones.py` (uses `tools/zonekit.py`) |
| `tests/unit/theme_<id>.test.js` | `tests/unit/theme_toyfactory.test.js` |
| `tests/e2e/<id>-walk.spec.js` | `tests/e2e/toyfactory-walk.spec.js`, `icecream-walk.spec.js` |
| `docs/tactical-look/audit/<id>.md` | written by `tools/primitive_audit.py` (section 7) |
| `assets/fps-kit-<id>.glb`, `<repo>/inkbolt-kits/kit-<id>.js` | build outputs: commit both |

Pick a helper-module prefix that is not taken yet: `ls blender | grep '^<pfx>_'` must come back empty.

Shared files you edit:
- **`src/data/looks.js`**: one line only. Replace your reserved comment line (`// 46 mesa`) with your entry, on that line and ending in a comma (step 4). Keep the blank lines round it.

Nothing else that is shared needs an edit:
- The campaign slot is already reserved.
- `tests/e2e/smoke.spec.js` already lists your id.
- The collision audit reads `IB.CAMPAIGN`.
- The lazy kit needs no registration.
- Per-kit surface and collision tables go in your kit module (step 1).

Generated files conflict on every merge: `src/data/themes.gen.js`, `zones.gen.js`, `assets.gen.js`, `surfaces.gen.js`, `blender/palettes.gen.json`, `dev.html` and `<repo>/Play Inkbolt.html`. Never hand-merge them. After a merge, re-run `python3 tools/gen_surfaces.py` and `python3 tools/build.py`, then commit what they write.

## 2. Kit (`blender/fam_kit_<id>.py`)

- The module defines `FAMILY = 'kit-<id>'` and `BUILD = build_kit_<id>`. `build_assets.py` finds every `fam_*.py` by itself.
- Copy `fam_kit_toyfactory.py`:
  - one `ib_lib.Palette(B.FAM)`
  - builder functions per area
  - a triangle printout
  - `ib_lib.export(B.FAM)`
- Piece names follow `KIT_<ID>_<Name>`. Collision: empties named `<Piece>_COL<n>`, or `<Piece>_WCOL<n>` for walkable decks, stairs and bridges. The rules are in the `src/data/themes.js` header.
- Detail helpers come from `blender/kit_base.py` (see [KIT-BRIEF.md](tactical-look/KIT-BRIEF.md)). Detail parts are `ink=False`, 3 mm proud and 3 mm embedded, and `ib_lib.check_zfight` must pass.
- **Per-kit tables live in your module, not in the shared dicts:**
  - `SURFACE_OVERRIDES = {cell: class or (class, emit)}`, read by `blender/surface_classes.py` and `tools/gen_surfaces.py`
  - `COL_FIT = ['Piece', 'Prefix_*']` and `COL_ADD = {'Piece': (x0, x1, y0, y1, z0, z1)}`, read by `blender/col_fit.py`
  
  The shared `OVERRIDES` / `FIT` / `ADD` dicts are for maps 1–45.
- Build the kit with `python3 blender/build_assets.py --family kit-<id>`. Add `--no-ao` only while iterating; the final build has the AO bake. Then run `python3 tools/gen_surfaces.py`.

## 3. Theme (`src/data/themes/<id>.js`)

Copy `toyfactory.js` from top to bottom:
1. **Header comment**: the zones, then every symbol and layer.
2. **`SYMBOLS`**: prefab sizes, `orient` / `face` / `flip`, `kind`, runs, conveyors, paint jobs.
3. **`GLOW`** companions.
4. **The `PIECES` / `BORROWED` lists**: `allPieces()` and `borrowed()`.
5. **`IB.registerTheme({...})`** with these fields:
   - `id`, `name`
   - `family: 'kit-<id>'`, `prefix: 'KIT_<ID>_'`
   - `families` (only for borrowed kits, e.g. `['kit-parking']`)
   - `palette`, `env`, `floor`, `wall`, `symbols`, `glow`, `gate`, `trail`, `hatch`, `stand`
   - `budget`
   - `levels: { '<id>': { name, intro, zones: [{ map: '<id>_1', label, waves }, { map: '<id>_2', ... }] } }`

**Waves** (copy toyfactory's shape):
- 2 zones of 5 waves each.
- The first wave of zone 1 has no soldiers or bladers.
- At most 2 bombers per wave.
- Write the base robots only: crawler, gunner, bomber, drone, soldier, blader. `levelplans.js` tunes the counts and turns them into mechs, hawks, grenadiers, jets and rocketeers for your level.

From map 46, each map carries at least 2 % more robots per zone than the one before (`IB.WAVE_CLIMB`). Write about as many as toyfactory, and the tuning tops them up. Do not write far more: the XP pacing test (section 8) counts them.

**Do not use:**
- new robot types
- new weapon unlocks: `p.weapons` stays empty past map 45, and the unlock table is unchanged
- changes to `levelplans.js`, `core/damage.js` or `data/skills.js`

Robot health and damage keep climbing by map index (`IB.Damage.enemyHpMul` / `enemyDmgMul`). The player's level stops at LV 50.

## 4. Look (`src/data/looks.js`)

Replace your slot line with an entry like the neighbours': `toyfactory: { family: 'ind-int', type: 'int-lit', ambI: 0.55, indoorAmb: 0.55 },`. Pick the family from:
- `mil-ext`
- `urban-ext`
- `wild-ext`
- `ind-int`
- `dark-int`
- `civic-int`
- `giant-room` (for the giant rooms: Giant Kitchen and Giant Garage Workshop)

Tune `exposure`, `albCeil` and `grid.intensity` against the look-shots (section 6). Leave the look code alone: `look.js`, `surface.js`, `post.js`, `lightgrid.js`, `shadows.js` and `atmo.js`. **Never enable `toneMapping` or `outputEncoding`.** `?look=classic` must still load and play your map.

## 5. Zones (`tools/<id>_zones.py`)

- Copy `toyfactory_zones.py`: a `Zone` subclass with one sub-grid per `@layer`, then `zone1()` / `zone2()` built with `rect` / `block` / `put` / `run`, then `check()` and `validate()`.
- Run `python3 tools/<id>_zones.py`; it writes and validates.
- `validate()` mirrors the unit tests:
  - one `P`
  - `GGG` on row 0 and `EEE` on the last row
  - every cell reachable
  - 10–14 spawn cans
  - 2–3 ammo and health pickups
  - prefabs that tile their footprints exactly
- Each zone is at least 2,000 m² (the smoke test checks this).

## 6. Tests

- **Unit** (`tests/unit/theme_<id>.test.js`, copied from `theme_toyfactory.test.js`):
  - the theme's shape
  - elite targets after tuning (read `IB.LEVEL_PLANS.<id>.level`; see section 0)
  - the zone files
  - the wall chooser covers every exposed wall
  - runs and prefabs along their cells, checked on the GLB's `_COL` boxes
  - conveyor and glow pieces exist
  - borrowed pieces exist
  
  `tests/unit/assets.test.js` checks names and budgets of every theme automatically.
- **E2E walk** (`tests/e2e/<id>-walk.spec.js`, copied from `toyfactory-walk.spec.js`):
  - walk both zones end to end, the flanks and every climb, with the render loop paused and fixed 1/60 s steps
  - ground robots follow onto the decks
  
  Use `timeout: +(process.env.LOAD_MS || 120000)` in its `waitForFunction`. It serves `<repo>/` and opens `Play Inkbolt.html?autotest=1&plan=<id>`, so the lazy kit loads from `<repo>/inkbolt-kits/` (run `tools/build.py` first).
- **Also run:**
  - `PLANS=<id> node tests/e2e/smoke.spec.js` (no z-fighting, big zones)
  - `PLANS=<id> node tests/e2e/collision-audit.spec.js` (no invisible walls)
  - `?zcheck=1`

## 7. Asset quality bar (required)

Your kit must meet [UPGRADE-BRIEF.md](tactical-look/UPGRADE-BRIEF.md) in full, like the upgraded maps:
- **§1 Primitive-looking assets**: no box cars, cone trees, plain cubes or cylinders.
- **§2 Low-effort detail**: trims, frames, window depth, stair stringers, real railings, contact with the floor.
- **§3 Mistakes**: z-fighting, gaps, clipping, floating, scale, mirrored text, emissives without fixtures.
- **§4 Small things**: little props, drawings and posters get the same care as landmarks.

Run the audit on the new kit:

```
python3 tools/primitive_audit.py <id>                               # ranked list
python3 tools/primitive_audit.py --md docs/tactical-look/audit <id> # writes audit/<id>.md (INDEX.md is left alone)
```

Go through the top of every section for the pieces your layout uses. Fix everything that reads as a plain shape at play distance. Commit `audit/<id>.md` from the final kit, and put the counts per section in your report: props / drawings / big faces / slabs.

Follow the shots loop in the upgrade brief (`look-shots.js`, `map-shots.js` close-ups, `look-sheet.py`), and rank pieces with `node tools/piece_usage.js`.

## World, composition and light (owner feedback)

The owner rejected maps 46–49 as first built: "a big flat empty floor inside a rectangular ring of walls, small props sprinkled at random". Every map from 50 on must clear this section before its sheet is shown. Judge each look-shot as a critical Steam player would: placeholder barriers, generic filler, uniform stripes, blank walls and a dark room with one hot pool all read as "vibe coded".

### Open or enclosed: let the setting decide

- **Naturally open settings must read as open world** (a canyon, a jungle, a bayou, a ski slope, a wind farm, a ghost town). The playable area keeps its limits, but you must not see them as an arena wall. You see over the edge, the land carries on, and mountains, hills or mesas fade into haze on the horizon.
- **Naturally enclosed settings may keep their walls** (a kitchen, a factory hall, a lab, a ship's deck house), as long as the walls belong to the place: windows, doors, fittings, structure. Never plain boards. A roller door or window opening onto a yard with a view out is welcome.
- A setting can be both: an outdoor yard with a fence that belongs there (a rail yard's palisade, a dam's parapet) is fine. A square ring of identical modules round a field is not.

### Keep the limits invisible (open settings)

- **Low edge, invisible bounds above.** Set `wall.height` to about 1.2 m. `zones.js` `addZoneBounds` already puts movement-only boxes (kind `bound`, no ray hits) over the whole zone ring, so nobody can climb or jump out. The ring cells wear natural edge modules, not walls.
- **Edge modules** (`nm_kit.edge_profile`, `nm_kit.edge_bank`, `nm_kit.edge_corner`): one 1 m cell of bank, a near face 1.35–6.5 m high that fills its cell, then a slope climbing 3–15 m outward and falling under the terrain. Levels a / b at the module's two edges (`<Prefix><a><b>`, |a − b| ≤ 1) let neighbours share their edge profile exactly, so the bank runs on without a seam. Give every module one `_COL` box over its cell up to its face height and set `wall.cols: true`: shots stop on the rock face you see. Colour faces by height and depth only (`nm_kit.Strata(...)(0, y, z, nz)`), never by the module's local x, or every metre shows as a stripe. For the same reason build the bank with `ink=False` (each module's outline shell draws a dark line at every seam), keep its profile free of jitter, and put loose detail (a boulder, a fern) on only a third of the modules at random spots: anything repeated every metre reads as corrugated sheeting.
- **The chooser** (`IB.Horizon.edge({ prefix, corner, max, raise, variant })` in `src/data/themes.js`) works the levels out per grid line: a slow wave along each side, raised round the gate portals (the trail then reads as a cut through a ridge), never more than one level between neighbours. `variant` swaps in a look-alike (a ruined wall face in a jungle bank). Examples: `themes/mesa.js`, `themes/jungleruins.js`; tests check that every seam matches (`tests/unit/theme_mesa.test.js`).
- Natural blockers that belong to the place also work: steep cliff faces of varied height, rock falls, dense jungle, water, a fence or railing of that setting.

### Horizon bands

`IB.Horizon.build(level, api, opts)` from `backdrop.build`:
- **Near: real terrain.** `opts.height(x, z, d, H)` gives the ground outside the keep-out rectangles (zones, trails, exit path, hatch; held under the floor there). Rise gently over the first 20–30 m (hummocks, dunes, forest floor) so the land visibly goes on; let one side open onto a plain and another climb to an escarpment; carry washes and rivers past the level's ends; raise a ridge between zones so the next zone hides behind it and the trail runs through a slot. `opts.color` paints by height, slope and noise.
- **Near dressing:** a band of the kit's own small plants and rocks 3–40 m out (`bands[0]`, every 3–8 m).
- **Mid: cheap silhouettes** 40–140 m out: buttes, forested hills, low-poly clumps of 200–700 triangles, no outline.
- **Far:** ranges and ridges 170–290 m out, fading into the fog colour; set the sky's horizon colour equal to the fog colour.
- Everything the helper builds is `noShadow`. Watch the total: the whole ring of bands is drawn when you look along the level, so keep near bands to cheap pieces.

### Composition

- **Shape the ground.** Give outdoor zones `theme.terrain`: level washes and paths (keep the walk routes on them), swells and mounds of 0.5–1.2 m elsewhere, structures in `flat`.
- **Cluster with a story.** `zonekit.Zone.cluster(c, r, items)` places one group relative to an anchor: a camp (tents, the fire pit between them, crates against the tent walls, the generator by the tent), a work site, a collapsed room with its furniture. Put clusters against structure (a mesa's foot, a counter run, a blast wall) so they make cover lines.
- **Break the inside edge.** `Zone.edge_groups(groups, every, depth, fill=...)` sets groves, rock falls or fence clutter 1–3 cells in from the ring every 9–15 m; `fill` closes pockets they seal off. `Zone.put_near` finds room for spawns and pickups among the clusters.
- **No random junk on open floor.** Every view needs a foreground, a midground and a background. Look-dressing clutter (`looks.js` `dress.clutter`) lands by walls and props only; check it in your theme's look entry.
- **Giant rooms:** the player is tiny. Break the floor with giant-scale objects that make routes and cover (stool and chair legs, a knocked-over chair, a dropped tea towel, a fallen pan, a mop across the floor, a rug), not with scattered groceries.
- **Forests and jungles** must read as one at first glance, in every look-shot: emergent giants on buttress roots towering over the margin (a cheap near-band piece of about 700 triangles: `Jungle_Giant` in `blender/jr_world.py`), mid-canopy clumps, an understory of tree ferns, palms and broad leaves, ground cover (ferns, leaf litter and moss decals through the look's `dress.floor`, never a mown lawn), lianas and epiphytes on the limbs, strangler roots gripping the ruins. Foliage is lobed clumps, never balls or cones.
- **Halls:** fill them with the work: assembly lines with walkway lines (`Lane` runs) and cable runs, parts racks, forklifts, loads hanging from the crane overhead.

### Light

- Every light has a visible source: daylight through a window or a roof light (glow companions), a ceiling fixture whose shade is painted in an emissive cell (`lamp*`), placed with `env.ceiling.light` and `every`. The light volume picks the emissive cells up by itself.
- Daylight interiors need good fill: more windows round the room (`themes/bigkitchen.js` puts a sash window every 16 m along plain walls), pendants every 16 m, `grid.intensity` near 1.
- A floor is the biggest surface in view: give it value contrast (`floor.checker` paints every other tile in a second colour; or real patterns), not one flat grey.
- Measure every look spot: mean luminance (the look-metrics crop) 0.45–0.60 and contrast (luminance standard deviation) at least 0.17, like icecream (0.59 / 0.18), mountains (0.56 / 0.26) and castle (0.51 / 0.24). A grey, low-contrast room (contrast 0.11) reads as dark even at mean 0.43.

## 8. Lazy kit (download size)

Nothing to register. `tools/build.py` inlines only the frozen `EAGER` set: maps 1–45 and the shared families. Any other `assets/fps-kit-*.glb` is written to `<repo>/inkbolt-kits/kit-<id>.js` and `dist/artifact/inkbolt-kits/kit-<id>.js`. The game injects that script during the loading screen when your map starts, and keeps the data afterwards. **Never add your kit to `EAGER`.**

After `python3 tools/build.py`, check these:
- `<repo>/inkbolt-kits/kit-<id>.js` exists.
- `Play Inkbolt.html` did not grow by your kit's size (it stays about 45.7 MB).
- `npm test` passes `tests/unit/lazykits.test.js`.

The build stops if a kit file is over 16 MB; aim for under 1.5 MB, which is a GLB under 4 MB. Borrowing kits through `families` works whether they are eager or lazy.

Commit `inkbolt-kits/kit-<id>.js` together with `Play Inkbolt.html`.

## 9. Budgets

| What | Budget |
|---|---|
| Prop | 2,500 triangles (`IB.TRI_BUDGET.kitPropMax`) |
| Landmark | 8,000 triangles. Split big structures with `with:` (`themes.js` header). Raise only your theme's own `budget` when needed |
| Kit | 90,000 triangles (`kitMax`) |
| GLB | under 4 MB. Lazy kit file under 16 MB (build stops), aim under 1.5 MB |
| Triangles in view | about 750k or less |
| Draw calls | desktop 230, phone 140: `PLAN=<id> node tests/e2e/perf.spec.js` |

## 10. Progression facts

- The player level cap stays **LV 50**. XP past the cap is kept and changes nothing (the bar shows MAX).
- From map 27, kills and clears pay `IB.XP.mapMul(L) = 1 / (1 + 0.085 (L - 26))` times the old XP, a smooth taper with no map paying visibly less than the one before. A typical run (90 % of robots) then reaches LV 50 after map 67, and one that wrecks every robot after map 63.
- The player's base level regen (`IB.Damage.levelRegenPct`) stays at map 45's 11.4 % a second on maps 46–72.
- Gear power stays capped at item level 50 (see "Later" in [MAPS-46-72.md](MAPS-46-72.md)).
- `node tools/xp_pacing.js` prints the per-map model. `tests/unit/maps46.test.js` fails if the built maps move the typical run's LV 50 outside maps 65–70. If your map trips it, trim your waves; do not change the XP numbers.

## 11. Commands, in order

```
python3 blender/build_assets.py --family kit-<id>     # final build with AO
python3 tools/gen_surfaces.py
python3 tools/<id>_zones.py
python3 tools/build.py
cp src/index.src.html dev.html
npm test
ONLY=files node tests/e2e/hud-lock.spec.js
node tests/e2e/<id>-walk.spec.js
PLANS=<id> node tests/e2e/smoke.spec.js
PLANS=<id> node tests/e2e/collision-audit.spec.js
PLAN=<id> node tests/e2e/perf.spec.js
node tests/e2e/lazykit.spec.js                        # the lazy-loading check (any kit)
```

The machine renders on the CPU and is shared, so set `LOAD_MS=400000` where a script reads it. Do not touch the HUD files listed in `tests/e2e/hud-lock.spec.js` (`src/ui/*`, `hpbars.js`, `dmgnum.js`). Commit per map on your branch.

## 12. Heavy jobs

Run heavy jobs on the GPU box, as described in `/tmp/claude-0/-home-user-inkbolt-/0d4ff10b-a331-5d70-8354-3ee3bfb49bcb/scratchpad/GPU-USAGE.md`. Heavy jobs are AO bakes, look-shots, walk, smoke, collision and perf runs. A map loads and takes 8 shots in about 20 s there, with `LOAD_MS=120000`.

The box ships `Play Inkbolt.html` and `Source/` only, without `<repo>/inkbolt-kits/`. Run `python3 tools/build.py` inside the same job before any e2e script that plays your map. Keep `npm test` local. Never stop or reconfigure the box.

## 13. Report (under 300 words)

- the files added
- triangles and GLB size, and the lazy kit file size
- primitive-audit counts per section, before your final fixes and after
- the sheet path
- the tests run, with results
- anything you could not finish
