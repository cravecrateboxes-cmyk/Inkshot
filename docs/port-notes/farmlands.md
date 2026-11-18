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
