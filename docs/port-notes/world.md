# MAP STRUCTURE notes (area: world)

Inkbolt maps in Godot: same zones, pieces, collision boxes, nav grids and flow fields. Read tools/world/README.md first.

## How it works (important: what is ported and what is built by Inkbolt's own code)
- A level in Inkbolt is built at load by zones.js + the theme's own JS (70 theme files, 20-58 functions each: wall choosers,
  terrain heights, backdrop builders) + rooftops.js + doors.js. Theme code cannot become data, so:
  * tools/world/export_world.js runs the UNMODIFIED Inkbolt builder in Node (real three.js r128, a GLB reader instead of
    assets.js) and writes the built level: game/data/inkbolt/world/levels/<plan>.json. All 73 plans export.
  * game/scripts/zones ports everything that RUNS: box world (query / ray / los / floorAt / groundAt / voids / terrain),
    nav grid build (single + 4-layer), renav, flow fields, flow directions, gates, trail arrows, zone visibility, portal
    culling, lifts, moving lines, breakable doors (doors.js), clouds, theme.below lift. Level construction itself
    (parsing, wall modules, symbols, decks, terrain, sunk floors, gate frames, trails, hatch, backdrop rings) is NOT
    re-implemented in GDScript: its results are in the level file.
- Node harness == real game: tools/world/compare_fixture.js, bit-equal on greybox, mountains, roboticslab
  (boxes, masks, zones, gates, trails, hatch, every mesh, nav grids, flow fields, floorAt, rays).

