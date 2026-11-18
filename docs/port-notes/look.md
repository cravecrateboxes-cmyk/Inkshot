# INK LOOK notes (area: look)

Port of Inkbolt's rendering look to Godot 4.4.1: render.js (toon factory, ink outline), assets.js, gunskins.js (game + core),
surface.js (world / actor / decal light model), look.js, data/looks.js, post.js, trooperrig.js recolour.

## Files
- game/shaders/ink_lib.gdshaderinc        colour rule, ink width, fog (atmo.js), cloak, noise
- game/shaders/ink_gun.gdshader           gun skins + tactical shading (viewmodel arms, guns, world guns, rim)
- game/shaders/ink_toon(.gdshader|_linear.gdshader|_body.gdshaderinc)   classic toon ramp (look 'none')
- game/shaders/ink_surface.gdshaderinc + ink_world / ink_actor / ink_decal (.gdshader) and ink_world_lit / ink_actor_lit
- game/scripts/look/ink_look.gd (class InkLook), ink_looks.gd (InkLooks), ink_post.gd (InkPost, CompositorEffect),
  ink_look_ticker.gd, data/looks.json, data/surfaces.json (exported unchanged from Inkbolt src/data)
- game/scripts/tools/post_import_glb.gd   adds CUSTOM0 = pre-skinning position
- tools/dequantize_glb.mjs                Inkbolt GLB -> Godot GLB: `cd <scratchpad>/gt && node /home/user/inkshot/tools/dequantize_glb.mjs <src.glb> <dst.glb> ...`
- game/assets/models/*.import             no LODs / tangents / shadow meshes / compression / node-type suffixes; palettes lossless, no mipmaps
- Bench: game/scenes/bench/look_bench.tscn (rebuilds dumped Inkbolt frames), look_smoke.tscn (every shader variant),
  look_tests.tscn (headless, 620 checks); game/scripts/bench/look_ref.js (Inkbolt capture + JSON dump), look_cmp.py, look_proof.py

## Mesh contract (all fps-*.glb were re-converted; kits must go through the same tool)
- UV2.x > 0 = ink-shell vertex, NORMAL * UV2.x = outline direction (Inkbolt aHull). COLOR.r = AO (kits: G ground AO, B wear;
  troopers A = 0 on the removable carbine). CUSTOM0.xyz = position before skinning (post-import script).
- Import with nodes/use_node_type_suffixes=false (a node named *_Wheel became a VehicleWheel3D otherwise).

## Colour rule
Inkbolt has no colour management: maths on display values. Every look shader computes the display value and returns
ink_to_linear(v); Environment must be Linear tonemap, no glow / fog / ambient (InkLook.make_environment()). Colours go to
shaders as Vector3 display values (InkLook.rgb(0xRRGGBB)); palette textures raw, nearest.
Optional InkLook.display_buffer = true: the colour buffer itself holds display values (MSAA resolve and alpha / additive
blending then equal Inkbolt's); needs every material of the camera to write display values and an InkPost on every camera.

## API (see doc comments in ink_look.gd)
toon_material(opts) / family_material(fam) / actor_material(fam, opts) / tactical_material(fam, uni, surf) / gun_material(gun, tier, uni, out_max, rim)
convert(root, "world" | "actor" | "viewmodel", opts) ; skin_weapon(root, weapon_id, tier, uni) ; layer_on(name, tier)
palette / register_palette / surf_texture / surf_all / surf_flat / gun_skin_texture / recolour_palette
begin_level(theme_id, env, post) / end_level / set_u(name, value) / refresh() / flash(...) / update(dt) (auto ticker)
set_viewmodel_light / update_viewmodel(dt, sample, cam_pos) / light_at(sample) / set_cloak
make_environment / setup_world_view / setup_viewmodel_view / viewmodel_fov / vfov / install_post(cam, tier, overlay)
Per-instance (instance uniforms on the MeshInstance3D): u_fx (flash, ink, tint kind, amount), u_tint, u_tint2, u_inst_color, u_tr_fx.
Light grid for the map agent: set_u("u_grid", tex), u_grid_o, u_grid_y, u_grid_i, u_grid_on; detail array: u_detail, u_detail_on.

## Proof (left Inkbolt, middle Godot, right abs diff x4): <scratchpad>/look/proof/*.jpg
Reference frames + dumps: <scratchpad>/look/ref (viewmodel), ref2 (actors), ref3 (robot states). Godot output: gd, gd2, gd3.

## Requests to other owners
- scripts/player/player.gd _setup_viewmodel_view: after box.add_child(sv) call InkLook.setup_viewmodel_view(sv, vm_cam);
  drop its own Environment / fill light; InkLook.setup_world_view(get_viewport(), cam); InkLook.install_post(cam) and
  InkLook.install_post(vm_cam, "high", true); world fov = InkLook.vfov(100, aspect).
- Level code: InkLook.begin_level(theme_id, env, [post, vm_post]) at level start; feed update_viewmodel() from the light grid.
- Set InkLook.px_scale on HiDPI (outline widths are CSS pixels).

## Known gaps: see the final report of the look stage.

# LOOK-FIX (after the independent QA of the look port) - what changed, what to know

## 1. One bloom + one grade for world + viewmodel (post.js order)
- InkPost on the WORLD camera now lays the viewmodel SubViewport over the world's colour buffer first (new MERGE pass), then
  runs bright pass / bloom chain / composite once on the finished frame, exactly as post.js does after r.clearDepth() +
  r.render(vmScene). The viewmodel camera has NO InkPost any more; its SubViewportContainer draws nothing (InkLook swaps the
  container's material). The viewmodel SubViewport is use_hdr_2d (16-bit float: keeps the headroom above 1.0 that bloom needs).
- API (old call sites keep working):
    InkLook.attach_player_view(world_cam, sv, vm_cam, tier = "high", clear = null) -> InkPost     ONE call: MSAA, neutral
        Environments, 58 deg lens, post with the viewmodel merged. clear = null keeps the world's Environment.
    InkLook.setup_viewmodel_view(sv, vm_cam, tier)     registers the overlay; InkLook links it to the post of whatever camera
        is current in the host viewport (kept linked by the ticker when the camera changes)
    InkLook.install_post(cam, tier)                    idempotent (same InkPost back); identity until a level look exists
    InkLook.install_post(vm_cam, tier, true)           legacy form: returns the WORLD camera's InkPost (no second chain)
    InkLook.post_of(cam) ; InkLook.adopt_viewmodel(node)   (auto set-up for a viewmodel in a SubViewport nobody set up)
    InkLook.begin_level(theme, env)                    now also applies the grade to the window's post (no need to pass it);
                                                       end_level() puts it back to identity (post.js applyLook(null))
- Measured (pearl pip, added light next to the bright slide at 2 / 6 / 10 / 16 / 24 px): Inkbolt 20.5 / 16.0 / 12.9 / 10.3 / 8.5,
  Godot now 20.4 / 16.1 / 12.8 / 10.1 / 8.5 (before: 14.5 / 11.7 / 9.5 / 8.2 / 7.4). Viewmodel and world are the same frame
  (checked: a box moved in the viewmodel shows at its new place in the frame it moved).

## 2. Noise hash = the reference renderer's, on every GPU (shaders/ink_lib.gdshaderinc ib_sin / ib_h / ib_h2)
- fract(sin(dot(p, k)) * 43758.5453) depends on the last bits of sin(): each driver gives another lattice. Measured: the
  Inkbolt reference pictures come from Chromium's software GL (ANGLE on SwiftShader) whose sin() is
      x2 = x * -0.15915494 + 0.25 ; z = 0.25 - abs(x2 - roundEven(x2)) ; ((A z^2 + B) z^2 + C) z   (separate float32 ops)
  with A, B, C = (36288 - 20736 sqrt3) / 5, 288 sqrt3 - 540, (47 - 9 sqrt3) / 5: max error 1.9e-4, so its lattice has
  nothing in common with an exact-sin lattice (same statistics: vein coverage 14.2 % vs 15.6 % of a gun-sized volume).
  ib_sin() repeats those operations (ib_x() = max(v, -1e30) keeps drivers from fusing / reordering them).
  Bit-exact on the CPU twin for 65 536 sin arguments and 884 736 lattice points; on lavapipe 27 648 of 27 648 lattice values
  equal (scenes/bench/look_hash_test.tscn). Camo blocks, molten veins, damascus, aurora, grime and the world's macro
  blotches now sit where the reference pictures have them.
- NOT checked on Apple hardware (none here): run `Godot --path game res://scenes/bench/look_hash_test.tscn` once on the Mac.
  If it prints FAILED the barrier does not hold on that driver: patterns then sit elsewhere (same look).
- What Inkbolt shows in a browser ON THE MAC is its own (third) lattice, unknown here. `#define IB_NATIVE_SIN` in
  ink_lib.gdshaderinc switches the port to the GPU's own sin() if the owner wants Mac-browser parity instead.
- Tools: scripts/bench/look_hash_probe.js (dump sin + lattice from the reference backend), look_hash_check.py (CPU twin +
  comparison), scripts/bench/data/look_hash_ref.bin (96 x 96 x 3 reference values for the GPU test).
- Other shaders with their own copy of the hash (shaders/fx/fx_pool.gdshader ...) still use the GPU's sin: include
  ink_lib.gdshaderinc and call ib_h2() / ib_sin() to get the reference placement there too.

## 3. Display-referred buffer is now the DEFAULT (InkLook.display_buffer, set in _static_init when a RenderingDevice exists)
- MSAA resolve and blending on display values as Inkbolt: ink pixels darker than 60 now within about 1 % of Inkbolt's
  (gunner 7571 vs 7516, soldier 16790 vs 16790, mech 11030 vs 10885), subject brightness offset 0.0 .. +0.26 of 255.
- The window's current camera gets a decode-only InkPost by itself (ticker). A SubViewport camera of your own does NOT:
  call InkLook.install_post(cam, "low") on it, or write linear light there (as fx/boom.gd's word overlay does).
- NOT PORTED SCENES: a world camera whose Environment was not made by InkLook.make_environment() (a WorldEnvironment with
  StandardMaterial3D content, e.g. scenes/levels/farmlands.tscn today) makes InkLook switch display_buffer OFF for the run
  (warning printed) so that scene keeps its colours. Third-party materials that copied the flag at creation keep it.
  A ported level must therefore set its Environment with make_environment() (or attach_player_view(..., clear)) BEFORE
  the player sets up its views, or have no Environment at that moment.
- Headless (tools/gd.sh run) has no RenderingDevice: display_buffer is false there.

## 4. Reference capture (scripts/bench/look_ref.js)
- One game step is now drawn twice (post, then the same state through the identity composite) and dumped in between: post
  frame, raw frame and dump are one moment. (Before, the raw frame was one step later than the post frame: troopers moved,
  robots were still fading in, the legendary shimmer band was one frame off.) New env VMS=vm-pip,... to pick viewmodel shots.
- New same-moment sets: <scratchpad>/look-fix/ref4 + ref5 (Inkbolt), gd4 + gd5 (Godot). Proof sheets:
  <scratchpad>/look-fix/proof/F*.jpg (python3 game/scripts/bench/look_proof_fix.py <ref> <gd> <out>).

## 5. Still open / owned elsewhere
- The main scene (scenes/levels/farmlands.tscn) is still the old greybox: InkLook now wires the player's views correctly
  (player.gd calls setup_viewmodel_view + install_post), but no level calls begin_level there. With ZoneWorld + ZoneLook
  (zones_bench --post) the map shows the look: <scratchpad>/look-fix/sbs_world_mountains_long.jpg.
- Viewmodel light: ZoneLook.update() feeds InkLook.update_viewmodel() from the baked light volume (world-look stage).
  update_viewmodel() with an empty sample now leaves the light as it is (look.js: no volume -> return).
- Contact shadow under enemies: ai.js calls FX.blob(r.x, r.fy || 0, r.z, T.vis.shadow * (T.vis.flying ? 0.8 : 1 - min(0.5,
  r.y - r.fy))) every frame; the port has InkFX.blob(x, y, z, r) (scripts/fx/fx.gd). The enemies port must make that call
  (scripts/enemies/enemy.gd is the old enemy and has no AI.VIS data).
- Wanted autoload: none. HiDPI: set InkLook.px_scale = window content scale (outline widths are CSS pixels).
