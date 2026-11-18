# MAP LOOK notes (area: worldlook)

The three test maps (greybox "Toy Town", mountains "Pine Ridge", roboticslab) now carry Inkbolt's tactical look in
Godot: sky dome, haze, surface light model with the detail array, light volume from the map's lamps, sun shadow map,
decals, clutter, post. Read tools/world/README.md ("Map look") for the pipeline and the non-obvious facts.

## What is ported live and what is made by Inkbolt's own code at export time
- LIVE (GDScript + shaders): look.js Look.begin / Look.update for the level (ZoneLook), atmo.js sky dome (tactical and
  classic), dust motes, lamp cones, render.js applyFogFar (tier fog cap), surface.js detail array + floor class +
  pieceClass / hitClass, shadows.js (ZoneShadows: box fit, redraw rules, three.js r128 PCFSoft filter, bias, edge fade),
  lightgrid.js sampleAt (CPU sample), look.js lightAt and the viewmodel light sample.
- EXPORTED (not ported to GDScript): lightgrid.js collect + bake (emitters, cells, sky visibility) and dress.js build
  (decals, clutter). tools/world/export_look.js runs both unmodified in Node on the built level and writes
  game/data/inkbolt/world/look/<plan>.json. A changed map needs a re-export. All 73 plans export without error
  (about 90 MB, not in the repo).

## Files
- game/scripts/zones/zone_look.gd (ZoneLook), zone_shadows.gd (ZoneShadows); changed: zone_mesher.gd (materials),
  zone_kits.gd (the dress family), zone_world.gd (begin_look / update_look / look)
- game/shaders/world/: zone_surface.gdshaderinc (ink_surface.gdshaderinc + 3 marked additions), zone_shadow.gdshaderinc,
  zone_world / zone_decal / zone_actor .gdshader, zone_caster, zone_sky, zone_unlit(.gdshaderinc, _add), zone_dust, zone_cone
- game/assets/textures/world/detail.png (+ .import: 2D array, 14 layers, mipmaps), decals.webp (+ .import)
- game/data/inkbolt/world/look/{greybox,mountains,roboticslab}.json; levels/*.json re-exported (new node flag noShadow)
- game/scenes/bench/zones_look_tests.tscn + scripts/bench/zones_look_tests.gd + zones_look_fixture.json;
  scripts/bench/zones_bench.gd (flags --post --ref-shadow --shadow-dump --smoke --frames --portal --classic --tier)
- tools/world/: export_look.js, look_dump.js, compare_look.js, look_fixture.js, look_shadow_dump.js, make_textures.py,
  ref_shots.py, README.md; export_world.js (noShadow in ud)

## API
    zw.load_level("mountains")
    var L := zw.begin_look(post, feet)        # post: InkPost or [InkPost]; feet: Vector3 the shadow box starts on (default: spawn)
    cam.environment = InkLook.make_environment(zw.look.clear_color()); cam.far = zw.look.camera_far()
    zw.update(dt, player) ; zw.update_look(dt, cam, feet)     # every frame; update_look after update
    zw.look.sample_at(x, y, z) -> {local: [r, g, b], sky}     # light volume on the CPU (lightgrid.js sampleAt)
    zw.look.light_at(x, y, z) -> Vector3                       # look.js lightAt: multiplier for unlit marks placed in the world
    zw.look.hit_class(box_id) -> int ; ZoneLook.piece_class(piece_name)   # surface class a bullet hit (-1 = ground)
    ZoneLook.with_shadow(mat)                                  # an InkLook 'actor' / 'world' / 'decal' material -> receives the sun shadow
    ZoneLook.tier = "high"                                     # before begin_look (only "high" has matching shaders, see gaps)
    zw.look.shadows (ZoneShadows): on, span, map_size, matrix, texture(), dirty()
    zw.look.report                                             # what begin built
- Robots / troopers / drops receive the sun shadow in Inkbolt (shadows.js markActors). Here: make their material with
  ZoneLook.with_shadow(InkLook.actor_material(...)). Without it they are lit as if no shadow fell on them.
- Meshes added to the level later that should cast: put them under zw.root before begin_look, or call
  zw.look.shadows.begin again; shadows.dirty() redraws the map.
- No autoload, no project.godot change. The shadow map is a 4096 x 4096 SubViewport with its own world; nothing to set
  on the main camera.

## Proof
- Pictures (left Inkbolt reference, right Godot, same camera, post on): <scratchpad>/worldlook/proof/
  {greybox,mountains,roboticslab}.jpg (4 spots each) and <plan>-<spot>.jpg (pair + difference x4);
  shadowmap-{greybox,mountains}.png (Inkbolt's shadow map | Godot's | difference x8);
  shadowbox-states-*.jpg (Godot only: reference shadow state vs in-play state).
- Numbers: tools/gd.sh run res://scenes/bench/zones_look_tests.tscn -> 1060 checks, 0 failed (look uniforms, fog,
  ink, floor class, sky, shadow matrix, caster counts 27 / 68 / 46 = Inkbolt's, lamp light of every cell bit-equal,
  decal + clutter counts and geometry, the surface class of every loaded kit piece). zones_tests still 18,052 / 18,052.
  node tools/world/compare_look.js: decals, clutter, emitters, lamp light bit-equal on all three; sky visibility equal
  on greybox + roboticslab, 317 of 25,578 cells differ on mountains (GPU sub-pixel snapping in the reference).
- 12 pairs: mean abs difference 2.8 to 8.1 / 255, median 1.7 to 2.3 (the grain floor), image means within 1.2 / 255
  except three mountains shots (sky: up to 4.1 in blue). Raw renders: <scratchpad>/worldlook/final.

## Requests to the look stage (game/scripts/look, game/shaders)
1. InkLook hands U["u_flash_p"] / U["u_flash_c"] (the Array objects) to every surface material; when a level's
   materials are freed the arrays come back EMPTY and update_viewmodel() / flash() index out of bounds (seen on every
   second level load). Pass duplicates. ZoneLook restores them each frame as a workaround (_guard_flash_arrays).
2. toon_material({look, map, surf: Vector4}) leaves u_surf unset: the default white texture reads as class 15
   (emissive, x1.8). Inkbolt gives such a material S.texFor('') (class 0). ZoneLook sets it for the decal material.
3. begin_level does not cap the fog wall by the graphics tier (render.js applyFogFar, game.js TIERS: 120 m on high;
   fog.tierScale themes scale instead). ZoneLook._apply_fog_far corrects InkLook.fog["far"] after begin_level.
4. zone_surface.gdshaderinc is ink_surface.gdshaderinc plus the shadow map (3 additions marked "ZONE:"): merge it back
   so there is one copy; ink_world_lit / ink_actor_lit and InkLook.sun_shadows are then not needed by the maps.
5. The noise finishes and the sky clouds share the fract(sin()) hash: GPU dependent, see README.

## Requests to the game / other stages
- player / game loop: call zw.begin_look and zw.update_look as above; InkLook.install_post(cam) for the grade.
- AI: spawn-can lids are drawn shut; the reference pictures show them popped open after the first wave.
- Pickups, the weapon stand + ring, the red barrel in roboticslab are game objects: reference pictures only.
- FX: zw.look.light_at() for bullet holes / scorch, zw.look.hit_class() for impact effects by material.
- export_presets.cfg: scenes/bench/zones_look_fixture.json (76 KB) need not ship.

## Known gaps: see the final report of this stage (worst first).
