# ENEMIES port notes (area: enemies)

Port of Inkbolt `src/game/ai.js`, `troops.js`, `trooperrig.js`, `jets.js` (+ `status.js` / `hpbars.js` through the fx
and enemies files) to Godot 4.4.1. The JS is the spec; every type the runtime spawns is ported:
crawler gunner bomber drone soldier mech grenadier rocketeer blader hawk jet.

## Files
- `game/scripts/enemies/ai.gd` (EnemyAI = IB.AI): pools (40 per type), parts posed with the ai.js matrix stack and drawn as
  RenderingServer instances (InstancedMesh per part in Inkbolt), the state machine, hitscan, corpses, spawn cans,
  tokens, overwhelm control, rogues, flyers, `spawn_garrison` (open-world addition)
- `robot.gd` (EnemyRobot: the robot record), `troops.gd` (Soldier family, Blade Bot, Hawk, enemy grenades, smears),
  `jets.gd` (Jet Trooper + enemy rockets, lock rings / beams), `trooperrig.gd` (skinned troopers: a re-implementation of
  three.js r128's AnimationMixer, see below), `hpbars.gd`, `enemy_hit_proxy.gd` (Area3D hit zones on layer 8)
- `enemy_world.gd` (EnemyWorld: the one adapter to the map): `flat()`, `from_zone_world()`, `open()` (new, open world)
- `enemy_env.gd` (EnemyEnv: the one adapter to effects / sound / projectiles / drops / random numbers; `shadowed()`)
- `enemy.gd` is the OLD placeholder enemy (not used by the port; delete when the level no longer references it)
- Tests: `game/scripts/test/enemies_tests.gd` (`scenes/test/enemies_tests.tscn`), numeric compare + pictures:
  `game/scripts/bench/enemies_bench.gd` (`scenes/test/enemies_compare.tscn` headless, `scenes/bench/enemies_bench.tscn`
  pictures), reference capture `game/scripts/bench/enemies_ref.js`, proof sheets `game/scripts/bench/enemies_proof.py`
- Scratch helpers: `tools/scratch/enemies/` (dbg_*.gd: the probes used for the findings below)

## Running
    tools/gd.sh run res://scenes/test/enemies_tests.tscn                       # 400 checks
    tools/gd.sh run res://scenes/test/enemies_farmlands.tscn                   # the real Farmlands map, 123 checks
    cd /home/user/inkbolt_/Source && flock /tmp/inkshot-render.lock node /home/user/Inkshot/game/scripts/bench/enemies_ref.js <out>
        # TYPES=a,b  SHOTS=0 (numbers only). ~7 min here (boot 30 s). Writes <out>/enemies_ref.json (14 MB) + frames/*.png
    tools/gd.sh run res://scenes/test/enemies_compare.tscn -- --ref=<out>/enemies_ref.json [--only=x --verbose=1 --trace=1]
    flock /tmp/inkshot-render.lock tools/gd.sh shot res://scenes/bench/enemies_bench.tscn -- --ref=<json> --out=<dir> --turnaround=1
    python3 game/scripts/bench/enemies_proof.py <ref out> <godot out> <proof dir>
  The reference JSON is not in the repo (14 MB); regenerate it with the line above.

## Proof
Numbers (the running Inkbolt vs the port, same seeded Math.random, same scripted player, stub world):
`enemies_bench: 49 runs, 154761 checks, 0 failed`. Per run: AI state + act every frame, position / yaw / velocity and
~45 animation values every frame (max error 1e-12 or better; rocketeer 1.8e-4 in one pose run), the instance matrix of
every drawn part every 3rd frame (max 8e-5), corpse matrices (2e-7), events (hurt / fire / explode / kill: same frames,
values within 1e-3), the variant rolled at spawn, the hit volumes, and for the four trooper types the world positions of
12 rig bones (hips, spine, head, hands, forearms, shins, feet, muzzle): live 0.6 to 2.1 cm, dying 2.5 cm (see gaps).
Pictures: see "Pictures" at the end of this file.

## What was fixed in this stage (all found with the numeric compare)
1. Tests (JS proves the test wrong, the port right):
   - jet spawn: from the frame after landing the Jet Trooper drifts on its figure-8 (jets.js tickJet r.f8); the landing
     spot is now checked on the landing frame.
   - senses: a fresh slot's wander goal is (0, 0) (ai.js newRobot wx/wz), so an idle robot walked to the player and
     turned to face him; the goal is now parked on the robot so only the sight cone is tested.
   - muzzle: compared with the robot's position when it fired (flyers had moved 2 m by the end of the burst).
   - core hits: ai.js calls a hit 'core' only when the core sphere is reached within 0.12 m of the capsule. The
     Crawler's core (on the axis) is reached from above; the Blade Bot's sits 0.32 m inside its capsule on the axis, so
     no ray can ever report 'core' for it in Inkbolt either: the test now expects 'body' there.
2. Trooper rig (port wrong):
   - Skeleton3D global poses are refreshed once per frame: reading muzzle / hand positions right after
     set_bone_pose_rotation returned stale poses. The rig now works out the bone chains itself (`_gp`).
   - Godot's importer drops tracks that never change (DEF-spine.001 in every clip, `remove_immutable_tracks`); three.js
     keeps them. Without the track the spine twist piled up frame after frame. Dropped DEF- bones are now bound as rest
     tracks, rewritten every frame.
   - three.js PropertyMixer.apply writes a bone only when its mixed value changed since the last frame (float64 compare).
     Once the aim weights converge (about 4 s into a steady fight) the static aim poses stop changing, the upper-body
     bones are no longer written and the spine twist / recoil turn compounds: the chest of an Inkbolt trooper keeps
     turning while it strafes. The mixer is now float64 with three's slerpFlat line for line and the same skip; with it
     every trooper run matches (before: up to 1 m off from frame 243 on).
3. Bench (capture artefacts, port right): the trooper colourway and the wheel roll are kept by a pooled slot from its
   earlier life; three.js draws Math.random() for the UUID of every object it makes (the first rig of a type: 337
   numbers), which shifted every later random number. enemies_ref.js now records the count (`rn`, `rn0`, `tv0`) and the
   bench draws the same count. The stub world never hits a ray (rockets burst on the floor test only): `EnemyWorld.stub`.
4. Port: a garrison slot kept a stale `seesPlayer` (woke at once); separation loop over live robots only.

## Open world (Farmlands): EnemyWorld.open
    var W := EnemyWorld.open(box_world, areas, {pad = 0.0, margin = 24.0, threaded = true})
    ai.set_world(W)
- `box_world`: the map's ZoneBoxWorld (terrains[] heightfields + obstacle boxes; walkable boxes = `walk[id] = 1`).
- `areas`: `[{name, ox, oz, w, h}, ...]` rectangles in metres (north-west corner + size). One zone per area, each with
  its own ZoneNav (zones.js buildNavLayered over the terrain, 0.5 m cells) and Inkbolt's own flow field. `pad` grows
  every grid by that many metres (chases near an area's edge keep pathing).
- `W.zone_at(x, z)`: the area containing the point, else the nearest within `margin` m, else -1. When the update ctx has
  no `activeZone`, EnemyAI.update uses `zone_at(player)` (ai.js: only the active zone gets a flow field and nav).
- No ceiling (flyers stay under boxes overhead: fly_ceil), no spawn cans, flyers are kept inside their area (ai.js).
- Flow field: the BFS runs on a WorkerThreadPool task into a second ZoneNav that shares the grid, swapped in when done
  (at most one field in flight per area). Measured here (4 shared cores, other agents rendering): a 120 x 120 m area =
  230,400 layered nodes, build 300 to 550 ms once at open(), BFS 20 to 46 ms on the worker; main-thread cost per tick
  median 0.003 ms, p90 0.02 to 0.03 ms. `threaded = false` runs it inline (then the BFS cost is on the main thread).
  `W.flow_ms` / `flow_bfs_ms` hold the last costs. Call `W.close()` before dropping the world (joins the worker).
- `W.renav(i)`: rebuild an area after its boxes changed. `W.ground_at(x, z)`: terrain height.
- Tested headless (enemies_tests "open world"): bumpy 240 x 160 m heightfield, four houses, a canopy, a walkable deck,
  two areas: zone_at, floor_at on terrain and deck, flow field round a house, garrisons idle for 10 s inside their
  leash, never below the terrain or inside a house, the drone under the canopy stays under it, the hawk hovers at its
  height over the terrain, wake by sight / hearing / damage, a crawler paths round a house over the bumps and bites,
  20 awake robots of all 11 types.

## Spawn API for the integrator (Farmlands: tested on the real map, see below)
    var ai := EnemyAI.new(); add_child(ai)                    # builds all pools (11 types x 40)
    var W := EnemyWorld.open(fw.box_world, fw.fight_areas, {pad = 8.0}); ai.set_world(W); ai.set_level(L)
    ai.prewarm(18)                                            # trooper rigs + kit materials ahead (~80 ms at load)
    for g in fw.garrisons: ai.spawn_garrison(g.type, g.x, g.z, g.yaw, g.area)
    # ... and W.close() when the level goes away
    var r := ai.spawn_garrison(type, x, z, yaw, area := -2, opts := {})
        # stands it idle on the floor at (x, z) (opts.y: a deck / roof top to stand on), facing yaw, in fight area
        # `area` (-2: the one containing the spot). opts: state ("idle" | "alert"), leash (m, default 5: idle wander
        # goals stay within it of the post; 0 = ai.js' unbounded idle walk), dmgScale. null when the type's 40 slots are used.
    # fixed 60 Hz step:
    ai.update(1.0 / 60.0, {player = {x, y, z, vx, vz, alive}, hurt = func(src, dmg), shake = func(trauma), onKill = func(robot)})
        # player.knockX / knockZ come back added to the dictionary (rifle butt, blade cuts): apply and clear them
    # every rendered frame: ai.sync(delta); ai.update_corpses(delta)
Wiring:
- Hearing: call `ai.hear(x, z, radius)` for every player shot / blast (Inkbolt: weapons and explosions call AI.hear).
- Player hits: physics rays on layer 8 find Area3D hit zones (meta `target` = proxy in group "enemies", `part` =
  body / core / head); `target.take_hit({damage, part, kx, kz, stagger})` reaches `ai.damage(r, dmg, opts, on_kill)`.
  Or hitscan directly: `ai.raycast(ox, oy, oz, dx, dy, dz, max_t, skip)` -> {robot, t, zone}.
- Robot bolts, blasts, rockets: set `EnemyEnv.projectiles` to the game's InkProjectiles node (fire / explode).
- Kills: `onKill(robot)` in the ctx (or the `robot_died(r, paid)` signal); weapon drops go through
  `EnemyEnv.weapon_drops_roll / melee` (IB.WeaponDrops); `ai.robot_spawned(r)` fires on every spawn.
- Effects (InkFX / Boom / InkStatus) and sounds (Sfx, call sites of audio.md) are called through EnemyEnv when those
  classes exist; set `EnemyEnv.mute = false` (default) in the game.
- Materials: robots, troopers, launchers and enemy rockets use InkLook actor materials moved onto ZoneLook's shadow
  receiving variant (`EnemyEnv.shadowed`, `EnemyEnv.actor_shadows`); u_sh_on = 0 on maps without a shadow map.
- Level look: robot materials are registered with InkLook, so `InkLook.begin_level` / ZoneLook uniforms reach them.

## Farmlands check (real map, headless)
    tools/gd.sh run res://scenes/test/enemies_farmlands.tscn          # game/scripts/test/enemies_farmlands.gd
Builds FarmlandsWorld (no physics), EnemyWorld.open(box_world, 7 fight areas, pad 8 m), prewarms, mans all 39 posts
with spawn_garrison, then the player stands at the drop and walks into each area in turn (8 s + 7 x 20 s). Result:
123 checks, 0 failed: every post manned in its own area and clear of boxes; garrisons idle while the player is away;
in every area they wake and close in (e.g. village 7 of 7 awake, 6 closer by 2 m+); nobody under the ground by more than
0.2 m (feet trail the floor by a few cm uphill: ai.js gy easing), ground robots on the floor unless falling, flyers
under anything overhead; robots inside a solid box in under 0.1 % of robot-frames (two crawlers, at walls 977 / piece 37
and 160 / piece 8 whose tops sit less than 0.3 m above the slope on one side: ai.js steps over such boxes). Nav grids for
the 7 areas: 1.4 to 1.5 s at open(); flow-field BFS 10 to 50 ms on the worker. AI update + sync with 39 robots posted
(17 troopers): 8.0 ms per frame average, 24 ms worst here (headless, draw off, shared 4-core box).

## Performance (this machine, headless, draw off; Apple A18 Pro will be faster)
- 20 awake robots, all 11 types, open world: update 1.7 ms + sync 4.9 ms per frame; 20 crawlers 1.3 + 1.1 ms;
  20 soldiers 2.1 + 8.9 ms (the trooper rig's GDScript mixer: about 0.45 ms per trooper per frame). Rigid robots draw
  one RenderingServer instance per part (no nodes); troopers are pooled skinned rigs (Inkbolt: one clone per live soldier).

## Remaining gaps (honest list)
1. Trooper bones: live 0.6 to 2.1 cm, death clip up to 2.5 cm off Inkbolt. Cause: fps-troopers.glb.import resamples
   the clips at `animation/fps=30` (three.js plays the file's keys). Request to the look owner: animation/fps=60 (or
   higher) and remove_immutable_tracks=false on fps-troopers.glb, then re-run the compare (the bench threshold is 3 cm).
2. Trooper sync cost (above): could move to AnimationMixer in C++, but that would lose the three.js mixer behaviour
   that the troopers' look depends on (item 2c above); not done.
3. Open world flow fields are up to one BFS (1 to 3 frames) old when threaded; nav grid build is synchronous at open()
   (0.3 to 0.55 s per 120 x 120 m area here), ZoneBoxWorld.query is not thread safe so it cannot move to a thread.
4. Garrison leash and spawn_garrison are additions (Inkbolt has no garrisons); everything else follows ai.js.
5. Rendering with the map's sun shadow on robots is wired (shadow variant) but the side-by-sides below are on the
   mountains test map; Farmlands has not been seen with enemies on screen yet (headless check only).
8. Trooper motion strips: from the second frame on, Inkbolt's own pictures show the trooper away from the point its
   camera tracks (its camera is aimed at r.x / r.z; the drawn rig is up to ~1.5 m off, closer to the camera), while the
   port draws it on that point; the first frame of each strip and every rigid robot agree. The numbers of the same runs
   (bones, muzzle, events) agree, so this looks like a drawing artefact of the reference capture's second pass (the
   rig reused after AI.clear), not a difference in behaviour; not resolved.
9. The bench mutes effects: the blob contact shadow (FX.blob, called every frame through EnemyEnv.blob in the game),
   muzzle flashes and puffs are not in the Godot pictures (they are in the library shots).
10. The library turnaround of a trooper shows a pooled rig already blended into its low-ready pose and a random
   colourway: the Godot turnaround is rendered with `--warm=150 --tv=soldier:2,grenadier:2,rocketeer:1,mech:0` to match.
6. enemies_tests' flat-arena flow field (EnemyWorld.flat, unthreaded) costs ~40 ms per BFS on this box every 0.25 s:
   tests only; the game uses open() (threaded) or from_zone_world().
7. The old `enemy.gd` placeholder still exists; the level must switch to EnemyAI.

## Pictures (left / top Inkbolt, right / bottom Inkshot; all opened and checked)
Kept in the repo: `docs/port-notes/proof/enemies-*.jpg`
- enemies-gunner-strip.jpg, enemies-jet-strip.jpg, enemies-crawler-strip.jpg, enemies-blader-kusari-strip.jpg: live AI,
  same seed, same frames, same camera as the running Inkbolt (keep / windup / attack / recover / stagger / death):
  pose, lid, gun, wheels, rotors, flames, pods, chain, flash tell and the ink corpse agree frame for frame.
- enemies-soldier-turnaround.jpg, enemies-mech-turnaround.jpg, enemies-drone-turnaround.jpg: the library's 2.8 m
  turnaround over the same three views (kit colours, helmet, rig pose agree; the blob shadow is muted in the bench).
All 36 sheets (every type: strips, front / 34 portraits, turnarounds) are made by enemies_proof.py from a bench run.
Commands used (local, under the render lock; the AWS farm was not used: access was not permitted in this session):
    flock /tmp/inkshot-render.lock tools/gd.sh shot res://scenes/bench/enemies_bench.tscn -- --ref=<ref>/enemies_ref.json --out=<gd> --turnaround=1
    ... --turnaround-only=1 --warm=150 --tv=soldier:2,grenadier:2,rocketeer:1,mech:0      (trooper turnarounds)
    python3 game/scripts/bench/enemies_proof.py <ref> <gd> <proof>
