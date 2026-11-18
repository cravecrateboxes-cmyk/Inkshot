# FARMLANDS MAP notes (area: farmlands)

The map the owner play-tests: Sector 1, Farmlands, a farm valley near the city of Halden. One open valley about
370 x 400 m of play space, closed by wooded hills, with far hills and a snow-capped range behind them. It runs
Inkbolt's map-look technology (ZoneLook / ZoneShadows / the zone shaders) on an open heightmap without ZoneWorld,
and is composed from the studio's kit pieces in a new layout (no Inkbolt map layout is used), plus a few pieces built
in code with the kits' finish.

## Layout (FarmPlan, farm_plan.gd; -Z is north)
| anchor | where | what stands there |
| --- | --- | --- |
| DROP | (0, 165) | a knoll at the south end; the vista north: three turbines on the left ridge, the factory stack and brick chimney ahead, the red-white relay tower on the right ridge |
| VILLAGE | (-45, 45) | ten frontier-kit buildings round a flagstone square, well, market stalls, carts, water tower, gardens, fences |
| WINDMILLS | (-128, -25) | three 62 m turbines (rotors turning) on the west ridge, site cabin, kiosk, blade, tower section, tors, thorns, dry-stone walls |
| RELAY | (108, 8) | camp on the east ridge: banded relay tower (code-built), radar dome, sandbag ring with MG nests, pillbox, bastion, tents, trucks |
| FACTORY | (0, -95) | the robot factory: turbine-hall blocks, office block, 85 m stack + brick chimney, open assembly shed with robot lines / arms / press, tanks, transformer, pipe bridges, rail spur with wagons, containers, floodlight masts, barrier lines |
| EVAC | (-78, 128) | helipad inside a sandbag horseshoe, floodlights, windsock, tents, truck, jeep |
Moved from the old farmlands.gd: RELAY (105, 10) -> (108, 8) and EVAC (-70, 125) -> (-78, 128) (both a few metres, to sit
on their pads); WINDMILLS (-115, -25) -> (-128, -25) (onto the ridge top). DROP, VILLAGE, FACTORY unchanged.
Also: 18 fields (wheat, corn, cabbage, ploughed, pasture with round bales) with hedgerows and oaks, paddock hedgerows
across the meadows, seven roads and tracks, a meandering stream with a bridge at every road crossing (reeds, stones),
an orchard (NE), a shepherd's hut among tors (NW), a power line of 49 m pylons across the north, the woods.

## Files
- game/scripts/levels/farmlands/
  farmlands_world.gd  FarmlandsWorld (Node3D): build(), begin_look(), update(), the AI contract
  farm_plan.gd        FarmPlan: anchors, roads, the stream (stream() densified with a meander, crossings()), fields, pads
  farm_terrain.gd     FarmTerrain: the 1 m heightfield (shape: valley, ridges, knoll, wooded hills, far hills; pads,
                      graded roads, stream channel), painting (albedo + four surface-class weights per corner), height_at,
                      class_at, contact shade stamped under placed objects
  farm_ground.gd      FarmGround: near ground tiles (40 m, 1 m grid + 4 m LOD beyond 150 m, skirts), far ring out to
                      1.5 km, the stream's water ribbon; materials on the farmlands shaders
  farm_kit.gd         FarmKit: places kit pieces at authored scale, their _COL/_WCOL boxes into the box world, merges per
                      family per 40 m tile (zones.js meshesFor), MultiMesh per piece per 80 m block, LOD pairs, put_xform
  farm_pieces.gd      FarmPieces: code-built pieces on a "farm" palette with the kit contract (Hedge_A/B/C, WheatRow,
                      CornRow, Cabbage, HayRoll, Chimney, Bridge, RelayTower + far versions)
  farm_layout.gd      FarmLayout: where everything stands; fight areas, garrisons, bounds, filler cover
  farm_dress.gd       FarmDress: decals on the ground (look decal atlas + material) and dress-kit clutter
  farm_look.gd        FarmLook: the adapter that drives ZoneLook without a level (see below)
