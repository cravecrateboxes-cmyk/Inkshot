# tools/world: Inkbolt maps -> Godot

Inkbolt builds a level at load time in JavaScript: `src/game/zones.js` (2279 lines) driven by each theme's own code
(`src/data/themes/<id>.js`, 70 files with 20 to 58 functions each: wall choosers, terrain heights, backdrop builders ...),
plus `rooftops.js` and `doors.js`. That theme code cannot be turned into data, so the split is:

* **Built by Inkbolt's own code at export time** (this folder): everything a level *is* when `Zones.buildLevel` returns.
* **Ported to GDScript and computed live** (`game/scripts/zones`): everything that *runs* during play: the box world
  (queries, rays, sight lines, floorAt), nav grids, flow fields, gates, trail arrows, zone visibility, portal culling,
  lifts, moving lines, breakable doors, clouds.

| file | what it does |
| --- | --- |
| `ib_node.js` | loads the unmodified Inkbolt sources (three.js r128 from `vendor/`, the data files, `render.js` for `IB.Geo`, `zones.js`, `rooftops.js`, `doors.js`) into Node; `ai.js`'s `splitCan()` is run on the common kit as the game does |
| `glb_assets.js` | `IB.Assets` without a browser: reads `Source/assets/*.glb` directly; `prepGeometry`, `placed`, `merge` copied from `assets.js`; remembers which pieces a merged mesh came from |
| `export_world.js` | writes `game/data/inkbolt/world/`: `plans.json`, `themes.json` (data only), `zones.json`, `kits.json`, `index.json`, `levels/<plan>.json` |
| `checks.js` | check values computed by Inkbolt's own nav / flow / ray / floorAt code; runs in Node and inside the real game's page |
| `browser_dump.js` | the REAL game in headless Chromium: reference screenshots from fixed cameras + a numeric fixture per plan (level rebuilt in the page) |
| `compare_fixture.js` | proves Node harness == real game: boxes, zones, gates, meshes, nav grids, flow fields ... bit-equal |
| `add_kit.sh` | de-quantizes kit GLBs into `game/assets/models/kits/` and writes their import settings |

## Commands

    node tools/world/export_world.js                         # tables + the three test maps (greybox, mountains, roboticslab)
    node tools/world/export_world.js --no-tables --plans castle,metro
    node tools/world/export_world.js --no-tables --all --out <dir>     # every plan (73), about 80 MB of JSON
    GT=<dir with node_modules/@gltf-transform> tools/world/add_kit.sh kit-castle kit-metro && tools/gd.sh import
    node tools/world/browser_dump.js <outdir> [plan ...]     # 3 to 4 min per plan; NOSHOTS=1 = fixtures only
    node tools/world/compare_fixture.js <outdir> [plan ...]
    tools/gd.sh run res://scenes/test/zones_tests.tscn       # headless parity test (-- --all --levels-dir=<dir>/levels/ for every map)
    tools/gd.sh shot res://scenes/bench/zones_bench.tscn -- --shots=<outdir>/shots.json --out=<dir>

To add a map to the game: export its level file, add its kit families (`index.json` lists them per level), import.

## Level file (format 1)

`boxes` (f64 corners, kind, zone, flags on / walk / noRay, source piece), `terrains`, `voids`, `zones` (rows, layers,
plan, entry, spawns, pickups, mounts, doors, lifts, lines, wallMods, gates), `trails`, `hatch`, `elevators`, `glows`,
`clouds`, `nodes` (the three.js scene tree: groups, meshes merged from kit pieces as piece index + transform + repaint,
single-piece meshes, code-built geometry as raw arrays), `checks`. Blocks are base64 with a type prefix (`f64:`, `u16:` ...).
The city below a tower (themes with `below`, 6 maps) is 10 to 25 MB per level and is left out unless `--below`.


## Map look (sky, haze, surfaces, light volume, shadows, dressing)

