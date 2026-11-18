# audio: handoff notes (Inkbolt IB.Audio -> Godot Sfx)

## What Inkbolt's audio is
- ONE file owns all audio: Source/src/game/audio.js (IB.Audio). The only other code that makes sound buffers is the
  synth() block at the top of Source/src/game/gear.js, which adds 10 gear sounds to IB.Audio.bufs when audio starts.
  Nothing else in src/ touches AudioContext (grep over the whole tree; boom.js, weapons.js, ui/* only CALL IB.Audio.play).
- No music. No ambience. No loops. 48 one-shot buffers, synthesised from noise + sine / square tones at page load.
- Playback (A.play): per-voice gain -> StereoPanner -> master gain 0.8 -> DynamicsCompressor -> output. 24 voices max.
- The only audio setting in the menus is one switch: Settings > Audio > "Sound effects" (settings.sfx, default true).
  No volume sliders, no music volume.

## Files (all mine)
- game/assets/audio/<name>.wav x48: 44.1 kHz 16-bit mono PCM, imported uncompressed (compress/mode=0 in each .wav.import; the
  Godot default is QOA, which is lossy). game/assets/audio/manifest.json: samples / duration / peak / rms per sound.
- game/scripts/audio/sfx.gd: class_name Sfx. Static API + the node that does the work.
- tools/audio/render_inkbolt_sfx.js: bakes the WAVs (and renders reference mixes) by running Inkbolt's own audio.js + gear.js
  in headless Chromium. tools/audio/inkbolt_call_sites.json: the table below as data (the test reads it).
  tools/audio/make_mix_scenario.py, compare_mix.py, check_mix.sh: the Inkbolt-vs-Godot mixer check.
- game/scenes/test/audio_tests.tscn (+ scripts/test/audio_tests.gd): headless test, 421 checks.
  game/scenes/test/audio_mix_capture.tscn (+ .gd): plays a scenario through Sfx and records the Master bus.

## How to call it (same names and arguments as IB.Audio)
    Sfx.play("pip")                                         # IB.Audio.play('pip')
    Sfx.play("crunch", {"pos": robot.global_position})      # IB.Audio.play('crunch', { pos: r })
    Sfx.play("boom", {"pos": Vector3(x, 0, z), "gain": 0.55, "pitch": 1.4})
    Sfx.at("bolt", pos, 0.8)                                # the sfx(name, at, gain, pitch) / play(name, r, gain) wrappers
    Sfx.gem()                                               # IB.Audio.gem(performance.now() / 1000)
    Sfx.fire(weapon_id, cls, InkGunSkins.feel(tier))        # weapons.js fire(): FIRE_SND + rarity feel + ring
    Sfx.play_later(i * 0.04, "lock", {"gain": 0.6})         # setTimeout(...)
    Sfx.set_listener(player_x, player_z, player_yaw)        # A.listener, EVERY play frame (game.js:1380)
    Sfx.set_enabled(settings.sfx)                           # A.setEnabled
- Sound names are Inkbolt's, case-sensitive: "magIn", "boltHit", "uiBack", "shieldBreak" ...
- opts keys: "pitch" (playback rate; 0 or missing = 1), "gain" (missing = 1), "pos" (Vector3, Vector2 as (x, z), Node3D,
  Dictionary {x, z}, or any object with x and z). A sound with "pos" is attenuated to 0 at 40 m (XZ distance only, height is
  ignored, exactly like Inkbolt) and panned; without "pos" it is centred at full gain (player / UI sounds).
- Static functions, no autoload needed: the node is made on first use and parked under the tree root, process_mode ALWAYS
  (UI sounds work while paused; Inkbolt's sounds are not paused or slowed by hit-stop either).
- LISTENER: call Sfx.set_listener(p.x, p.z, p.yaw) every frame from the game loop with the PLAYER's position and yaw
  (Inkbolt uses the player, not the camera, so recoil and shake do not move the stereo image). Until someone does, Sfx falls
  back to the viewport's current Camera3D (position + yaw) so positional sounds already work; that fallback is not in Inkbolt.
  yaw convention is three.js = Godot: right vector = (cos yaw, 0, -sin yaw).
- An unknown sound name plays nothing and prints one warning per name in debug builds (Inkbolt ignores it silently).
- Extras that are NOT in Inkbolt (harmless defaults): Sfx.set_volume(0..1) (default 1), Sfx.stop_all(), Sfx.voice_count().

## For the orchestrator
- Do NOT register an autoload named "Sfx": the script has class_name Sfx, and Godot refuses a class and an autoload with the
  same name. No autoload is needed. If you want it to exist from boot (so the first sound has no load hitch), either call
  Sfx.init() from Boot, or add the script as an autoload under another name (e.g. SfxNode="*res://scripts/audio/sfx.gd");
  the node then registers itself as the one the static functions use.
- Settings: wire the "Sound effects" switch to Sfx.set_enabled(bool) (on load and on change).
- No project.godot change is required. Buses are created at runtime: SfxV0..23 (panner each) -> SfxMaster (0.8) -> SfxComp
  (compressor) -> Master. If someone adds a default_bus_layout.tres later, nothing clashes (looked up by name).
- Do not change the .wav.import files back to QOA / do not let the editor "reimport with defaults".

## Rules of IB.Audio.play that Sfx reproduces (audio.js:91-118)
- returns silently if audio is off or the name is unknown.
- gain = opts.gain (default 1); pitch = opts.pitch || 1 (playbackRate, so pitch also changes the length).
- if opts.pos AND a listener: d = XZ distance; gain *= max(0, 1 - d / 40); if gain <= 0.01 the sound is not played at all;
  pan = clamp(dot(dir, right), -1, 1) if d > 0.5 else 0. Pan and gain are fixed at start (a sound does not follow its source).
- 24 voices. When full, the voice with the LOWEST gain is stopped (the oldest of equal gains), then the new one starts.
- NO rate limiting inside IB.Audio. The only throttles are at the call sites (timers listed in the table: swish 0.11 s,
  lock beeps 0.24-0.07 s, DoT ticks 0.4 / 0.5 s, acid sizzle 15 % chance per fx tick, footsteps per bob half-cycle).
- A.gem: +1 semitone per gem collected within 0.5 s of the previous one, capped at +6, reset after a 0.5 s gap.
- A.setEnabled(on) / A.mute(m): master gain eases to 0 or 0.8 with a 20 ms time constant.

## Every call site in the Inkbolt source (139 rows)
Wrappers: ai.js:44 play(name, r, gain) [exported as AI.K.play], boom.js:52 sfx(name, x, z, gain, pitch), jets.js:38 and
troops.js:31 sfx(name, at, gain, pitch), projectiles.js:183 sfx(name, x, z, gain), gear.js:56 play(n, o) [exported as
Gear.play], ui/gear.js:20 sfx(n). All of them only forward to IB.Audio.play. "pos" = positional (attenuated + panned).
The same table as data: /home/user/inkshot/tools/audio/inkbolt_call_sites.json.

| Inkbolt file:line | function | sound(s) | JS call | pos | when it fires | Godot |
|---|---|---|---|---|---|---|
| src/game/game.js:84 | firstGesture | - | `A.init(); A.setEnabled(G.settings.sfx); A.resume()` | no | First key / click / touch: the browser only lets audio start on a gesture. Builds the buffers, applies the saved switch. | `Sfx.init(); Sfx.set_enabled(settings.sfx) at boot` |
| src/game/game.js:108 | G.applySettings | - | `A.setEnabled(s.sfx)` | no | Settings are applied (load, or any change). | `Sfx.set_enabled(settings.sfx)` |
| src/game/game.js:1209 | settings change handler | - | `firstGesture(); A.setEnabled(d.value)  (d.key === 'sfx')` | no | The 'Sound effects' switch is flipped in the settings menu. | `Sfx.set_enabled(value)` |
| src/game/game.js:1380 | playFrame | - | `A.listener = { x: p.x, z: p.z, yaw: p.yaw }` | no | Every play frame after the camera is placed: listener = the PLAYER position and yaw (no recoil, no shake). | `Sfx.set_listener(p.x, p.z, p.yaw)` |
| src/game/game.js:321 | takeRackGun | pickup | `'pickup'` | no | Player takes a gun from the armory rack (after the toast). | `Sfx.play("pickup")` |
| src/game/game.js:499 | takeWeapon | pickup | `'pickup'` | no | Player takes a melee weapon or the frag can from a weapon stand. | `Sfx.play("pickup")` |
| src/game/game.js:513 | takeWeapon | pickup, draw | `'pickup' then 'draw' (two calls, same frame)` | no | Player takes a gun from a weapon stand; it is equipped at once (W.equip also plays 'draw': weapons.js:402). | `Sfx.play("pickup"); Sfx.play("draw")` |
| src/game/game.js:606 | addXp | hatch | `'hatch'` | no | Level up while in play mode (with the LEVEL UP toast). | `Sfx.play("hatch")` |
| src/game/game.js:633 | G.openMenu | ui | `'ui'` | no | Tab menu (field kit) opens from play. | `Sfx.play("ui")` |
| src/game/game.js:641 | G.closeMenu | uiBack | `'uiBack'` | no | Tab menu closes back to play. | `Sfx.play("uiBack")` |
| src/game/game.js:723 | startZone | gateShut | `'gateShut', { pos: z.entryGate, gain: 0.9 }` | yes | Player enters zone i > 0: the entry gate behind them shuts. | `Sfx.play("gateShut", {"pos": gate_pos, "gain": 0.9})` |
| src/game/game.js:777 | updateZones | hop | `'hop', { pos: e }` | yes | A queued robot spawns (hops out of its spawn can): once per robot, at the spawn point. | `Sfx.play("hop", {"pos": spawn_pos})` |
| src/game/game.js:819 | clearZone | gate | `'gate', { pos: z.exitGate }` | yes | Zone cleared: the exit gate rolls open. | `Sfx.play("gate", {"pos": gate_pos})` |
| src/game/game.js:903 | levelComplete | hatch | `'hatch'` | no | Level complete (results screen comes up). | `Sfx.play("hatch")` |
| src/game/game.js:1003 | updatePickups | pickup | `'pickup'` | no | Player walks over a health or ammo pickup and takes it (not when full). | `Sfx.play("pickup")` |
| src/game/game.js:1050 | shoot | core, hit | `zone !== 'body' ? 'core' : 'hit'` | no | A player bullet hits a robot that survives: 'core' for a weak-point hit (core / head), 'hit' for the body. One call per pellet that hits. A killing hit plays neither (onKill plays 'crunch'). | `Sfx.play("core" if zone != "body" else "hit")` |
| src/game/game.js:1074 | onKill | crunch | `'crunch', { pos: r }` | yes | Any robot killed by the player (bullet, melee, shove, blast, skill). | `Sfx.play("crunch", {"pos": robot_pos})` |
| src/game/game.js:1098 | collectGem | - | `A.gem(performance.now() / 1000)` | no | Each gem collected. Pitch climbs a semitone per gem inside 0.5 s, cap +6 (the logic is in A.gem). | `Sfx.gem()` |
| src/game/game.js:1108 | G.hurt | boom, boltHit, bite | `robot.proj ? (robot.type === 'bomber' ? 'boom' : 'boltHit') : 'bite', { pos: robot }` | yes | The player takes damage from a robot (also when a shield soaks it all): projectile from a bomber = 'boom', other projectile = 'boltHit', melee = 'bite'. At the attacker's position. | `Sfx.play(name, {"pos": attacker_pos})` |
| src/game/game.js:1108 | G.hurt | hurt | `'hurt', { gain: 0.8 }  (only if through > 0)` | no | Same moment, only when some damage got past the shield to health. | `Sfx.play("hurt", {"gain": 0.8})` |
| src/game/game.js:1437 | footFx.slide | shove | `'shove', { pitch: 0.65, gain: 1.2 }` | no | Player starts a slide (player.js:116). | `Sfx.play("shove", {"pitch": 0.65, "gain": 1.2})` |
| src/game/game.js:1438 | footFx.jump | step | `'step', { gain: 1.4 }` | no | Player jumps (player.js:154). | `Sfx.play("step", {"gain": 1.4})` |
| src/game/game.js:1439 | footFx.land | land | `'land', { gain: Math.min(1, 0.4 + fell * 0.3) }` | no | Player lands; fell = fall height in metres (player.js:187). | `Sfx.play("land", {"gain": minf(1.0, 0.4 + fell * 0.3)})` |
| src/game/game.js:1440 | footFx.step | step | `'step', { gain: spr ? 1.2 : 0.9, pitch: 0.9 + Math.random() * 0.2 }` | no | Footstep: every time floor(bobT / PI) changes while walking on the ground (player.js:197); spr = sprinting. | `Sfx.play("step", {"gain": 1.2 if sprinting else 0.9, "pitch": 0.9 + randf() * 0.2})` |
| src/game/game.js:1444 | doShove | shove | `'shove'` | no | Player shoves (the no-weapon melee), every time. | `Sfx.play("shove")` |
| src/game/game.js:1453 | doShove | hit | `'hit'` | no | The shove connected with at least one robot (same frame, with hit-stop 0.035 s). | `Sfx.play("hit")` |
| src/game/game.js:1497 | meleeHit | hit | `'hit', { pitch: def.id === 'eaxe' ? 0.7 : 1 }` | no | A melee swing landed on at least one robot (once per swing hit frame). | `Sfx.play("hit", {"pitch": 0.7 if id == "eaxe" else 1.0})` |
| src/game/game.js:1498 | meleeHit | boltHit | `'boltHit'  (only def.id === 'eaxe')` | no | Same moment, Voltaxe only: the electric crack on top. | `Sfx.play("boltHit")` |
| src/game/game.js:1509 | meleeHit | hit | `'hit', { pitch: 0.6, gain: 0.6 }` | no | A melee swing hit no robot but hit the world (wall, canister, door) on its first hit frame. | `Sfx.play("hit", {"pitch": 0.6, "gain": 0.6})` |
| src/game/game.js:1542 | cycleMelee | draw | `'draw'` | no | Player cycles to the next melee weapon (with the 'Melee: ...' toast). | `Sfx.play("draw")` |
| src/game/weapons.js:402 | W.equip | draw | `'draw'` | no | Any weapon equip / swap (instant or animated), once per equip. | `Sfx.play("draw")` |
| src/game/weapons.js:419 | W.reload | magIn, magOut | `g.def.reloadPerShell ? 'magIn' : 'magOut', g.def.reloadPerShell ? { pitch: 1.3, gain: 0.7 } : undefined` | no | Reload starts. Magazine guns: 'magOut'. Shell-by-shell guns (shotguns): 'magIn' at pitch 1.3, gain 0.7. | `Sfx.play("magOut")  /  Sfx.play("magIn", {"pitch": 1.3, "gain": 0.7})` |
| src/game/weapons.js:445 | W.meleeStart | shove | `'shove', { pitch: id === 'eaxe' ? 0.7 : id === 'dagger' ? 1.35 : 1.05, gain: 1.1 }` | no | A melee swing starts (the whoosh). | `Sfx.play("shove", {"pitch": p, "gain": 1.1})` |
| src/game/weapons.js:481 | throwUpdate | shove | `'shove', { pitch: 1.4, gain: 0.8 }` | no | Frag can leaves the hand (throw time reaches THROW_RELEASE). | `Sfx.play("shove", {"pitch": 1.4, "gain": 0.8})` |
| src/game/weapons.js:552 | W.update (reload, per shell) | magIn | `'magIn', { pitch: 1.3, gain: 0.7 }` | no | Shell-by-shell reload: each shell goes in (s.t >= s.reloadT). | `Sfx.play("magIn", {"pitch": 1.3, "gain": 0.7})` |
| src/game/weapons.js:555 | W.update (reload, per shell) | slide | `'slide'` | no | Shell-by-shell reload ends (tube full or reserve empty). | `Sfx.play("slide")` |
| src/game/weapons.js:559 | W.update (reload) | magIn | `'magIn'` | no | Magazine reload reaches 55 % of its time (once per reload). | `Sfx.play("magIn")` |
| src/game/weapons.js:564 | W.update (reload) | slide | `'slide'` | no | Magazine reload finishes. | `Sfx.play("slide")` |
| src/game/weapons.js:574 | W.update (trigger) | dry | `'dry'  (only if inp.firePressed)` | no | Trigger pressed (not held) with an empty magazine; the reload then starts. | `Sfx.play("dry")` |
| src/game/weapons.js:620 | fire | pip, buzz, gun, rocket | `snd[0], { pitch: snd[1] * feel.pitch * (1 + (Math.random() * 0.08 - 0.04)), gain: feel.gain }   snd = FIRE_SND[d.id] \|\| FIRE_SND[d.cls] \|\| ['gun', 1]; feel = GunSkins.feel(tier)` | no | Every shot of every gun (one call per trigger pull / burst round / pellet volley, launchers included). | `Sfx.fire(weapon_id, cls, InkGunSkins.feel(tier))` |
| src/game/weapons.js:621 | fire | pip | `'pip', { pitch: 1.9 + Math.random() * 0.1, gain: feel.ring }  (only if feel.ring: purple 0.16, orange 0.22)` | no | Same shot, Epic and Legendary guns: a bright ring on top. | `(inside Sfx.fire)` |
| src/game/ai.js:400 | updateCans | clank | `'clank', { pos: c, gain: 0.35 }` | yes | A spawn can's lid slams shut hard (lid speed below -2.5). | `Sfx.play("clank", {"pos": can_pos, "gain": 0.35})` |
| src/game/ai.js:563 | AI.makeRogue | clank | `play('clank', r, 0.9)` | yes | A robot is turned into a Handy Helper (the CLANG! word). | `Sfx.at("clank", robot_pos, 0.9)` |
| src/game/ai.js:658 | fireFrom | bolt | `play('bolt', r, 0.8)` | yes | A robot fires a bolt (Gunner, Drone, any robot using fireFrom). | `Sfx.at("bolt", robot_pos, 0.8)` |
| src/game/ai.js:747 | thinkBomber | fuse | `play('fuse', r)` | yes | A Bomber in reach lights its fuse (enters windup). | `Sfx.at("fuse", robot_pos)` |
| src/game/ai.js:840 | thinkGunner | servo | `play('servo', r, 0.5)` | yes | A Gunner starts its windup to fire. | `Sfx.at("servo", robot_pos, 0.5)` |
| src/game/ai.js:884 | thinkDrone | rotor | `play('rotor', r, 0.7)` | yes | A Drone starts its windup to fire. | `Sfx.at("rotor", robot_pos, 0.7)` |
| src/game/ai.js:934 | hurtTarget | bite | `play('bite', t, 0.7)` | yes | A robot hits another robot in a robot fight (rogue helpers); at the victim. | `Sfx.at("bite", victim_pos, 0.7)` |
| src/game/ai.js:1118 | AI.update (spawn) | land | `play('land', r, 0.5)` | yes | A ground robot lands after hopping out of its spawn can. | `Sfx.at("land", robot_pos, 0.5)` |
| src/game/troops.js:73 | onDamage (Soldier) | boltHit | `sfx('boltHit', r, 0.9, 0.6)` | yes | A Soldier's shield cell breaks. | `Sfx.at("boltHit", pos, 0.9, 0.6)` |
| src/game/troops.js:170 | thinkSoldier | servo | `K.play('servo', r, 0.6)` | yes | Soldier starts a melee windup. | `Sfx.at("servo", pos, 0.6)` |
| src/game/troops.js:172 | thinkSoldier | clank | `K.play('clank', r, 0.8)` | yes | Soldier starts a grenade windup (pulls the can). | `Sfx.at("clank", pos, 0.8)` |
| src/game/troops.js:173 | thinkSoldier | clank, servo | `K.play(GL \|\| RL ? 'clank' : 'servo', r, 0.45)` | yes | Soldier starts a fire windup: 'clank' for grenade-launcher / rocket troops, 'servo' for riflemen. | `Sfx.at(name, pos, 0.45)` |
| src/game/troops.js:182 | thinkSoldier | shove | `K.play('shove', r, 0.9)` | yes | Soldier's melee windup ends: the swing starts. | `Sfx.at("shove", pos, 0.9)` |
| src/game/troops.js:218 | thinkSoldier | clank | `K.play('clank', r, 1)` | yes | Soldier's melee swing hits the player (WHAM!). | `Sfx.at("clank", pos, 1.0)` |
| src/game/troops.js:317 | fireRound | gun | `sfx('gun', r, 0.45, 1.25 + Math.random() * 0.15)` | yes | A trooper fires one rifle round. | `Sfx.at("gun", pos, 0.45, 1.25 + randf() * 0.15)` |
| src/game/troops.js:350 | throwNade | shove | `K.play('shove', r, 0.7)` | yes | A trooper throws a grenade. | `Sfx.at("shove", pos, 0.7)` |
| src/game/troops.js:373 | launchShell | gun | `sfx('gun', r, 0.7, 0.55)` | yes | A Grenadier launches a shell. | `Sfx.at("gun", pos, 0.7, 0.55)` |
| src/game/troops.js:383 | bounce (enemy grenade) | step | `sfx('step', g, Math.min(1, Math.abs(vn) / 6), 1.7)` | yes | An enemy grenade / shell bounces with normal speed above 1.5 m/s. | `Sfx.at("step", pos, minf(1.0, absf(vn) / 6.0), 1.7)` |
| src/game/troops.js:496 | bladeHit | slash | `sfx('slash', r, 1)` | yes | A Blade Bot's dash or spin cuts the player. | `Sfx.at("slash", pos, 1.0)` |
| src/game/troops.js:511 | thinkBlader | spinup | `sfx('spinup', r, 0.6, 1.6)` | yes | Blade Bot starts its close spin attack windup. | `Sfx.at("spinup", pos, 0.6, 1.6)` |
| src/game/troops.js:513 | thinkBlader | spinup | `sfx('spinup', r, 0.9, 1)` | yes | Blade Bot starts its dash windup. | `Sfx.at("spinup", pos, 0.9, 1.0)` |
| src/game/troops.js:535 | thinkBlader (attack) | swish | `sfx('swish', r, 0.55, 0.9 + Math.random() * 0.3)` | yes | Blade Bot attacking: every 0.11 s while the blades spin (r.swishT timer). | `Sfx.at("swish", pos, 0.55, 0.9 + randf() * 0.3)` |
| src/game/troops.js:591 | thinkKusari | spinup | `sfx('spinup', r, 0.8, 1.3)` | yes | Kusari bot starts whirling its chain (windup). | `Sfx.at("spinup", pos, 0.8, 1.3)` |
| src/game/troops.js:612 | thinkKusari (whirl) | slash | `sfx('slash', p, 0.5, 1.3)` | yes | The whirling chain ticks damage on the player (every kusariTick 0.4 s in range); at the player. | `Sfx.at("slash", player_pos, 0.5, 1.3)` |
| src/game/troops.js:614 | thinkKusari (whirl) | spinup | `sfx('spinup', r, 0.7, 2)` | yes | Whirl time is up: the tell before the throw. | `Sfx.at("spinup", pos, 0.7, 2.0)` |
| src/game/troops.js:630 | thinkKusari (tell) | slash | `sfx('slash', r, 1, 0.8)` | yes | The sickle is thrown. | `Sfx.at("slash", pos, 1.0, 0.8)` |
| src/game/troops.js:650 | tickKusari | swish | `sfx('swish', r, 0.5, 0.7 + Math.random() * 0.2)` | yes | While the chain whirls: every PI / max(4, r.kangV) seconds. | `Sfx.at("swish", pos, 0.5, 0.7 + randf() * 0.2)` |
| src/game/troops.js:660 | tickKusari | slash | `sfx('slash', p, 1, 1.1)` | yes | The thrown sickle hits the player (SHNK!); at the player. | `Sfx.at("slash", player_pos, 1.0, 1.1)` |
| src/game/troops.js:665 | tickKusari | clank | `sfx('clank', r.ks, 0.8)` | yes | The thrown sickle hits a wall or the floor; at the sickle. | `Sfx.at("clank", sickle_pos, 0.8)` |
| src/game/troops.js:783 | thinkHawk | rotor | `K.play('rotor', r, 0.7)` | yes | A Hawk starts its windup to fire. | `Sfx.at("rotor", pos, 0.7)` |
| src/game/troops.js:914 | updateShock | boltHit | `sfx('boltHit', p, 0.4, 1.6)` | yes | Shock damage-over-time ticks on the player (every 0.4 s); at the player. | `Sfx.at("boltHit", player_pos, 0.4, 1.6)` |
| src/game/troops.js:924 | updateAcid | hit | `sfx('hit', p, 0.3, 0.7)` | yes | Acid damage-over-time ticks on the player (every 0.5 s); at the player. | `Sfx.at("hit", player_pos, 0.3, 0.7)` |
| src/game/jets.js:187 | startDash | rotor | `K.play('rotor', r, 0.9)` | yes | Jet Trooper starts a dash. | `Sfx.at("rotor", pos, 0.9)` |
| src/game/jets.js:221 | thinkJet (rise) | servo | `K.play('servo', r, 0.8)` | yes | Jet Trooper finishes rising and starts its rocket-volley windup (lock-on). | `Sfx.at("servo", pos, 0.8)` |
| src/game/jets.js:234 | thinkJet | servo | `K.play('servo', r, 0.5)` | yes | Jet Trooper starts its gun windup. | `Sfx.at("servo", pos, 0.5)` |
| src/game/jets.js:244 | thinkJet (volley windup) | lock | `sfx('lock', r, 0.9, 0.85 + 0.5 * r.lockK)` | yes | Lock-on beeps while the volley locks: interval 0.24 - 0.17 * lockK seconds, pitch rising with lockK (0..1). | `Sfx.at("lock", pos, 0.9, 0.85 + 0.5 * lock_k)` |
| src/game/jets.js:252 | thinkJet (volley windup) | lock | `sfx('lock', r, 1, 1.6)` | yes | Lock complete: the final high beep as the volley starts. | `Sfx.at("lock", pos, 1.0, 1.6)` |
| src/game/jets.js:411 | ER.fire | missile, rocket | `sfx(o.sound \|\| 'missile', { x: x, z: z }, 0.75, 1.1 + Math.random() * 0.2)   o.sound: 'missile' (homing, troops.js:285) or 'rocket' (troops.js:290), default 'missile'` | yes | Every enemy rocket fired (Jet Trooper volley, Rocket Soldier); at the muzzle. | `Sfx.at(name, muzzle_pos, 0.75, 1.1 + randf() * 0.2)` |
| src/game/projectiles.js:193 | detonate | boom | `sfx('boom', x, z, 1)` | yes | A bomb / grenade / shell detonates (Bomber blast, frag can, enemy grenade). | `Sfx.at("boom", pos, 1.0)` |
| src/game/projectiles.js:255 | hitRobot | boltHit | `sfx('boltHit', nx, nz, 0.5)` | yes | An enemy bolt hits a robot (robot fights). | `Sfx.at("boltHit", pos, 0.5)` |
| src/game/projectiles.js:282 | Pj.update | boltHit | `sfx('boltHit', nx, nz, 0.9)` | yes | An enemy bolt hits the player (G.hurt also plays its own sound: game.js:1108). | `Sfx.at("boltHit", pos, 0.9)` |
| src/game/projectiles.js:303 | Pj.update | boltHit | `sfx('boltHit', hx, hz, 0.45)` | yes | An enemy bolt hits the world (wall, canister, door). | `Sfx.at("boltHit", pos, 0.45)` |
| src/game/boom.js:566 | explode | boom | `sfx('boom', x, z, f.sound * 0.55, 1.25 - 0.15 * S)   S = f.S * sMul; f.sound / f.S per flavour: crawler 0.6/1.0, gunner 0.75/1.32, drone 0.8/1.18, soldier 0.8/1.4, blader 0.75/1.2, grenadier 0.8/1.4, mech 0.85/1.4, hawk 0.85/1.25, jet 0.95/1.5, rocketeer 0.8/1.4, pop 0.25/0.48, big 1/1.6; sound 0 (silent here): bomber, soldierHelm, bladerWpn, blast, canister, chain` | yes | A robot's death explosion (and scrap-chain pops, flavour 'pop'), by flavour. Flavours with sound 0 get their bang from elsewhere (projectiles.js detonate, skillfx chainReaction). | `Sfx.at("boom", pos, f_sound * 0.55, 1.25 - 0.15 * S)` |
| src/game/boom.js:611 | firework | boom | `sfx('boom', x, z, 0.3, 1.7)` | yes | Each firework burst (queued by boom.js:870, 0.1 s + k * 0.16..0.28 s apart). | `Sfx.at("boom", pos, 0.3, 1.7)` |
| src/game/boom.js:823 | B.shatter | crunch, boom | `sfx(glass ? 'crunch' : 'boom', x, z, glass ? 0.9 : 0.55, glass ? 1.6 : 1.5)` | yes | A breakable door / pane bursts (doors.js:88): glass = 'crunch' 0.9 @1.6, others = 'boom' 0.55 @1.5. | `Sfx.at(name, pos, gain, pitch)` |
| src/game/boom.js:824 | B.shatter | crunch | `sfx('crunch', x, z, 0.8, 0.8)  (only if !glass)` | yes | Same moment, non-glass doors: a low crunch under the boom. | `Sfx.at("crunch", pos, 0.8, 0.8)` |
| src/game/boom.js:970 | lightCan | fuse | `sfx('fuse', c.x, c.z, 0.8, 1.25)` | yes | An explosive canister's fuse is lit (first time only). | `Sfx.at("fuse", pos, 0.8, 1.25)` |
| src/game/doors.js:103 | damage | crunch, boltHit | `rec.kind === 'glass' ? 'crunch' : 'boltHit', { pos: { x: rec.x, z: rec.z }, gain: 0.7, pitch: rec.kind === 'glass' ? 1.8 : 0.7 }` | yes | A breakable door drops to its next damage state (2/3 and 1/3 health), not when it bursts. | `Sfx.at(name, pos, 0.7, 1.8 if glass else 0.7)` |
| src/game/launchers.js:175 | L.torpedo | missile | `'missile', { pitch: 1.25, gain: 0.5 }` | no | Torpedo skill: the last round of a magazine leaves as a torpedo. | `Sfx.play("missile", {"pitch": 1.25, "gain": 0.5})` |
| src/game/launchers.js:281 | blast | boom | `'boom', { pos: { x: x, z: z }, gain: small ? 0.55 : def.launcher === 'homing' ? 0.7 : 1, pitch: small ? 1.4 : def.launcher === 'homing' ? 1.2 : 1 }` | yes | A player rocket / missile / torpedo explodes. | `Sfx.at("boom", pos, gain, pitch)` |
| src/game/launchers.js:302 | blast (shock) | zap | `'zap', { pos: { x: x, z: z } }` | yes | A shock-element rocket blast (after its arcs). | `Sfx.at("zap", pos)` |
| src/game/launchers.js:307 | blast (acid) | sizzle | `'sizzle', { pos: { x: x, z: z } }` | yes | An acid-element rocket blast. | `Sfx.at("sizzle", pos)` |
| src/game/launchers.js:331 | L.update (salvo) | missile | `'missile', { pitch: 0.9 + Math.random() * 0.25, gain: 0.7 }` | no | Each Murmur salvo missile as it leaves the tube (queued in L.salvo with a delay each). | `Sfx.play("missile", {"pitch": 0.9 + randf() * 0.25, "gain": 0.7})` |
| src/game/launchers.js:402 | showLocks | lock | `setTimeout(function () { IB.Audio.play('lock', { gain: 0.6 }); }, i * 40)` | no | Murmur locks confirmed: one chirp per locked target, 40 ms apart (target i at i * 40 ms). | `Sfx.play_later(i * 0.04, "lock", {"gain": 0.6})` |
| src/game/launchers.js:462 | syncCrates | pickup | `'pickup', { pitch: 0.8 }` | no | Player takes rockets from a rocket crate. | `Sfx.play("pickup", {"pitch": 0.8})` |
| src/game/throwables.js:45 | bounce | step | `'step', { pos: { x: g.x, z: g.z }, pitch: 1.8, gain: Math.min(1, Math.abs(vn) / 6) }` | yes | The player's frag can bounces with normal speed above 1.5 m/s. | `Sfx.at("step", pos, minf(1.0, absf(vn) / 6.0), 1.8)` |
| src/game/gear.js:263 | Gear.absorb | shieldBreak, shieldHit | `play(r.broke ? 'shieldBreak' : 'shieldHit', { gain: 0.9 })` | no | The player's shield absorbs damage: 'shieldBreak' when this hit empties it, else 'shieldHit'. | `Sfx.play(name, {"gain": 0.9})` |
| src/game/gear.js:291 | Gear.nova | shieldNova | `play('shieldNova', { gain: 1 })` | no | A Nova shield cell breaks and its shock burst goes off. | `Sfx.play("shieldNova", {"gain": 1.0})` |
| src/game/gear.js:300 | Gear.onKill | overcharge | `play('overcharge', { gain: 0.7 })` | no | Player kill with an Overcharge cell: the recharge kicks in at once. | `Sfx.play("overcharge", {"gain": 0.7})` |
| src/game/gear.js:326 | canFx (arc) | boltHit | `play('boltHit', { gain: 0.5, pitch: 1.4 })` | no | An Arc can procs on a bullet hit. | `Sfx.play("boltHit", {"gain": 0.5, "pitch": 1.4})` |
| src/game/gear.js:332 | canFx (void) | shove | `play('shove', { pitch: 0.5, gain: 0.8 })` | no | A Void can procs on a bullet hit (the pull starts). (A Boom can goes through Projectiles.explode -> 'boom'.) | `Sfx.play("shove", {"pitch": 0.5, "gain": 0.8})` |
| src/game/gear.js:379 | Gear.update | shieldUp | `play('shieldUp', { gain: 0.7 })` | no | The shield starts recharging (tickShield returns 'start'). | `Sfx.play("shieldUp", {"gain": 0.7})` |
| src/game/gear.js:380 | Gear.update | shieldFull | `play('shieldFull', { gain: 0.6 })` | no | The shield reaches full (tickShield returns 'full'). | `Sfx.play("shieldFull", {"gain": 0.6})` |
| src/game/drops.js:163 | D.spawn | lootDrop | `IB.Gear.play('lootDrop', { pos: { x: d.x, z: d.z } })` | yes | A loot item drops into the world. | `Sfx.at("lootDrop", pos)` |
| src/game/drops.js:205 | collect | loot | `IB.Gear.play('loot')` | no | The player picks a loot item up. | `Sfx.play("loot")` |
| src/game/wdrops.js:310 | spawn | pickup | `'pickup', { pos: { x: x, z: z }, pitch: 0.7, gain: 0.6 }` | yes | A weapon drop appears in the world. | `Sfx.at("pickup", pos, 0.6, 0.7)` |
| src/game/wdrops.js:378 | take | pickup | `'pickup'` | no | The player takes a weapon drop. | `Sfx.play("pickup")` |
| src/game/skillfx.js:82 | secondary | hit | `'hit', { pos: o, gain: 0.7, pitch: 1.15 }` | yes | A pierce or ricochet bullet hits a second robot. | `Sfx.at("hit", robot_pos, 0.7, 1.15)` |
| src/game/skillfx.js:129 | ricochet | clank | `'clank', { pos: best, gain: 0.5, pitch: 1.8 }` | yes | Ricochet skill: the bullet bounces toward another robot. | `Sfx.at("clank", robot_pos, 0.5, 1.8)` |
| src/game/skillfx.js:146 | addPool | sizzle | `'sizzle', { pos: q, gain: 0.6 }` | yes | An acid pool is laid on the floor. | `Sfx.at("sizzle", pool_pos, 0.6)` |
| src/game/skillfx.js:188 | addCoat | zap | `'zap', { pos: r, gain: 0.5 }` | yes | Hydrate skill: a robot gets the wet coat. | `Sfx.at("zap", robot_pos, 0.5)` |
| src/game/skillfx.js:237 | chainReaction | boom | `'boom', { pos: { x: cx, z: cz }, gain: 1 }` | yes | Chain Reaction skill goes off (KA-BOOM!). | `Sfx.at("boom", pos, 1.0)` |
| src/game/skillfx.js:268 | SF.tryCloak | dry | `'dry', { gain: 0.6 }` | no | Cloak key pressed while the cloak is active or cooling down. | `Sfx.play("dry", {"gain": 0.6})` |
| src/game/skillfx.js:272 | SF.tryCloak | shove, ui | `'shove', { pitch: 0.5, gain: 0.9 } then 'ui', { pitch: 0.6 }` | no | Cloak switches on (two calls, same frame). | `Sfx.play("shove", {"pitch": 0.5, "gain": 0.9}); Sfx.play("ui", {"pitch": 0.6})` |
| src/game/skillfx.js:276 | endCloak | uiBack | `'uiBack', { pitch: 0.7 }` | no | Cloak ends (time up or broken). | `Sfx.play("uiBack", {"pitch": 0.7})` |
| src/game/status.js:65 | sparks | sizzle | `'sizzle', { pos: r, gain: 0.25 }  (e.kind === 'acid' && Math.random() < 0.15)` | yes | Acid status effect on a robot: each visual tick (e.fx timer 0.08 s) has a 15 % chance. Shock has no sound here. (The 'sound' keys in status.js KINDS are not read anywhere.) | `if randf() < 0.15: Sfx.at("sizzle", robot_pos, 0.25)` |
| src/game/rooftops.js:302 | slamFx | clank, land | `'clank', { pos: { x: mx, z: mz }, gain: 1.2, pitch: 0.5 } then 'land', { pos: { x: Ln.bx, z: Ln.bz }, gain: 1, pitch: 0.7 }` | yes | A rooftop plank bridge slams down (WHAM!): clank at its middle, land at the far end. | `Sfx.at("clank", mid, 1.2, 0.5); Sfx.at("land", end, 1.0, 0.7)` |
| src/game/zones.js:675 | Z.updateElevators | pickup | `'pickup', { pos: { x: L.x, z: L.z } }` | yes | An elevator platform arrives at the top or the bottom. | `Sfx.at("pickup", lift_pos)` |
| src/ui/menus.js:77 | M.init (overlay click) | uiBack, ui | `b.dataset.act === 'back' ? 'uiBack' : 'ui'` | no | Any menu button click (elements with data-act): 'uiBack' for Back, 'ui' for everything else. | `Sfx.play("uiBack" if act == "back" else "ui")` |
| src/ui/menus.js:191 | M.settingsCat | ui | `'ui'` | no | Settings: category stepped with keys / bumpers. | `Sfx.play("ui")` |
| src/ui/menus.js:246 | renderSettings (category click) | ui | `'ui'` | no | Settings: a different category tab clicked. | `Sfx.play("ui")` |
| src/ui/tabmenu.js:89 | stepTab | ui | `'ui'` | no | Tab menu: tab stepped left / right (keys, bumpers, arrows). | `Sfx.play("ui")` |
| src/ui/tabmenu.js:268 | buy | dry | `'dry'` | no | Skill tree: buying a skill failed (no points / locked). | `Sfx.play("dry")` |
| src/ui/tabmenu.js:270 | buy | pickup | `'pickup', { pitch: 1.2 }` | no | Skill tree: a skill point is spent. | `Sfx.play("pickup", {"pitch": 1.2})` |
| src/ui/tabmenu.js:280 | respec | crunch | `'crunch'` | no | Skill tree: respec confirmed and done. | `Sfx.play("crunch")` |
| src/ui/tabmenu.js:334 | onClick | ui | `'ui'` | no | Tab menu: a different tab clicked. | `Sfx.play("ui")` |
| src/ui/tabmenu.js:336 | onClick | ui | `'ui'` | no | Skill tree: a different skill selected. | `Sfx.play("ui")` |
| src/ui/gear.js:489 | act: select() | ui | `sfx('ui')` | no | Inventory: something gets selected (slot, gun on touch, chip, worn slot, fitted / worn item, first touch tap). | `Sfx.play("ui")` |
| src/ui/gear.js:491 | act 'lock' | dry | `sfx('dry')  (after select(null) already played 'ui')` | no | Inventory: a locked slot is clicked. | `Sfx.play("ui"); Sfx.play("dry")` |
| src/ui/gear.js:492 | act 'melee' | draw | `sfx('draw')` | no | Inventory: a melee weapon is chosen. | `Sfx.play("draw")` |
| src/ui/gear.js:501 | act 'moveslot' | draw | `sfx('draw')` | no | Inventory: a carried gun is moved to another slot. | `Sfx.play("draw")` |
| src/ui/gear.js:504 | act 'unequipgun' | uiBack | `sfx('uiBack')` | no | Inventory: a gun is taken out of the loadout. | `Sfx.play("uiBack")` |
| src/ui/gear.js:519 | act 'item' | dry | `sfx('dry')  (if !tw)` | no | Inventory: a loose attachment is clicked but no carried gun can take it. | `Sfx.play("dry")` |
| src/ui/gear.js:530 | act 'drop' | uiBack | `sfx('uiBack')` | no | Inventory: an item is dropped to the floor. | `Sfx.play("uiBack")` |
| src/ui/gear.js:535 | act 'dropgun' | uiBack | `sfx('uiBack')` | no | Inventory: a gun is dropped to the floor. | `Sfx.play("uiBack")` |
| src/ui/gear.js:539 | act 'discard' | ui | `sfx('ui')` | no | Inventory: first click on Discard (asks to confirm). | `Sfx.play("ui")` |
| src/ui/gear.js:546 | after a gear change | uiBack, magIn, ui | `sfx(act === 'discard' ? 'uiBack' : act === 'fit' \|\| act === 'equip' ? 'magIn' : 'ui')` | no | Inventory: a gear change went through: discard = 'uiBack', fit / equip = 'magIn', anything else (unequip, detach) = 'ui'. | `Sfx.play(name)` |
| src/ui/gear.js:568 | pickGun | draw | `sfx('draw')` | no | Inventory: a gun is put in the selected loadout slot. | `Sfx.play("draw")` |

Notes on the table
- 'windup' is synthesised by Inkbolt but never played anywhere. 'gem' is only played through A.gem. All other 46 are used.
- The 'sound' strings in data/weapons.js (e.g. 'click transient, 2.4 kHz noise snap ...') are design notes; no code reads them.
  The 'sound' keys in status.js KINDS (zap / sizzle) are not read either.
- A kill plays 'crunch' (game.js:1074) AND, for most robots, a 'boom' from the death explosion (boom.js:566, gain f.sound * 0.55).
  A bullet hit that kills plays neither 'hit' nor 'core'.
- Player damage plays up to three sounds in one frame: the source sound at the attacker (game.js:1108), 'hurt' if health was
  lost, and 'shieldHit' / 'shieldBreak' if a shield soaked some (gear.js:263). An enemy bolt adds its own 'boltHit' 0.9 at the
  impact point (projectiles.js:282).

## weapons.js FIRE_SND (ported as Sfx.FIRE_SND, used by Sfx.fire)
by gun id, else by class, else ['gun', 1]:
pistol pip 1 | smg buzz 1 | rifle gun 1.05 | sniper gun 0.62 | handcannon gun 0.78 | twintap pip 1.12 | whisk buzz 1.18 |
hornet buzz 0.9 | longtom gun 0.82 | brick gun 0.88 | triplet gun 1.12 | shotgun gun 0.66 | scrapper gun 0.6 | thunder gun 0.7 |
vanguard gun 0.92 | railspike gun 1.3 | hothead rocket 1.05 | murmur rocket 0.82
Shot pitch = base * feel.pitch * (1 +/- 4 % random); gain = feel.gain. feel = InkGunSkins.feel(tier):
gray 1.00 / 1.00 / ring 0, green 0.99 / 1.04 / 0, blue 0.975 / 1.08 / 0, purple 0.96 / 1.12 / ring 0.16, orange 0.945 / 1.16 / ring 0.22.
ring > 0 adds 'pip' at pitch 1.9-2.0, gain = ring.

## The 48 sounds
| name | seconds | peak | rms | call sites | what it is |
|---|---|---|---|---|---|
| pip | 0.220 | 0.80 | 0.080 | 2 | pistol shot: click transient, 2.4 kHz noise snap, short bright tail |
| buzz | 0.140 | 0.70 | 0.069 | 1 | SMG shot: fast buzz noise, low rattle, casing tick |
| gun | 0.300 | 0.85 | 0.115 | 3 | rifle-family shot: click, 1.2 kHz noise crack, 120->50 Hz thump |
| dry | 0.030 | 0.40 | 0.096 | 5 | dry fire / denied click |
| magOut | 0.120 | 0.45 | 0.052 | 1 | magazine out |
| magIn | 0.120 | 0.55 | 0.068 | 4 | magazine in / shell in |
| slide | 0.160 | 0.50 | 0.075 | 2 | slide rack (two clicks) |
| draw | 0.080 | 0.25 | 0.045 | 6 | weapon draw rustle |
| hit | 0.070 | 0.45 | 0.066 | 6 | bullet hit on body |
| core | 0.100 | 0.50 | 0.076 | 1 | weak-point hit (brighter) |
| crunch | 0.500 | 0.80 | 0.096 | 5 | robot death: can crunch + bolt rattle |
| bite | 0.120 | 0.60 | 0.101 | 2 | melee bite on the player (two snaps) |
| hurt | 0.250 | 0.80 | 0.155 | 1 | player hurt: low thud |
| hop | 0.180 | 0.45 | 0.062 | 1 | robot hops out of a spawn can |
| clank | 0.050 | 0.25 | 0.046 | 8 | small metal clank |
| windup | 0.320 | 0.35 | 0.117 | 0 | rising square whine (synthesised, never played by Inkbolt) |
| gate | 1.400 | 0.75 | 0.052 | 1 | gate opens: heavy shutter roll + latch clunk (1.4 s) |
| gateShut | 0.800 | 0.80 | 0.091 | 1 | gate shuts: shutter roll + clunk |
| gem | 0.060 | 0.35 | 0.045 | 0 | gem tick (pitched up in chains) |
| pickup | 0.200 | 0.50 | 0.064 | 9 | pickup: two snaps |
| step | 0.050 | 0.12 | 0.020 | 4 | footstep (quiet low thud) |
| land | 0.100 | 0.30 | 0.055 | 3 | landing thud |
| ui | 0.025 | 0.30 | 0.047 | 11 | UI click |
| uiBack | 0.030 | 0.30 | 0.055 | 7 | UI back click |
| hatch | 0.700 | 0.70 | 0.066 | 2 | level up / level complete: hatch whoosh + clunk |
| shove | 0.180 | 0.50 | 0.083 | 8 | whoosh (shove, melee swing, throw, slide) |
| servo | 0.500 | 0.25 | 0.183 | 5 | servo hum (robot windup) |
| bolt | 0.200 | 0.55 | 0.080 | 1 | enemy bolt: hollow thoomp + falling zap |
| boltHit | 0.140 | 0.50 | 0.076 | 9 | bolt impact: crackle + thud |
| fuse | 0.620 | 0.50 | 0.125 | 2 | bomber / canister fuse: 0.6 s rising fizz with crackles |
| boom | 1.000 | 0.95 | 0.164 | 7 | explosion: low boom, noisy body, rattle (1 s) |
| spinup | 0.900 | 0.45 | 0.174 | 4 | Blade Bot spin-up whine (0.9 s) |
| swish | 0.150 | 0.35 | 0.083 | 2 | blade swish |
| slash | 0.320 | 0.60 | 0.074 | 4 | metal cut / ring |
| rocket | 0.550 | 0.85 | 0.129 | 2 | launcher shot: thump + rising hiss |
| missile | 0.300 | 0.50 | 0.078 | 3 | missile whoosh |
| lock | 0.120 | 0.30 | 0.090 | 3 | lock-on double chirp |
| rotor | 0.450 | 0.35 | 0.131 | 3 | drone rotor spin-up |
| shieldHit | 0.180 | 0.50 | 0.068 | 1 | shield takes a hit: glassy crackle + thump |
| shieldBreak | 0.500 | 0.60 | 0.095 | 1 | shield breaks: falling zap + shatter |
| shieldUp | 0.550 | 0.32 | 0.126 | 1 | shield recharge starts: rising hum |
| shieldFull | 0.350 | 0.30 | 0.076 | 1 | shield full: two-note chime |
| shieldNova | 0.700 | 0.70 | 0.159 | 1 | Nova burst: electric whump |
| overcharge | 0.400 | 0.32 | 0.087 | 1 | Overcharge: rising zing |
| lootDrop | 0.600 | 0.55 | 0.086 | 1 | loot drops: thunk + sparkle |
| loot | 0.500 | 0.45 | 0.106 | 1 | loot picked up: rising arpeggio |
| zap | 0.090 | 0.25 | 0.042 | 2 | shock tick |
| sizzle | 0.160 | 0.20 | 0.034 | 3 | acid sizzle |

## The master compressor (read this before touching the constants in sfx.gd)
Inkbolt: DynamicsCompressor threshold -14 dB, ratio 4, attack 3 ms, release 150 ms, knee 30 dB (Web Audio default).
With a 30 dB knee everything up to +16 dBFS is inside the soft knee, so the browser's compressor is gentle: +0.59 dB of
automatic make-up gain, and a reduction of 0.3 dB at -6 dBFS, 1.0 dB at 0 dBFS, 2.4 dB at +6 dBFS (computed from Chromium's
knee formula and confirmed by rendering: every quiet sound comes out 0.59 dB louder than its dry mix).
Godot's AudioEffectCompressor is a different design (hard knee, 2.08 * (1 - 1/ratio) dB of reduction per dB over the
threshold, no look-ahead): threshold -14 / ratio 4 typed into Godot measured 21 dB of reduction at 0 dBFS.
So Sfx uses fitted values: threshold -10 dB, ratio 1.06, attack 500 us, release 150 ms, gain +0.595 dB. They were chosen by
running a model of Godot's compressor over a dry Godot recording and comparing with Chromium's output; the model was then
checked against the real Godot compressor (0.000 dB difference per window).
There is no limiter in either engine: a pile of loud sounds exceeds full scale and clips at the output in both
(the scenario's rocket-blast moment peaks at +4.1 dBFS in Inkbolt, +4.8 dBFS in Godot).

## Proof
1. Headless test: `tools/gd.sh run res://scenes/test/audio_tests.tscn` -> "AUDIO TESTS: 421 checks, 0 failed: ALL PASS"
   (asserts at least 420 checks ran). It prints the per-WAV table (samples, seconds vs recipe, peak vs recipe, rms, clipped
   samples, format) and checks: every sample loads as 16-bit mono 44.1 kHz PCM, its length = floor(recipe seconds * 44100),
   its peak = the recipe's norm() level, not silent, 0 clipped samples; every one of the 48 events starts a voice with the right
   sample; every sound named at an Inkbolt call site exists; distance / pan / pitch / gain maths; the 24-voice cap and its
   stealing rule; the gem chain; enable / mute; lazy creation; the bus chain.
2. Inkbolt vs Godot, same 141-event scenario (`tools/audio/check_mix.sh <outdir>`; Inkbolt = its own audio.js running on an
   OfflineAudioContext in Chromium, Godot = Sfx recorded at the Master bus):
   - <scratch>/audio/check/mix_compare.txt (the table, 83 windows)
   - <scratch>/audio/check/mix_compare.png (whole 55 s: waveform + spectrogram, Inkbolt above Godot)
   - <scratch>/audio/check/mix_compare_zoom_first.png (0-10.5 s: the first 18 sounds)
   - <scratch>/audio/check/mix_compare_zoom_layers.png (46-55 s: layered moments, bursts, 30-voice pile-up)
   - <scratch>/audio/check/dry_null.txt (compressor bypassed: Godot's output is sample-exact against the audio.js arithmetic)
   Numbers: 76 single-sound windows (all 48 sounds, 8 directions, 5 distances, 14 pitch / gain pairs): worst RMS difference
   0.12 dB, worst peak difference 0.13 dB, per channel. 6 layered windows: worst 0.24 dB RMS, 0.65 dB peak.
   The 41 m sound is silent in both. The 30-sounds-at-once window (24-voice cap, 6 stolen) differs by 0.21 dB RMS.
3. Rapid fire: 12 buzz at 66.7 ms, 8 gun at 100 ms, 6 pip at 150 ms, placed at exact times and run through the (verified)
   model of Godot's compressor vs Chromium: RMS within 0.06 dB, peak within 0.08 dB.

## Known gaps and differences (nothing hidden)
- The noise in each sound is one fixed take. Inkbolt fills its noise with Math.random() at every page load, so each session
  of the original has different noise samples with the same spectrum and envelope ('crunch' and 'fuse' also place their
  rattle / crackle ticks with a random offset of up to 30 / 20 ms). The bake uses a seeded generator (seed 1) so the files
  are reproducible; re-running the bake gives byte-identical WAVs.
- The WAVs are 16-bit (Inkbolt plays 32-bit float buffers): quantisation noise is about -96 dBFS.
- Compressor: fitted, not ported (see above). Differences that remain: no look-ahead (Chromium delays everything 6 ms and
  catches the first millisecond of a transient; Godot lets it through: up to 0.65 dB more peak on the loudest pile-ups),
  and above about +4 dBFS Godot compresses less than Chromium.
- Start timing: Godot starts a sound at the next audio mix block (I expect about 11.6 ms steps at the default 15 ms output
  latency; not measured); Web Audio starts on 2.9 ms steps. Both are below one 60 fps frame, and the game fires on frame boundaries anyway. I could
  not measure this on real hardware: this box has no audio device (headless Godot hands audio over in 93 ms bursts), which is
  also why the SMG-burst and gem-chain windows of the recording look bunched in the pictures and are excluded from the summary.
- Pitch-shifted playback uses each engine's own resampler (Chromium: linear interpolation; Godot: its WAV resampler).
  Levels of the 12 pitched test sounds agree within 0.04 dB RMS; I did not compare their spectra above 10 kHz.
- Mix rate: the samples are 44.1 kHz. As far as I know the Godot source, on macOS Godot mixes at the project rate
  (44.1 kHz) and CoreAudio converts to the device rate, so nothing is resampled by Godot (not verified on a Mac). Inkbolt in a browser synthesises at the device rate (often 48 kHz) with the
  same filter formulas, so above ~15 kHz the two are not sample-comparable. Not measured.
- Listener fallback (camera) and Sfx.set_volume / stop_all / play_later are additions; everything else is IB.Audio's surface.
- Nothing is hooked up yet: no weapon / enemy / UI / game-loop script calls Sfx (those files are not mine). The game stays
  silent until the call sites in the table are wired. Not heard by a human either: all checks here are numeric.
- Not captured: nothing. Inkbolt has no music, ambience or loops to capture.