- game/shaders/farmlands/farm_surface.gdshaderinc (zone_surface.gdshaderinc + FARM_GROUND / FARM_WATER additions,
  marked "FARM:"), farm_ground.gdshader, farm_water.gdshader
- game/data/farmlands/pieces.json (bounds + collision boxes of the pieces of 13 families, from kits.json;
  tools/farmlands/extract_pieces.py), game/data/farmlands/look/farmlands.json (empty look file: no zone dressing, no volume)
- game/assets/models/kits/fps-kit-nuclearfar.glb, fps-kit-factory.glb (+ palette PNG, import files): added with
  tools/world/add_kit.sh (pylons, power-line spans, stack, hall blocks, office block; robot lines, arms, press, racks)
- game/scenes/bench/farmlands_bench.tscn + game/scripts/bench/farmlands_bench.gd
- reference/shots/maps/windfarm-*.jpg + manifest entries: Inkbolt's own open-terrain map (Wind Farm Ridge), taken
  with tools/ref/maps.js, the closest reference for an open valley
Nothing in game/scripts/zones, look, enemies, ui, weapons, fx, player or the top-level shaders was edited. The old
game/scripts/levels/farmlands.gd and world/terrain.gd are left in place.

## How the look is driven without ZoneWorld (FarmLook)
ZoneLook.begin() takes a ZoneWorld and reads theme, theme_id, plan_id, zones, clouds, elevators, root, world,
piece_names. FarmLook makes a bare ZoneWorld node (never load_level()) and fills those fields: theme = Inkbolt's
'windfarm' theme (a breezy spring day over open country: sky, sun, haze length 1100 m, fog wall 1400 m, pollen dust,
the wild-ext look), root = the Farmlands level root, world = the Farmlands box world. ZoneLook then does everything it
does on a test map: InkLook.begin_level (sun, ambient, haze, ink, grade on the post), detail array, sky dome,
ZoneShadows (4096 map, 70 m span, box follows the feet on an 8 m snap, casters = every look-material mesh and MultiMesh
under root not flagged noShadow), dust. ZoneLook.look_dir is pointed at data/farmlands/look/ during begin() so the
empty look file is read (no zone dressing, no light volume: outdoors by day sky visibility is 1 everywhere).

## Ground
Inkbolt's code-built ground is vertex-coloured with one floor class. An open valley needs several, so the ground
shader is zone_surface with one addition: four class weights per corner (CUSTOM0: grass = the windfarm look's floor
class 0, soil 6, rock 8, concrete 1); per pixel the two strongest blend through a soft threshold on the macro noise:
their detail layers cross-fade, the winner gives roughness, gloss and light wrap. Colours are the windfarm theme's
terrain palette (grass low / high / patch, track, ruts, verge, gritstone) plus soils. Objects stamp a contact shade.

## API (FarmlandsWorld)
    var fw := FarmlandsWorld.new(); add_child(fw); fw.build()          # about 5 s (terrain 0.8, layout 1, meshes 1.5)
    fw.begin_look(post, feet)                                           # post = InkLook.install_post(cam)
    cam.environment = InkLook.make_environment(fw.look.clear_color()); cam.far = fw.look.camera_far()
    fw.update(dt, cam, feet)                                            # every frame
    fw.player_start            {pos: Vector3, yaw: float}               # the drop, looking north
    fw.height_at(x, z) ; fw.floor_at(x, z, y) ; fw.anchors["FACTORY"] (Vector3 on the ground)
    fw.look.light_at(x, y, z) -> Vector3 ; fw.look.hit_class(box_id, x, z) -> surface class ; fw.look.shadows
    fw.box_world   ZoneBoxWorld: terrains[0] = {ox -240, oz -240, w 480, h 500, hf: 1 m corners}; boxes kinds
                   "wall" (buildings, big structures), "cover" (walls, hedges, trunks, crates, rocks, sandbags),
                   "prop" (thin poles, masts), "bound" (movement-only, in the woods round the map); walkable tops
                   (bridge decks, foundations, steps) have walk = 1; world.piece[id] -> fw.kit.piece_names
    fw.fight_areas [{name, ox, oz, w, h}]  drop, fields, village, windmills, relay, factory, evac (70 - 116 m a side)
    fw.garrisons   [{area, type, x, z, yaw}]  39 posts: crawler 5, drone 5, gunner 6, soldier 10, grenadier 3,
                   rocketeer 3, blader 2, bomber 2, hawk 1, jet 1, mech 1; light near the drop, heavy at the factory
    fw.physics     ZonePhysics: StaticBody3D per 48 m tile, layer 1 (movement) + 2 (shots / sight), HeightMapShape3D