`game/scripts/zones/zone_look.gd` (ZoneLook) + `zone_shadows.gd` (ZoneShadows) + `game/shaders/world/*` port what
Inkbolt's tactical look does to a level: `look.js` Look.begin / Look.update, `atmo.js` (sky dome, dust, lamp cones;
the haze is in the look shaders), `surface.js` (detail array, floor class, impact classes), `shadows.js`, and they
load what `lightgrid.js` and `dress.js` made. The same split as for the structure:

* **Made by Inkbolt's own code at export time**: the light volume (emitters found in the map's lamps, every cell,
  sky visibility) and the dressing (decal quads, clutter pieces). Both are fixed once a level is built.
* **Ported and live**: sky, haze, the surface light model with the detail array, the sun shadow map (redrawn when the
  player's snapped box moves or a gate / door / lift moves), CPU light samples, dust, lamp cones.

| file | what it does |
| --- | --- |
| `export_look.js` | runs `dress.js` and `lightgrid.js` unmodified on the level built by the real builder; writes `game/data/inkbolt/world/look/<plan>.json`. A software rasterizer stands in for the one GPU read-back of `lightgrid.js` (top-down depth for sky visibility) |
| `look_dump.js` | the real game in headless Chromium: light volume, emitters, decal buffers, shadow set-up, sky / fog / ink / look uniforms -> `<out>/<plan>.lookdump.json` (`TOPS=1` also taps the raw top-down depth read-backs) |
| `compare_look.js` | export against dump: every light cell, sky cell, atlas byte, emitter, decal vertex, clutter fingerprint |
| `look_fixture.js` | dump -> `game/scenes/bench/zones_look_fixture.json` for the headless test |
| `look_shadow_dump.js` | the real game's sun shadow map as a picture, for comparing with `zones_bench --shadow-dump` |
| `make_textures.py` | `Source/assets/tex` -> `game/assets/textures/world` (detail array strip, decal atlas) |
| `ref_shots.py` | the reference camera spots as a bench shot list; numeric comparison of bench pictures with the reference |

    node tools/world/export_look.js --pre-light-slices 1                 # the three test maps (as shipped)
    node tools/world/export_look.js --plans castle,metro                 # any plan; --all = all 73 (about 90 MB)
    node tools/world/look_dump.js <out> [plan ...] ; node tools/world/compare_look.js <out> game/data/inkbolt/world
    node tools/world/look_fixture.js <out>
    tools/gd.sh run res://scenes/bench/zones_look_tests.tscn             # 1060 checks against the real game's values
    python3 tools/world/ref_shots.py list <shots.json>
    tools/gd.sh shot res://scenes/bench/zones_bench.tscn -- --shots=<shots.json> --out=<dir> --post --ref-shadow
    python3 tools/world/ref_shots.py compare <shots.json> <dir> [diff dir]

Things that are not obvious:

* **The light volume near gates depends on frame timing in Inkbolt itself.** The start zone bakes at level build
  (gates as built); the other zones bake a few milliseconds a frame afterwards, after `resetLevelState` opened the
  later zones' entry gates. How far the bake got before that reset varies from run to run. `--pre-zones n` and
  `--pre-light-slices k` choose the state; the shipped files use `--pre-light-slices 1`, the state of the browser
  session the reference pictures came from (bit-equal lamp light on all three maps).
* **Sky visibility comes from a GPU depth read-back in Inkbolt**, so it carries that GPU's sub-pixel snapping. The
  software rasterizer here is exact. Against the reference's software GL: greybox and roboticslab equal in every
  cell, mountains differs in 317 of 25,578 cells (largest 0.16).
* **The reference pictures of `tools/ref/maps.js` show the shadow map made at level start** for all four spots (the
  script steps the game without drawing, so Inkbolt's two-frame shadow redraw never finishes). `zones_bench
  --ref-shadow` reproduces that; without it the box follows the camera, as in play.
* **The sky's cloud layout hangs on the last bits of the GPU's `sin()`** (`fract(sin(x) * 43758.5453)`, x in the
  thousands), in Inkbolt as here: different GPUs draw different cloud fields from the same formula.
* Level files now carry `noShadow` in a node's `ud` (far scenery of `IB.Horizon`, some theme props): those meshes
  receive the sun shadow but do not cast it.
