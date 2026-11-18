# EFFECTS notes (area: fx)

Port of Inkbolt's effect runtime to Godot 4.4.1: fx.js, boom.js, dmgnum.js, status.js, skillfx.js, drops.js (visuals),
wdrops.js (visuals), the weapons.js muzzle flash, boom.js screen ink. Formulas, constants, pools, random-number order
are the JS, line for line.

## Files (all in /home/user/inkshot/game)
- scripts/fx/fx.gd           class InkFX      = fx.js (IB.FX): decals, ink puffs, chunks, plain tracers, blob shadows, gems
- scripts/fx/boom.gd         class Boom       = boom.js: cards, toon puffs, words, debris, casings, canisters, all hooks
- scripts/fx/screen_ink.gd   class FxScreenInk = boom.js B.Screen (hurt splats + drips, low-health vignette, kick lines / flash)
- scripts/fx/dmgnum.gd       class DmgNum     = dmgnum.js
- scripts/fx/status.gd       class InkStatus  = status.js (IB.Status)
- scripts/fx/skillfx.gd      class SkillFX    = skillfx.js (IB.SkillFX)
- scripts/fx/drops.gd        class Drops      = drops.js visuals + spawn / update / peek_target / on_kill, hooks for the bag
- scripts/fx/wdrops.gd       class WeaponDrops = wdrops.js visuals + spawn / lay_down / take / use_target / envelope
- scripts/fx/muzzle_flash.gd class MuzzleFlash = weapons.js W.flash (star, side flares, cone, tier tints, per-class scale)
- scripts/fx/fx_env.gd       class FxEnv      THE adapter: camera, map, game state, AI, light sampler, camera feel
- scripts/fx/fx_rand.gd      class FxRand     Math.random (randf, or a seeded mulberry32 for benches)
- scripts/fx/fx_assets.gd    class FxAssets   textures, dumped meshes, GLB meshes by node name, three.js-shaped planes, Batch (MultiMesh)
- scripts/fx/data/fx_geo.json, fx_tables.json   boom.js IB.Geo meshes and AI.VIS / LOOT / css tables dumped from the running game
- scripts/core/fx.gd         autoload Fx: thin entry (ensure, auto update, shake_offsets, old wrappers, releases hooks at exit)
- shaders/fx/*.gdshader      card, word, puff, atlas (+blend), flat (+overlay), glow, points, pool, wd_beam / wd_floor / wd_mote, vignette
- shaders/fx/fx_blend.gdshaderinc   display-space blending in a linear buffer (see below)
- assets/textures/fx/*.png   Inkbolt's own canvas textures (fx atlas, card atlas, word atlas, drop wisp / fade / disc, shaft, spark, 8 screen splats)
- Bench: scenes/bench/fx_bench.tscn, scripts/bench/fx_bench.gd, fx_scenes.json (34 shared scenes), fx_ref.js (Inkbolt capture),
  fx_ref_assets.js (texture / mesh dump), fx_proof.py (side-by-sides + numbers)

## How to call (static, snake_case of the JS, same argument order; colours 0xRRGGBB, -1 = JS undefined)
    InkFX.init(scene_root)        # once per level scene (the Fx autoload does it on first use: Fx.ensure())
    InkFX.update(dt, cam, player, magnet, on_collect)   # every frame after the camera is placed; runs Boom + numbers too
    InkFX.puff / decal / impact / chunk / tracer / blob / drop_gem / vacuum_gems / count_gems / word / damage_number / clear
    Boom.explode(x,y,z,kind,s_mul,quiet) / blast / robot_death(r, quiet) / robot_hit / impact(x,y,z,nx,ny,nz,box) / tracer(a..b, def)
    Boom.arc / zap / lightning / chain_burst / status_fx / muzzle / bolt_hit / gate_slam / shatter / dust_line / gem_burst / sparks
    Boom.zone_clear(gate, last, ceiling) / on_fire(ws, def) / word(id, x,y,z,size,force) / level_start(level, L)
    Boom.hit_can / on_blast / canisters / place_cans ; Boom.init_casings(viewmodel_scene_root)
    InkStatus.apply(robot, kind, dps, dur) / update(dt, on_kill) ; SkillFX.begin / on_hit / update / sync_mesh(t) / try_cloak ...
    Drops.init(scene) / spawn(item, x, z, y) / update(dt, t, player) ; WeaponDrops.init / spawn(id, tier, x, z, melee, y, level, roll) / update / take
Frame order of game.js (the Fx autoload does this when Fx.auto_update is true; a game loop should set it false and do it itself):
    if FxEnv.hitstop > 0: FxEnv.hitstop -= dt; dt = 0        InkLook.update(dt_raw)
    InkStatus.update(dt); SkillFX.update(dt, on_kill, player); SkillFX.sync_mesh(t)
    Drops.update(dt_raw, t, player); WeaponDrops.update(dt_raw, t, player); InkFX.update(dt_raw, cam, player, magnet, on_collect)
Differences from the JS signatures: Boom.zone_clear takes the gate ({x,z,w}) instead of (level, i); Boom.impact's box is
{"cls": 0..15} (surface.js hitClass is map knowledge), null = the level floor's class (InkLook.cur.floor.cls); Boom.tracer's def
carries "tier" (GunSkins.tierOf); Boom.on_fire's ws = {"eject": Vector3 in the viewmodel scene, "vm_visible": bool}.

## Adapter (FxEnv): what other systems set
    FxEnv.camera (else the viewport camera), FxEnv.player = {x, y, z, yaw, alive, health, maxHp}, FxEnv.mode ('play' ...),
    FxEnv.world = zone_world.world (floor_at / ray / los), FxEnv.ai (damage, robots, raycast, cloak), FxEnv.light_sampler,
    FxEnv.reduce_flash, FxEnv.level. Hooks: Boom.explode_hook / set_cells_hook / zone_visible_hook, Drops.collect_hook /
    free_spot_hook, WeaponDrops.take_hook. A robot is a Dictionary or object with on, type, x, y, z, state, rogue, hp, maxHp, wet ...
Camera feel the effects ask for: FxEnv.trauma (signal Fx.trauma_added; shake = trauma^2, Fx.shake_offsets(t) gives game.js's
pitch / yaw / roll offsets, decay 1.6 / s), FxEnv.hitstop (signal Fx.hitstop_requested), screen flash / lines / ink: FxScreenInk.
NEVER leave a lambda in a static hook at exit: Godot corrupts the heap ("corrupted size vs. prev_size"); Fx._exit_tree clears them.

## Blending (important)
Inkbolt blends effects on display values; Godot's 3D buffer is linear light (ink at 50 % comes out lighter, glows dimmer).
All blended fx shaders are blend_premul_alpha and go through fx_over() / fx_glow(): they read the opaque screen copy, blend
in display space and return the linear difference. With InkLook.display_buffer = true (set BEFORE InkFX.init) FxAssets
compiles them with FX_DISPLAY_BUFFER: plain premultiplied display values, no screen copy. Both modes measured the same.
Words are drawn in their own SubViewport after the post stack (Inkbolt: IB.Post.overlay), premultiplied display values.
2D (damage numbers): CSS pixels are converted with the canvas stretch (project is 1920 x 1080 canvas_items) and InkLook.px_scale.

## Proof (left Inkbolt, middle Godot, right abs diff x4; one row per sampled frame)
<scratch>/fx/proof/<scene>.jpg (34 sheets) + numbers.txt ; display-buffer mode: .../fx/proof_db/
Both games run the same scene list with the same seeded random stream and the frame times of the capture, on a plain stage
(level hidden, flat ground, sun and sky kept, no level shadow / light volume). numbers.txt: cards, toon puffs, particles, gems,
words compared instance by instance on every sampled frame of all 34 scenes: counts equal, max abs difference 0.0000 (5 decimals),
trauma / hit-stop / flash lights equal. Pixels: 1.6 / 255 mean is the film grain floor (both add random grain); 28 of the 34 scenes stay at or under 2.0 on every frame.
Rerun: node game/scripts/bench/fx_ref.js <ib dir>  (GROUP= / ONLY=) ; tools/gd.sh shot res://scenes/bench/fx_bench.tscn -- --out=<gd dir>
--stage=<ib dir>/stage.json --ib=<ib dir> [--display-buffer] ; python3 game/scripts/bench/fx_proof.py <ib dir> <gd dir> <out>

## Known gaps / differences
- Gear drop pod and item (fps-gear, InkLook.family_material("gear")): ink outline thinner and the unlit feet lighter than Inkbolt
  (drops_gear sheet, 2.2-2.6 / 255). Same mesh (bbox equal), same recipe as assets.js; the cause is in the classic toon / gear path of InkLook.
- Damage numbers: same size, place, colours, pop and fade; glyph edges differ (Chrome vs Godot text rendering), 3-5 / 255 in the crop.
- Acid pool: outline, bands, halftone, fade equal; the bubbles sit in other cells (GLSL sin-hash precision, half-float instance seed).
- Shell casings (Boom.on_fire + init_casings) are ported but not benched (they need the viewmodel scene). Not seen side by side.
- Not benched either: the classic-look branch of Boom.impact (InkLook.on = false), the no-Boom fallbacks of status.js, Drops.on_kill,
  Boom.place_cans (the JS hash is emulated, values not compared), SkillFX pierce / ricochet (need AI raycast), try_cloak (the cloak
  picture itself is render / AI code), effects on a real map (decals lit by the light volume, decks via floor_at).
- The hit-stop request (blast closer than 3 + 3 S m, S >= 1.5) never fired in the bench scenes (all blasts were farther away): the
  code path is ported, the 20 % crawl during a hit-stop was not seen side by side.
- Sheets opened and read in their final state: explode_4, death_1, dmgnum, drops_gear, wdrops_1, status, skill_pool, skill_coat_chain,
  screen_hurt. Opened only in an earlier run (before the last capture fixes): explode_1, impact_look_a, impact_fx, tracers, words_1,
  canister, gems, muzzle_classes, wdrops_2, screen_low. The other 15 were judged from numbers.txt alone.
- Left to the game loop by design: wdrops.js roll / rollLauncher / melee / acquire / dropGun, the bag side of drops.js collect, HUD
  cards / toasts / prompts, canister damage (Boom.explode_hook; without it the blast effect alone plays after the same 0.06 s).
- InkFX.clear() also hides dead chunks / particles; Inkbolt leaves them frozen on screen until their slot is reused.
- three's polygonOffset is a 0.03 % pull toward the camera. Two blended effects on top of each other in linear mode: the upper one is
  computed against the opaque background (small error; none with display_buffer).
- Status bench: Inkbolt shows the hidden robots' blob shadows (drawn by ai.js), Godot has no robots: 2.6 / 255, not an effect difference.
- Exit prints "ObjectDB instances leaked" (static pools); harmless. Performance on the target Mac not measured.
- Fx.label(text) with a text that is not one of Inkbolt's 12 words falls back to a plain Label3D (no Inkbolt counterpart).

## Requests to other owners
- look: make InkLook._register public (fx materials use it for fog / display_buffer pushes) and expose the viewmodel light (InkLook._vm,
  read for the smoke light); check the gear family (pod outline / ramp, above); decide display_buffer (effects are right either way).
- game loop: set Fx.auto_update = false and drive the updates in the order above; fill FxEnv; set the hooks; call Boom.level_start,
  SkillFX.begin, Drops.init, WeaponDrops.init per level; camera adds Fx.shake_offsets(t).
- weapons: Boom.init_casings(vm_root); Boom.on_fire(ws, def) per shot; MuzzleFlash on the MUZZLE socket (tick(flash_t, cls, revolver, aim)).
- enemies: AI.VIS is in FxEnv.VIS (scripts/fx/data/fx_tables.json); robots' blob shadows go through InkFX.blob every frame.