Check (headless): tools/gd.sh run res://scenes/bench/farmlands_bench.tscn -- --check

## Bench
    tools/gd.sh shot res://scenes/bench/farmlands_bench.tscn -- --views --overhead --perf --out=/abs/dir
    tools/gd.sh shot ... -- --cam=x,y,z,yaw,pitch --shot=/abs/a.png        (y < 0: eye height above the floor)
    W=480 H=360 tools/gd.sh shot ... -- --sheet=/abs/list.txt --out=/abs/dir  (contact sheet: one picture per piece)
Views: drop, village, fields, stream, windmills, factory, relay, evac, border, border_n (+ overhead). A view whose
spot has a box within 14 m straight ahead moves to the nearest clear spot (printed).

## Numbers (bench --perf at the named views, 1280 x 720, look + post on, Godot monitors; software Vulkan here, so
## frame times of this machine say nothing about the Mac: draw calls and primitives are what a GPU gets)
| view | draw calls | primitives (incl. ink shells) |
| --- | --- | --- |
| drop (whole valley in view) | 565 | 2.14 M |
| stream | 460 | 1.76 M |
| village | 327 | 1.34 M |
| evac | 329 | 1.25 M |
| fields | 275 | 1.19 M |
| windmills | 194 | 0.95 M |
| relay | 174 | 0.92 M |
| factory | 200 | 0.85 M |
| border / border_n | 144 / 130 | 0.83 M / 0.73 M |
update() (rotors + look update) 0.11 - 0.16 ms CPU. The 4096 sun shadow map is redrawn only when the feet cross an
8 m snap (ZoneShadows). Budget devices: merged meshes per family per 40 m tile; MultiMesh per piece per 80 m block;
LOD pairs by visibility range (ground 1 m -> 4 m at 150 m, hedges and wheat at 110 - 120 m, wood trees -> the kit's
backdrop trees at 190 m); grass / flowers / clutter not drawn beyond 70 - 85 m; far trees and far pieces never cast.
Not measured on an Apple A18 Pro (no Mac here). Expectation: ~2 M triangles and < 600 draws at the worst view is
within what that GPU draws at 60 fps at 720p, but it must be checked on the Mac (bench --perf runs there unchanged).
Build: about 9 s on this 4-core box (terrain 4 s: the meandering stream's channel stamping; layout 2 s; meshes 1.5 s).

Cover (headless analysis, 2 m grid, distance to the nearest solid box >= 1 m tall, fields excluded): median 2.0 - 3.3 m,
90th percentile 5.6 - 8.2 m in every fight area (worst points 10 - 15 m are on the roads, where nothing is placed).
Bare ground: over the playable rectangle the farthest any point is from a solid object is 23 m (fields counted as
covered). Contract check (bench --check): 399 / 400 random rays agree between box world and physics within 0.3 m;
ground_at = physics height map within 0.053 m; 39 garrison posts, none inside a box.

## Proof (left Inkbolt, right Godot): docs/port-notes/proof/farmlands-{drop,village,factory,stream,overhead}.jpg; all
views: <scratch>/farmlands/sbs/final-*.jpg. Reference pairs: drop / fields / windmills / relay / north border against
Inkbolt's Wind Farm Ridge (windfarm-*: the one open-terrain map, added to reference/shots/maps), village / stream /
evac / west border against Pine Ridge (mountains-*), factory against Toy Town (greybox-z0-long).

## Review fixes (second pass)
- Crops rebuilt the way Inkbolt builds its grass (windfarm Sward, dress GrassTuft: thin closed three-sided spikes, no
  shell): WheatClump (8 stalks with grain ears, two leaves), CornPlant (stalk, six arching leaf ribbons, tassel, cob),
  CabbageHead (inked heart, six spreading leaves). Instanced per 40 m block over furrowed soil, bending in the wind
  (shaders/farmlands/farm_crop.gdshader, FARM_SWAY) and dither-faded out (FARM_FADE) where a light row ridge per
  8 m takes over (wheat 48 - 64 m, maize and cabbage 70 - 90 m).
- Grass, flowers, reeds and clutter dither-fade by distance (farm_kit_fade.gdshader) instead of popping. Bracken (the
  flat brown fronds) removed from the meadow.
- No wheel-mark decals within 45 m of the drop; the signpost moved out of the vista.
- Overhead glare: the look's dust motes (a box round the camera) bloomed in the orthographic overhead; the bench hides
  dust and sky for that shot.
- Buildings carrying other towns' names (Store, Trading Post, Mill, the railyard and frontier water towers, the wind
  farm sign board) replaced by unnamed kit buildings (Smithy, Bunkhouse, House, Stable, Lookout, Tanks).
