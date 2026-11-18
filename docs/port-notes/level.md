# PLAYABLE LEVEL notes (area: level)

The Farmlands map with Inkbolt's game running in it: the project's main scene
`res://scenes/levels/farmlands_level.tscn` (`scripts/levels/farmlands_level.gd`, class `FarmlandsLevel`). It is the port
of the parts of `src/game/game.js` that are the game itself, for one open map. Inkbolt's wave / zone / gate flow is not
used: the map's fight areas carry garrisons posted idle at their camps, and the level is won when every garrison is
cleared.

## Files (all owned by level)
| file | what |
| --- | --- |
| scripts/levels/farmlands_level.gd | FarmlandsLevel: boot, title, startLevel, playFrame, G.hurt, die, respawn, onKill, collectGem, addXp, applySkillStats, grantCleared, grantStarterShield, cycleMelee, updateLoot, hit-stop, pause / kit / results / fail, the shot runner |
| scenes/levels/farmlands_level.tscn | the main scene (one Node3D with the script) |
| scripts/game/level_world.gd | LevelWorld: the map as WeaponsEnv.world / FxEnv.world read it (ray -> {t, nx, ny, nz, box}, los, floor_at / floor_y, ground_at, query -> box dictionaries with kind / cls / noRay) over FarmlandsWorld.box_world + FarmLook.hit_class |
| scripts/game/loot_rules.gd | InkLootRules: drops.js collect + freeSpot (bag side) and wdrops.js roll / rollLauncher / rollTier / melee / acquire / take / promptFor / useTarget / tierOf / ownLevel / levelOf / lateBoost / dmgMul / rollOf / skinName / nameOf / dropGun |
| scripts/game/pickups.gd | InkPickups: game.js initPickups / G.spawnPickup / updatePickups / healthDirector (ammo boxes, health cans, PICKUP_* meshes on an InkLook actor material, outline capped at 2 cm, sun-shadow receiving) |
| scripts/game/late_tick.gd | a process_priority 100 node: the render-side half of playFrame runs after the player moved and the camera was placed |
| scripts/test/level_smoke.gd + scenes/test/level_smoke.tscn | headless smoke test (below) |

Edits outside: `scripts/weapons/weapon_system.gd` got five hooks (step_hook: called with STEP at the start of every
fixed step, AI.update runs there; kill_hook: the rest of game.js onKill; dmg_mul_hook: WD.dmgMul; external_hitstop +
frozen: the level counts G.hitstop down and the frame's simulation dt is 0 while it lasts, the pose keeps the raw dt;
gear.update / fov kick / shake decay / launchers.sync / pose use the raw dt). `project.godot`: main scene.
player.gd unchanged.