## Files
- tools/world/*                         exporter, browser fixture / screenshot script, compare, add_kit.sh, README.md
- game/data/inkbolt/world/              plans.json, themes.json (data only; "_fn" lists the functions left out), zones.json,
                                        kits.json (every piece of all 76 world families: counts, bounds, _COL/_WCOL boxes), index.json,
                                        levels/{greybox,mountains,roboticslab}.json
- game/assets/models/kits/              fps-kit-{toytown,mountains,roboticslab}.glb (+ palette PNG, import settings)
- game/scripts/zones/zone_world.gd      ZoneWorld (Node3D): load_level, queries, gates, trails, visibility, portal cull, update
  zone_box_world.gd ZoneBoxWorld        zones.js World, 1:1 (parallel arrays by box id)
  zone_nav.gd       ZoneNav             per-zone nav grid + flow field, 1:1
  zone_area.gd      ZoneArea            one zone's record
  zone_kits.gd      ZoneKits            kit GLB loader (IB.Assets for world families), spawn-can split (ai.js splitCan)
  zone_mesher.gd    ZoneMesher          merge pieces -> ArrayMesh, code-built geometry, THE material factory
  zone_physics.gd   ZonePhysics         StaticBody3D colliders from the boxes + ground
  zone_lifts.gd / zone_lines.gd / zone_doors.gd   lifts, moving lines, breakable doors
  zone_data.gd      ZoneData            JSON tables + base64 block decoding
- game/scenes/test/zones_tests.tscn (+ scripts/test/zones_tests.gd, scenes/test/zones_fixtures/*.fixture.json from the real game)
- game/scenes/bench/zones_bench.tscn (+ scripts/bench/zones_bench.gd)

## API (ZoneWorld)
    var zw := ZoneWorld.new(); add_child(zw); zw.load_level("mountains")      # plan id or campaign level number
    zw.begin_look(post)            # look.js Look.begin: InkLook.begin_level + floor class + hides puff clouds (look on)
    zw.reset_level_state()         # game.js resetLevelState (zone part); zw.clear_zone(i); zw.enter_zone(i); zw.exit_progress(px, pz)
    zw.update(dt, player)          # gates, trail arrows, clouds, moving lines (+ carry), door sparks; player = {x, y, z, on_ground, radius, height}
    zw.update_lifts(dt, riders)    # riders: [{x, z, y, ride: Callable(dy)}]  (Inkbolt runs it in the fixed 60 Hz step)
    zw.portal_cull(cam_pos)        # before drawing; zw.portal_restore()
    zw.world.ray(ox, oy, oz, dx, dy, dz, max_t, skip_kind) -> bool; then hit_t, hit_box (-1 ground), hit_nx/ny/nz
    zw.world.los(...), query(x0, z0, x1, z1, out), floor_at(x, z, y), ground_at, ground_normal, void_at
    zw.zones[i]: ox, oz, w, h, rows, layers, plan (waves), entry (Vector2 x, z), spawns [{x, y, z, can}], pickups, mounts,
                 doors, lines, wall_mods, entry_gate, exit_gate, group (Node3D), ground, meshes, nav (ZoneNav), raw
    nav.flow_field(tx, tz, ty); nav.flow_dir(x, z, y) -> bool (dir_x, dir_z); nav.nav_node / nav_cell / is_open / renav()
    zw.set_gate(gate, open, instant); zw.light_trail(trail, n); zw.set_visible_zone(i); zw.zone_at(x, z); zw.player_start()
    ZoneDoors.hit(zw, box_id, dmg, x, y, z, nx, ny, nz, from) / blast(zw, x, y, z, R, dmg) / reset(zw); ZoneDoors.hp_mul = AI.hpMul
    zw.set_box_on(id, on) / set_box_y(id, y0, y1) / register_runtime_box(id)   # box world + collider together
    signals: level_loaded, gate_moved, gate_slammed, trail_lit, zones_shown, nav_changed, door_damaged, door_broken,
             door_sparks, lift_arrived
- Colliders: layer 1 = everything that stops movement (incl. the invisible zone bounds), layer 2 = what also stops
  shots / sight (no bounds). Character mask 1; a physics ray equal to World.ray uses mask 2. Ground: plane y = 0,
  HeightMapShape3D per terrain, slabs round void / sunk masks.
- Coordinates: same as Inkbolt (metres, -Z north, yaw 0 looks -Z). Zone cell (c, r) = x in [ox + c, ox + c + 1], z in [oz + r, ...].

## Where the next stages plug in
- Materials: ZoneMesher.material(desc) is the only place map materials are made (ZoneMesher.material_override =
  Callable swaps it). desc.k: ground (code-built, vertex colours) | kit (family palette) | toon (moving-line items) |
  cloud | vcol (trail arrows) | unlit (theme.glow, force-field doors) | shader (theme water etc.: placeholder).
  Every MeshInstance3D has meta "zone_mat" (desc), "zone_geo" (pieces | piece | raw), and "staticMerge" / "farDetail".
- ZoneWorld.begin_look(): the comment there lists Look.begin's order: sky + haze (atmo.js), post, Dress.build(level, L)
  (uses zones[i].wall_mods, rows, layers, mounts; theme data in zw.theme), Shadows.begin (casters: meshes with meta
  staticMerge), LightGrid.begin + bakeZoneNow(0) (InkLook.set_u("u_grid", ...)), Atmo.beginExtras.
- Surfaces: kit meshes keep COLOR (R AO, G ground AO, B wear), UV = palette cell, UV2.x = ink shell; merged per family and
  40 m tile exactly as zones.js meshesFor. Ground meshes: COLOR = Inkbolt's vertex colour, no UV.
- rooftops.js: its build step is already in the level files (void masks, parapets, building masses: level "extra"
  roofZones, zone.raw roofs / sites). NOT ported: Rooftops.update (falls, robots throwing planks) and reset. A plank is
  world.add + walk flag + zw.register_runtime_box(id) + zones[i].nav.rebuild().
- AI: spawn cans: zones[i].spawns[k].can = {piv (Node3D, YXZ), yaw, a, v, hold, x, y, z}; ZoneKits.can = hinge constants
  (ai.js CAN). Lids are separate meshes (as ai.js setupCans); the zone mesh holds the can bodies.
- Game loop: weapon stands, pickups meshes, wave logic are not here. zones[i].plan.waves / pickups / mounts carry the data.

## Proof
- Numbers: tools/gd.sh run res://scenes/test/zones_tests.tscn -> 18k checks on the 3 test maps against fixtures from the
  REAL game in the browser + the exporter's check values; with -- --all --levels-dir=<export of every plan>/levels/ all
  73 plans pass (150k checks: nav grid + flow field digests, floorAt, rays, queries, gates, doors, lifts, lines, colliders).
- Pictures (left Inkbolt, right Godot): <scratchpad>/world/sbs/*.jpg ; Inkbolt shots + cameras: <scratchpad>/world/ref
  (shots.json), Godot shots: <scratchpad>/world/gd, collision overlay: <scratchpad>/world/gd_boxes.

## Known gaps
1. Level CONSTRUCTION is not re-implemented in GDScript: Inkbolt's own zones.js + theme code builds each level in Node at
   export time (tools/world/export_world.js); GDScript rebuilds the scene from that file and ports the run-time parts.
   A changed zone map / theme needs a re-export. There is no load of a single zone, and the method is load_level() (load is a GDScript built-in).
2. In the repo: level files + kits of greybox, mountains, roboticslab only. The other 70 plans export (about 80 MB JSON) and
   pass the numeric tests from a scratch export, but their kits are not converted and nothing of them was looked at.
3. The city below a tower (highrise, hotel, office, spire, techhq, towersite) is left out of the level files unless
   --below (10-25 MB each); its shader is not ported. Theme shader meshes (mossgarden water, stronghold, tower plugs)
   are exported but drawn with a plain vertex-colour placeholder. Canvas-painted theme textures (mossgarden, seabase) are not exported.
4. Theme backdrop tick functions (27 levels: moving / blinking backdrop parts) are JavaScript and are not run: those parts stand still.
5. rooftops.js run time (falls, planks thrown by robots, reset) is not ported; its build output is in the level file (highrise only).
6. Not visually checked (no test map has them): lifts, moving lines, breakable doors, theme.glow meshes, portal culling.
   They are logic-tested on the exported data of mall, datacenter, factory, hotel without their kits.
7. Portal culling tests the sphere round a mesh's bounding box (never smaller than three.js's bounding sphere): it hides the same or fewer meshes.
8. Trail arrows, theme.glow and force-field leaves use unshaded StandardMaterial3D: no Inkbolt fog on them, and they do
   not follow InkLook.display_buffer.
9. Vertex ORDER inside a piece differs from three.js (Godot's importer reorders); as a set the vertices agree within 6.1e-5 m, counts are equal.
10. Flow field: 1 to 18 ms per call in GDScript on the CI box (largest maps about 100k nodes); ai.js calls it every 0.25 s
    for the active zone. May need a worker thread on the biggest maps.
11. Colliders: terrain is a HeightMapShape3D (triangles; Inkbolt samples bilinearly), void / sunk floors are slabs with
    sides; 21 to 66 bodies per level. Character controller on top of them is not part of this stage.
12. Seen in the side-by-sides and left to the next stages: sky, fog, surface textures, dirt decals, shadows, light pools.
    Game objects in the Inkbolt shots that are not map structure: pickups, weapon stands.
13. The test fixtures (game/scenes/test/zones_fixtures, 2.4 MB) and kits.json (3.2 MB, not read at run time) would be
    exported with the game: export_presets.cfg exclude_filter could add scenes/test/* and data/inkbolt/world/kits.json.