- Stream: lighter water; the water shader reads the depth under each pixel and draws a light band and an ink line
  where it meets the bank.
Numbers after the fixes: drop 602 draw calls / 2.78 M primitives, wheat from 40 m 401 / 2.04 M, stream 494 / 1.86 M.
Third pass: wheat and maize rebuilt as single cards seen from both sides (farm_crop_card.gdshader, FARM_CARD:
blade edges inked from UV2.y, no shell): wheat 7 triangles a plant (a flat bent 3-triangle stalk, a 4-triangle
spindle ear), 6 plants a clump every 0.4 m; maize 17 triangles. Crops are laid after everything else and skip any
spot within 0.6 m of a solid box. The drop knoll boulder that stood in the wheat moved out; a paddock hedge no longer
crosses the east wheat field. Drop view now 601 draw calls / 2.40 M primitives.

## Known weaknesses (worst first)
1. Crop plants are low-poly spikes and ribbons in the kit style; close up the wheat reads as a field of ears, the maize
   leaves are flat ribbons. Cost: worst view about 2.8 M primitives (crops and grass are the larger share).
2. The factory's main hall, office block and stack are the power-station kit's backdrop pieces (made to be seen from
   afar): less detail at arm's length than the near kit pieces; their collision is one hand-made box each.
3. Grass and crops fade by an ordered dither (a 4 x 4 pattern is visible in the fade band if one looks for it).
4. A few generic signs remain ("Claims & Radio" on the office, the stronghold signpost, the yard speed sign).
5. No light volume (no lamps lit, sky visibility 1 everywhere): the inside of open sheds / hangars is lit like outdoors.
6. Turbine rotors turn but do not cast into the sun shadow map (flagged noShadow: the map is only redrawn on 8 m moves).
7. ZoneBoxWorld's terrain ray marches in 0.35 m steps: a ray grazing a sharp stream-bank lip can miss it (1 of 400 in
   the check). Inkbolt's own algorithm; not changed.
8. Perf numbers are from software rendering; not yet confirmed on the A18 Pro.
9. Renders were made locally (lavapipe); the AWS render farm was announced late and its use was refused by this
   session's permission system.

## Requests to other owners
- zones / look: ZoneLook.begin takes a ZoneWorld; FarmLook passes a bare ZoneWorld node as a field carrier. A small
  interface (theme, root, world, piece_names) would make that cleaner.
- zones: ZoneLook.hit_class asks ZoneKits for code-built pieces it does not know; FarmLook answers those itself.
- export: data/farmlands/pieces.json (164 KB) is read at run time; data/inkbolt/world/kits.json is not needed by this map.