## Flow
boot: InkGameUI (loader shown) -> FarmlandsWorld.build -> player (sim_input until play; auto_respawn off; regen off:
Inkbolt has none of its own) -> FarmlandsWorld.begin_look on the player's camera post, make_environment(clear colour),
camera far -> LevelWorld -> InkFX.init (Boom, DmgNum), Drops.init, WeaponDrops.init, FxEnv / WeaponsEnv fields ->
EnemyAI + EnemyWorld.open(box_world, fight_areas) -> loot hooks, pickups, weapon hooks -> loader hides.
title (G.toTitle): the drop with five posed crawlers, menus.title (Continue when a save exists / New game / Settings).
startLevel: resetLevelState, Upgrade Bench effects, SkillFX.begin, grantCleared / grantStarterShield (player LV - 1
stands in for levels cleared), GunLevel.fill, the weapon state reads the profile's slot (weapons / launchers / gear),
loadout, applySkillStats(true), the gun saved in hand, Gear.startLevel, topUp, G.run (3 retries, 2.3 s intro hold),
garrisons via ai.spawn_garrison, HUD reset, intro banner, autosave. Campaign level = player level (as loot_manager.gd).
play frame (early, process_priority -100): hit-stop (max(weapon_system.hitstop, FxEnv.hitstop) counts down; the
player's physics and the weapons' simulation stand still), intro hold, B cycleMelee, F SkillFX.try_cloak, E take.
fixed step (inside weapon_system's 60 Hz loop): AI.update with the game.js actx (player, activeZone = the fight area
the player is in, hurt = G.hurt port, shake = player.add_trauma, onKill = weapon_system.on_kill -> kill_hook), then
throwables / launchers / projectiles; frag cans are kept on the terrain (throwables.js bounces off y = 0).
late frame: Status.update, regen rules, SkillFX.update, death sequence (3 s elim, then respawn), weapon shake and
effect trauma into the player's camera, Sfx.set_listener, FarmlandsWorld.update, AI.sync / corpses, SkillFX.sync_mesh,
pickups, Drops.update, WeaponDrops.update, updateLoot (E prompt via HUD.use, peek cards 'gear' / 'drop', peek_track),
InkFX.update with the gem magnet and collectGem, skillhud (cloak badge + InkLook.set_cloak), viewmodel hidden when dead
or fully scoped, the HUD feed (health, ammo, weapon with WD name / level, stamina, radar every 0.1 s with robots and
pickups / drops / guns / crates, kit, slots, score + pips (camps cleared of 7), gems, crosshair spread, scope).
death: die() -> elim card, run.deaths / retries; respawn at the drop or the last cleared camp the player stood in,
2 s protection, guns refilled, shield full; the robots of the area he died in go back to their posts, idle, full health
(killed ones stay dead). Retries < 0: the fail screen (Retry restarts the level).
end: every post done (wrecked or rogue) -> bankLevel (clear + no-death gems, clear XP, stats) -> results.
Restart / quit reload the scene (`FarmlandsLevel.skip_title` skips the title on a restart).

## Run it
    tools/gd.sh run res://scenes/test/level_smoke.tscn                     # headless, ~30 s, 24 checks
    flock /tmp/inkshot-render.lock tools/gd.sh shot res://scenes/levels/farmlands_level.tscn -- \
        --shot=drop,village,factory,fight,firing,explosion,loot,fieldkit,pause,perf,perf_village --out=<dir>
Shot presets use a levelled demo profile (not saved), no damage to the player, and stage each moment (fight: a
gunner and a soldier awake at 7.5 - 8.5 m on flat open ground; firing: 4 rounds of the AR-22 into the soldier;
explosion: Projectiles.explode R 3 'bomber' 12 m ahead, frame 9 as reference/shots/vfx/explosion-f9; loot: an epic
shield pod and a purple Buzzsaw, then the gun's peek card from within reach; perf: 10 robots awake round the player).

## Known gaps (honest list)
1. Canisters: the Farmlands map places none (Boom.level_start gets no cans); Boom.explode_hook is wired to
   Projectiles.explode so canister damage works if the map adds them.
2. The field kit's Drop / Drop gun actions only play the sound (ui gap; InkLootRules.drop_gun exists, nothing calls it).
3. Launcher damage: launchers.gd asks WeaponDrops.dmg_mul / roll_launcher by class name; those wdrops.js rules live in
   InkLootRules, so rockets fly without the tier x level multiplier (guns and melee have it through dmg_mul_hook).
   Launchers drop from campaign level 14 only.
4. Health director: Inkbolt also checks the flow field for reachability; here only is_open round the spot.
5. freeSpot: Inkbolt's box heights are from the floor at y = 0; here they are measured from the terrain under the spot.
6. Title: weapon_system writes the camera's yaw every frame, so the title's mouse sway acts on pitch only.
7. Settings: video / gameplay values other than sfx, shake, head bob, reduce flash are stored but not applied.
8. Headless runs print `Parameter "t" is null` (texture_2d_get) once per item card: the HUD's item pictures need a
   rendering device; not seen in rendered runs.
9. Performance measured on software rendering only (numbers in the final report of this stage).
