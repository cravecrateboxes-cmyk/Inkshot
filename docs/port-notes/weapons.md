# GUN HANDLING notes (area: weapons)

Port of Inkbolt's first-person weapons to Godot 4.4.1: weapons.js, launchers.js, throwables.js, projectiles.js, gear.js and
the parts of game.js that drive them (shoot, meleeHit, doShove, throwFrag, camera recoil, aim zoom, the frame order).

## Files (game/)
- scripts/weapons/weapons.gd        class InkWeapons (Node3D = Inkbolt's W.vmRoot). ALL of weapons.js: VM_TUNE / VM_CLASS, the arms rig
                                    and gun models, the clip mixer (play / anim_tick / mixer_update / evaluate), state (create, give,
                                    set_loadout, equip, reload, melee_start, throw_start, update, _fire, shove, spread, tier_mods),
                                    pose() = pose_step() + pose_place(), the muzzle flash meshes.
- scripts/weapons/weapon_system.gd  the player's weapons node (game.js glue + the old API the HUD / loot / cards use).
- scripts/weapons/launchers.gd      class InkLaunchers (Hothead, Murmur, Torpedo, locks, salvo, blasts, crates, director).
- scripts/weapons/throwables.gd     class InkThrowables (frag can flight, bounce, fuse, ring).
- scripts/weapons/projectiles.gd    class InkProjectiles (robot bolts, queued blasts, helpers seg_seg_dist2 / seg_hits_capsule / blast_damage).
- scripts/weapons/gear.gd           class InkGear (attachment mounts + meshes on the guns, scope eye point / ADS relief, stats refresh,
                                    shield absorb, Nova, Overcharge, on_hit, Arc / Boom / Void cans, scope-view blend ws.hidden / ws.scopeK).
- scripts/weapons/weapons_env.gd    class WeaponsEnv: the ONE adapter (effects by class name, map, robots, hit contract).
- scripts/weapons/viewmodel.gd      thin `extends InkWeapons` (keeps the node's old script path).
- scripts/weapons/tools/build_clips.gd + scripts/weapons/data/weapon_clips.res   the arm clips with their ORIGINAL glTF keys (see below).
- shaders/weapons/{flash,unlit,ring,ink_sphere}.gdshader   unlit display-colour shaders (flash layers, glows, fuse ring, bolt sphere).
- scripts/bench/weapons_bench.gd + scenes/bench/weapons_bench.tscn ; scripts/test/weapons_tests.gd + scenes/test/weapons_tests.tscn ;
  scripts/test/weapons_ref/*.json (reference dumps from the running Inkbolt page) ; scripts/test/combat_tests.gd (unchanged, passes).
- scripts/player/player.gd: viewmodel view through InkLook.setup_viewmodel_view (own world, 58 deg), InkPost on both cameras (not in
  headless), aim zoom applied at once (cam meta "ads_zoom"), look sensitivity x cam meta "fov_mul"; the old vm.pose() call is gone.

## Naming
snake_case of the JS names, same argument order: W.equip(s, id, instant) -> vm.equip(s, id, instant); the weapon state `s` (Inkbolt G.ws) is a
Dictionary with the JS field names (s.recoilP, s.kickZ, s.aim, s.state, s.cur, s.guns[id] = {id, def, mag, reserve}, s.vm = motion springs).
JS property getters on g.reserve (shared pools) are InkWeapons.get_reserve(s, g) / set_reserve(s, g, v).
weapon_system.ws is that state; weapon_system.vm is the InkWeapons node.

## The important finding: arm clips must be sampled from the raw glTF tracks
Godot's scene importer re-bakes every animation track to linear keys at 30 fps and runs its optimizer. 1607 of the 5614 tracks of
fps-weapons.glb are glTF STEP tracks; baked to ramps they put the arms up to 6 mm / 0.03 rad off between keys (all Fire clips).
tools/build_clips.gd reads the GLB itself and writes weapon_clips.res (149 clips, 109,398 keys, STEP -> INTERPOLATION_NEAREST).
InkWeapons blends them itself exactly as three.js does (PropertyMixer: lerp / slerp by weight / cumulative weight, rest pose for the
remainder), because W.play keeps its own weights (twin actions, interrupted fades), which AnimationPlayer / AnimationTree cannot express.
RE-RUN  tools/gd.sh run --script res://scripts/weapons/tools/build_clips.gd  whenever fps-weapons.glb changes.

## Reference + proof
- Capture script: <scratchpad>/weapons/ref.js (PART=shots,nums,gear). Frames on a flat background with a JSON state dump each
  (<scratchpad>/weapons/ref/*.png + *.json), numeric dumps nums.json (page-side sims at exactly 1/60 s, seeded Math.random), gear.json.
  Trap: three.js draws uuids from Math.random; a re-seeded page gives two cloned clips the same uuid (the "twin" Fire action of one gun
  then IS another gun's). ref.js clones every twin before seeding. Trap 2: tools/ref/lib.js uses window.__q as its frame queue.
- Bench: tools/gd.sh shot res://scenes/bench/weapons_bench.tscn -- --ref <scratchpad>/weapons/ref --out <scratchpad>/weapons/gd [--shots a,b]
- Compare: python3 <scratchpad>/weapons/cmp.py ref gd proof  (mean abs difference per pair, viewmodel-only mean, silhouette IoU);
  python3 <scratchpad>/weapons/sheets.py (contact sheets). Results: <scratchpad>/weapons/proof/_report.txt, *.jpg.
- Headless: tools/gd.sh run res://scenes/test/weapons_tests.tscn   (100,474 checks; --only frozen,nums,proj,gear)

## Interfaces for other areas
- Hit contract (kept): Area3D hitboxes on physics layer 8, meta "target" / "part"; target.take_hit(info). info now carries
  damage, weapon, cls, part, zone, crit, point, normal, dist, source, element, splash, kx, kz (knockback m/s), stagger, kind
  ('hit' | 'core' | 'crit' | 'shock'), def. weapon_system.hit_landed(info) adds killed.
- WeaponsEnv.ai / FxEnv.ai (IB.AI port): robots(), VIS, damage(r, dmg, opts, on_kill), raycast(ox, oy, oz, dx, dy, dz, max, skip) ->
  {robot, t, zone}, hear(x, z, r), pull_to(r, x, z) (Void can). Without it: group "enemies" + physics rays (today's enemy.gd).
- WeaponsEnv.world / FxEnv.world (ZoneWorld): ray, los, floor_at, query(x0, z0, x1, z1) -> boxes {x0, y0, z0, x1, y1, z1, kind, door, noRay}.
  Without it: Godot physics layer 1 (no box list: frag cans then only bounce off the ground plane y = 0 and robots).
- Effects are called by class name at run time (InkFX, Boom, InkStatus, SkillFX, WeaponDrops, Doors, FxEnv); missing = skipped.
  Boom.on_fire(ws, def) gets ws["eject"] (EJECT socket in viewmodel-camera space) and ws["vm_visible"].
- HUD: weapon_system.ws for ammo / state / aim; ws["scopeK"] 0..1 = Inkbolt's LootHUD.scope(k) (comic scope view), ws["hidden"];
  InkGear.hud (shield(st), shield_hit, shield_event, perk, scope, tick, reset) and WeaponsEnv.hud (hit(kind), toast(text, s, kind)).
- Robots firing: weapon_system.projectiles.fire(x, y, z, dx, dy, dz, speed, dmg, src, vs) ; .explode(x, y, z, R, D, Dr, src).
- Save data the weapons read: weapon_system.slot {upgrades, rockets, arsenal, melee, meleeSel, gunTier, gunRoll}.

## Results
- Headless (scenes/test/weapons_tests.tscn): 100,474 checks, 0 failed. Worst deviations from the page: arm bones 2 um / 0.001 rad over
  91 frames, root transform < 1e-6, every per-frame value of the tap / hold / reload / swap / aim / throw / melee / motion / slide / shove
  runs within 3e-5 (all 17 guns, 4 melee weapons), sounds (name, frame, pitch, gain) identical, frag can / bolt / rocket / salvo flight
  within 2e-5 .. 2e-4, attachment mounts exact.
- Pictures (<scratchpad>/weapons/proof/_report.txt): 97 frames mean abs difference 0.45 / 255 over the frame, 1.54 / 255 inside the
  viewmodel, silhouette IoU 0.994. 3 more frames (needle-idle-ads, gear-needle-ads, gear-rivet-ads) differ: see gap 1.
- combat_tests, movement_tests, operation_tests, ui/loot_flow_test: all pass with the new weapon system.

## Known gaps / differences
1. The comic scope view (ui LootHUD.scope) is not drawn: scoped guns at full aim hide the viewmodel as in Inkbolt (ws.hidden) and
   publish ws.scopeK, but nothing draws the scope. Owner: HUD.
2. Shell casings, muzzle smoke and the muzzle light come from Boom.on_fire (fx area). The call is wired; the bench does not start Boom,
   so the fire proof frames have no casing (the one visible difference in them).
3. HELD_Shell (the shell in the hand while loading the Scrapper): face shading differs slightly from Inkbolt (look area;
   see proof/scrapper-reload45-held.jpg).
4. The Godot player is not a port of player.js: it has no sprint / stamina. The Sprint arm clip, sprint bob, sprint dips and the sprint
   FOV widen only run if the player node exposes `sprinting` (and `stamina`, `stamina_max` for winded swings). The bob phase is
   computed here as player.js does (distance x 1.15) unless the player exposes `bob_t`.
5. Without a ZoneWorld the map queries fall back to Godot physics: rays / line of sight work, but there is no box list, so frag cans
   bounce only off y = 0 and robots, and canisters / doors / gates are never hit.
6. Robot-side fields the weapons read (state names, rogue, seesPlayer, yaw, slow, pull) need the AI port; today's enemy.gd nodes work
   through take_hit only (no stagger / knockback / slow / pull reaction on their side).
7. Not compared against Inkbolt in a side-by-side (ported from the source, flight verified numerically only): rocket mesh + exhaust
   glow, Hothead element canister glow, frag can in the world + fuse ring, bolt spheres, the fallback blast lobes, rocket crates,
   Murmur lock brackets (drawn with a Control: the CSS drop shadow is one offset ink pass, the font is Barlow Condensed 600, not 700).
8. Until InkFX is initialised in a scene, tracers / wall impacts go to the old Fx autoload.
9. scripts/fx/muzzle_flash.gd (fx area) is a second port of W.flash; the one in weapons.gd is the one used and compared.
10. cancannon and popflash have no model and no runtime in Inkbolt's current build (W.playable is false, throwables.js only flies the
    frag can): they are not usable here either. 17 guns + 4 melee weapons + the frag can work.
11. Not ported from game.js: cycleMelee (B: next melee weapon), touch aim assist, the hit-stop freeze itself (the value is published
    through FxEnv.set_hitstop), screen shake from G.shake (value kept in weapon_system.shake).
12. InkLook.update_viewmodel (the light link from the light grid) is not fed by the weapons; `portrait` is always false.
13. Speed on the A18 target was not measured. The state is Dictionaries as in the JS; one frame samples up to 46 tracks per clip on screen.
14. BOLT's cannon (override_def) is Inkshot's own, not Inkbolt's: a plain hitscan through shoot().

## Requests
- look: InkLook.skin_weapon() re-materials and shows EVERY MeshInstance3D child of the gun; attachments therefore hang under a "GEAR"
  Node3D. HELD_Shell shading (gap 3).
- HUD: scope view from ws.scopeK; the Murmur lock brackets live in launchers.gd (LockMark) and could move to the HUD.
- fx: Boom.init_casings(vm camera) is called by weapon_system.setup; drop or keep MuzzleFlash (gap 9).
- enemies: FxEnv.ai with robots(), VIS, damage(), raycast(), hear(), pull_to(); keep take_hit(info).
- player: expose sprinting / stamina / stamina_max (/ bob_t); cam metas "ads_zoom" and "fov_mul" are written by the weapons.
