class_name FarmlandsLevel
extends Node3D
## The playable Farmlands level: the map (FarmlandsWorld) with Inkbolt's game running in it. This file is the port of
## the parts of src/game/game.js that are the game itself, for one open map:
##   boot (loader -> title -> level intro -> play), startLevel, playFrame (input, the fixed 60 Hz step of AI /
##   projectiles / throwables / launchers through weapon_system.step_hook, status / skill effects, the camera feel,
##   the listener, the render-side updates, the HUD feed), G.hurt, die, respawn, onKill, collectGem, addXp,
##   applySkillStats, grantCleared, grantStarterShield, cycleMelee, updateLoot (E prompt, peek cards), hit-stop,
##   pause / field kit / results / fail through InkGameUI.
## Inkbolt's wave / zone / gate flow is not used: the map's fight areas carry garrisons (FarmlandsWorld.garrisons)
## posted idle at their camps; the level is won when every garrison is cleared. A death respawns the player at the
## drop or at the last camp he cleared, and puts the robots of the area he died in back on their posts at full health.
## Rules files: scripts/game/loot_rules.gd (drops.js / wdrops.js logic), pickups.gd (ammo / health), level_world.gd
## (the map as WeaponsEnv / FxEnv read it).
##
## Command line (after `--`):
##   --shot=<preset,...> --out=<dir>     screenshot presets of the running level, then quit (see SHOTS)
##   --smoke                              headless smoke run (scripts/test/level_smoke.gd drives it)
##   --skip-title                         start playing at once

const PLAYER := preload("res://scenes/player.tscn")
const LATE := preload("res://scripts/game/late_tick.gd")
const LEVEL_NAME := "Farmlands"
const INTRO_LINE := "Sector 1 · the valley below Halden. Break the robot garrisons."
const DEATH_T := 3.0
const RETRIES := 3

## set by tests / the shot runner before the scene starts; a restart from the menus sets skip_title
static var boot_opts := {}
static var skip_title := false

var fw: FarmlandsWorld
var world: LevelWorld
var enemy_world: EnemyWorld
var ai: EnemyAI
var areas: Array = []
var player: CharacterBody3D
var weapons: Node              ## weapon_system.gd
var cam: Camera3D
var ui: InkGameUI
var hud: InkHud
var profile: InkProfile
var rules: InkLootRules
var pickups: InkPickups
var late: Node
var settings := {}
var mode := "boot"             ## boot | title | play | results | fail
var run := {}                  ## G.run
var dead := false
var death_t := 0.0
var killer := ""
var complete := false
var t_all := 0.0
var posts: Array = []          ## {g: garrison, area, robot: EnemyRobot, dead}
var area_spawn: Array = []     ## per area: {pos, yaw}
var camp := -1                 ## the last cleared camp the player stood in (respawn point); -1 = the drop
var died_area := -1
var radar_t := 0.0
var fail_t := -1.0
var fx_up := {}                ## G.fx (Upgrade Bench effects)
var base_sprint := 8.5
var base_walk := 6.0
var events := {}               ## counters the smoke test reads
var shot_mode := false
var smoke := false
var _actx := {}
var _aplayer := {}
var _pd := {}                  ## FxEnv.player
var _eye_y := 0.0
var _shot_god := false        ## shot mode: the player takes no damage (staged moments, not fights)
var prof := {"ai_us": 0.0, "late_us": 0.0}   ## CPU time of AI.update and of the late frame, summed (perf preset)


func _init() -> void:
	process_priority = -100     # before the player's weapon node: hit-stop and the frame's input are decided first


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	var shots := ""
	var out := ""
	for a in args:
		if a.begins_with("--shot="):
			shots = a.substr(7)
		elif a.begins_with("--out="):
			out = a.substr(6)
		elif a == "--smoke":
			smoke = true
		elif a == "--skip-title":
			skip_title = true
	if boot_opts.get("smoke", false):
		smoke = true
	shot_mode = shots != ""
	await _boot()
	if shot_mode:
		await _run_shots(shots.split(","), out)
		get_tree().quit()
		return
	if smoke or skip_title:
		skip_title = false
		start_level()
	else:
		to_title()


# ------------------------------------------------------------------------------------------------ boot

func _boot() -> void:
	InkLook.px_scale = get_window().content_scale_factor if get_window() != null else 1.0
	var fxn: Node = get_node_or_null("/root/Fx")
	if fxn != null:
		fxn.set("auto_update", false)     # the level drives the effect updates in game.js order
	profile = InkProfile.new(not (shot_mode or smoke))
	profile.load_or_new()
	settings = InkSaves.load_settings(profile.backend)
	# the UI first: the loader shows while the map builds
	ui = InkGameUI.new()
	add_child(ui)
	hud = ui.hud
	for k: String in settings:
		ui.settings[k] = settings[k]
	Sfx.set_enabled(bool(settings.get("sfx", true)))
	ui.loader.show_loader({"level": map_level(), "name": LEVEL_NAME, "line": INTRO_LINE})
	hud.show_hud(false)
	ui.loader.progress(0.05)
	await _frames(2)
	fw = FarmlandsWorld.new()
	fw.name = "Farmlands"
	add_child(fw)
	fw.build(true)
	areas = fw.fight_areas
	ui.loader.progress(0.45)
	await _frames(1)
	# the player (its camera is the world camera); its views get the look's post
	player = PLAYER.instantiate()
	player.sim_input = true
	player.auto_respawn = false
	player.regen_rate = 0.0                     # Inkbolt has no health regen of its own (skills / level 21+ only)
	player.player_level = profile.level()
	var lo: Array[String] = []
	for id: Variant in InkLoadout.fix(profile.loadout(), profile.arsenal(), profile.loadout_max()):
		lo.append(str(id))
	player.start_weapons = lo
	cam = player.get_node("Head/Camera") as Camera3D
	cam.environment = InkLook.make_environment(0xD3E0E8)
	add_child(player)
	weapons = player.weapons
	player.global_position = fw.player_start["pos"]
	player.rotation.y = float(fw.player_start["yaw"])
	player.spawn_point = player.global_position
	base_sprint = player.sprint_speed
	base_walk = player.walk_speed
	# the grapple rope: the player scene's own material is a plain one; draw it with the look's flat ink instead
	var rope := player.get_node_or_null("Rope") as MeshInstance3D
	if rope != null:
		rope.material_override = FxAssets.material("fx_flat", {"u_color": InkLook.rgb(InkLook.PAL["ink"])})
		rope.set_surface_override_material(0, null)
	ZoneLook.tier = "high"
	var post: Variant = InkLook.post_of(cam) if DisplayServer.get_name() != "headless" else null
	fw.begin_look(post, player.global_position)
	cam.environment = InkLook.make_environment(fw.look.clear_color())
	cam.far = fw.look.camera_far()
	ui.loader.progress(0.6)
	await _frames(1)
	world = LevelWorld.new(fw.box_world, fw.look)
	# effects (fx.md): pools under the level, the adapter fields
	InkFX.init(self)
	Drops.init(self)
	WeaponDrops.init(self)
	FxEnv.world = world
	FxEnv.camera = cam
	FxEnv.mode = "title"
	FxEnv.light_sampler = func(pos: Vector3) -> Variant: return fw.look.light_at(pos.x, pos.y, pos.z)
	WeaponsEnv.world = world
	WeaponsEnv.hud = hud
	weapons.gear.hud = hud
	# the robots: one ZoneNav per fight area over the terrain + boxes, Inkbolt's own flow fields
	ai = EnemyAI.new()
	add_child(ai)
	enemy_world = EnemyWorld.open(fw.box_world, areas, {"pad": 8.0})   # chases near an area's edge keep pathing
	ai.set_world(enemy_world)
	ai.set_level(map_level())
	ai.prewarm(18)                     # trooper rigs and kit materials built now, not in the first fight
	ai.robot_died.connect(_on_robot_died)
	EnemyEnv.projectiles = weapons.projectiles
	EnemyEnv.mute = false
	FxEnv.ai = ai
	WeaponsEnv.ai = ai
	ui.loader.progress(0.85)
	await _frames(1)
	rules = InkLootRules.new(self)
	Drops.collect_hook = rules.collect
	Drops.free_spot_hook = rules.free_spot
	WeaponDrops.take_hook = rules.take
	Boom.explode_hook = func(x: float, y: float, z: float, R: float, D: float, Dr: float, src: Variant) -> void:
		weapons.projectiles.explode(x, y, z, R, D, Dr, src)
	pickups = InkPickups.new()
	add_child(pickups)
	pickups.setup(self)
	_area_spawns()
	# the weapons' hooks into this loop
	weapons.step_hook = _step
	weapons.kill_hook = _on_kill
	weapons.dmg_mul_hook = rules.dmg_mul
	weapons.external_hitstop = true
	WeaponsEnv.hurt = hurt
	late = LATE.new()
	late.cb = _late
	add_child(late)
	# menus
	ui.menus.act.connect(_on_menu)
	ui.restart_requested.connect(restart)
	ui.quit_requested.connect(func() -> void: _reload(false))
	ui.next_requested.connect(func() -> void: _reload(false))
	ui.replay_requested.connect(restart)
	ui.retry_requested.connect(restart)
	ui.setting_changed.connect(_on_setting)
	ui.kit.closed.connect(_kit_closed)
	ui.kit.opened.connect(_kit_opened)
	ui.paused.connect(func() -> void: profile.save())
	ui.loader.progress(1.0)
	await _frames(2)
	ui.loader.hide_loader(320.0)


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


## G.plan.level: Inkshot has one operation map, so the player's level stands in for the campaign level (rarity odds,
## kill XP, enemy health and damage), as scripts/loot/loot_manager.gd does
func map_level() -> int:
	return maxi(1, profile.level())


func player_dict() -> Dictionary:
	return weapons.p if weapons != null else {}


# a clear spot near each fight area's middle (respawn at a cleared camp), facing the factory
func _area_spawns() -> void:
	area_spawn.clear()
	var target: Vector3 = fw.anchors.get("FACTORY", Vector3.ZERO)
	for i in areas.size():
		var a: Dictionary = areas[i]
		var cx := float(a["ox"]) + float(a["w"]) * 0.5
		var cz := float(a["oz"]) + float(a["h"]) * 0.5
		var best := Vector2(cx, cz)
		var found := false
		for r in range(0, 30, 2):
			for k in (1 if r == 0 else 12):
				var x := cx + cos(TAU * k / 12.0) * r
				var z := cz + sin(TAU * k / 12.0) * r
				if _clear_spot(i, x, z):
					best = Vector2(x, z)
					found = true
					break
			if found:
				break
		var y := fw.floor_at(best.x, best.y) + 0.1
		area_spawn.append({"pos": Vector3(best.x, y, best.y), "yaw": atan2(best.x - target.x, best.y - target.z)})


func _clear_spot(i: int, x: float, z: float) -> bool:
	for o: Vector2 in [Vector2.ZERO, Vector2(1, 0), Vector2(-1, 0), Vector2(0, 1), Vector2(0, -1)]:
		if not enemy_world.is_open(i, x + o.x, z + o.y):
			return false
	return absf(fw.floor_at(x, z) - fw.height_at(x, z)) < 0.05


# ------------------------------------------------------------------------------------------------ title

## G.toTitle: the map behind the title, five robots posed in a loose line facing the camera
func to_title() -> void:
	mode = "title"
	FxEnv.mode = "title"
	_reset_level_state()
	var st: Dictionary = fw.player_start
	var pos: Vector3 = st["pos"]
	var yaw: float = st["yaw"]
	var f := Vector3(-sin(yaw), 0, -cos(yaw))
	var r := Vector3(cos(yaw), 0, -sin(yaw))
	for i in 5:
		var off := r * (-5.0 + i * 2.5 + (i % 2) * 0.4) + f * (8.0 + (i % 3) * 2.2 + (1.0 if i == 2 else 0.0))
		var x := pos.x + off.x
		var z := pos.z + off.z
		ai.spawn("crawler", x, z, 0, pos.x - f.x * 4.0, pos.z - f.z * 4.0, {"pose": true, "y": fw.floor_at(x, z)})
	player.global_position = pos
	player.rotation.y = yaw
	player.head.rotation.x = -0.06
	weapons.sim_input = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var has_save := FileAccess.file_exists(InkProfile.SAVE_PATH) and profile.persist
	var d := {"level_name": LEVEL_NAME, "tip": randi() % 5, "slot": null}
	if has_save:
		var pr := profile.progress()
		d["slot"] = {"id": InkProfile.SLOT_ID, "level": map_level(), "player_level": profile.level(), "gems": profile.gems(),
			"xp_frac": float(pr.get("frac", 0.0)), "xp_span": float(pr.get("span", 1.0)), "highest": int(profile.slot.get("highest", 0)),
			"campaign": 1, "saved_ago": _ago(float(profile.slot.get("saved", 0.0)))}
	ui.menus.title(d)


static func _ago(ms: float) -> String:
	if ms <= 0.0:
		return "just now"
	var s := Time.get_unix_time_from_system() - ms / 1000.0
	if s < 90.0:
		return "just now"
	if s < 3600.0:
		return "%d min ago" % int(s / 60.0)
	if s < 86400.0:
		return "%d h ago" % int(s / 3600.0)
	return "%d days ago" % int(s / 86400.0)


func _on_menu(a: String) -> void:
	if mode == "title":
		match a:
			"continue", "play":
				ui.menus.hide_menu()
				start_level()
			"new":
				# a fresh save in the slot (game.js M.on('new'))
				profile.slot = InkSaves.new_slot(InkProfile.SLOT_ID, float(randi()), Time.get_unix_time_from_system() * 1000.0)
				profile.slot["arsenal"] = InkProfile.STARTER_ARSENAL.duplicate()
				profile.slot["loadout"] = InkProfile.STARTER_ARSENAL.duplicate()
				profile.slot["gunTier"] = {}
				InkGunLevel.fill(profile.slot)
				profile.slot["gear"] = InkLoot.migrate_gear(profile.slot["gear"])
				profile.sync_progress()
				profile.save()
				ui.menus.hide_menu()
				start_level()
			"back":
				to_title()


func _on_setting(k: String, v: Variant) -> void:
	settings[k] = v
	profile.backend = InkSaves.save_settings(profile.backend, settings) if profile.persist else profile.backend
	_apply_settings()


func _apply_settings() -> void:
	player.shake_on = bool(settings.get("shake", true))
	player.head_bob_on = bool(settings.get("headBob", true))
	weapons.head_bob = player.head_bob_on
	weapons.shake_setting = player.shake_on
	FxEnv.reduce_flash = bool(settings.get("reduceFlash", false))


# ------------------------------------------------------------------------------------------------ level start

## resetLevelState: robots, effects, projectiles, drops, pickups cleared
func _reset_level_state() -> void:
	ai.clear()
	InkFX.clear()
	weapons.projectiles.clear()
	SkillFX.clear()
	weapons.throwables.clear()
	WeaponDrops.clear()
	weapons.launchers.clear()
	Drops.clear()
	InkStatus.clear()
	pickups.clear()
	Boom.level_start({"theme": fw.look.shim.theme if fw.look.shim != null else {}}, float(map_level()))


## G.startLevel
func start_level() -> void:
	ui.menus.hide_menu()
	mode = "play"
	dead = false
	complete = false
	camp = -1
	_reset_level_state()
	ui.setup(profile, player)
	ui.level_info["level"] = map_level()
	ui.level_info["name"] = LEVEL_NAME
	ui.level_info["zone"] = 1
	ui.level_info["zones"] = areas.size()
	var s := profile.slot
	fx_up = InkUpgrades.effects(s.get("upgrades", {}))
	SkillFX.begin(s.get("skills", {}))
	# G.slot is the profile's slot: the weapons, launchers and gear read it
	for k: String in ["upgrades", "gunTier", "gunRoll", "gunLevel"]:
		if not (s.get(k) is Dictionary):
			s[k] = {}
	for k: String in ["melee", "arsenal", "loadout"]:
		if not (s.get(k) is Array):
			s[k] = []
	if not s.has("rockets"):
		s["rockets"] = 0.0
	if not s.has("meleeSel"):
		s["meleeSel"] = ""
	_grant_cleared()
	InkGunLevel.fill(s)
	weapons.bank.clear()
	weapons.slot = s
	weapons.launchers.slot = s
	weapons.gear.slot = s
	weapons.gear.player = weapons.p
	weapons.grenades = frag_carry() if has_frag() else 0
	_set_ammo_mul()
	apply_loadout()
	var p: Dictionary = weapons.p
	p["maxHp"] = 100.0
	p["health"] = 100.0
	p["vestHp"] = 0.0
	p["lastHurt"] = 99.0
	p["alive"] = true
	# rocket pool, rolled magazines, the rocket-crate budget from the soldiers on the map (launchers.js startLevel)
	var wave: Array = []
	for g: Dictionary in fw.garrisons:
		wave.append([str(g["type"]), 1])
	weapons.launchers.start_level([{"waves": [wave]}])
	_apply_skill_stats(true)
	var first: Variant = s.get("curGun")
	if first == null or not (weapons.ws["guns"] as Dictionary).has(first):
		var ids: Array = (weapons.ws["guns"] as Dictionary).keys()
		ids.sort_custom(func(a: String, b: String) -> bool: return float(InkWeapons.WEAPONS[a].get("slot", 0)) > float(InkWeapons.WEAPONS[b].get("slot", 0)))
		first = ids[0] if not ids.is_empty() else "pip"
	weapons.vm.equip(weapons.ws, first, true)
	var notes := _grant_starter_shield()
	weapons.gear.start_level()
	_sync_defs()
	_top_up()
	run = {"time": 0.0, "kills": 0, "shots": 0, "hits": 0, "coreHits": 0, "deaths": 0, "gems": 0, "retries": RETRIES,
		"started": false, "introT": 0.05 if (smoke or shot_mode) else 2.3, "xp": 0, "g0": InkSkills.gained(s)}
	weapons.run = run
	player.trauma = 0.0
	player.shake = 0.0
	weapons.hitstop = 0.0
	FxEnv.hitstop = 0.0
	FxEnv.trauma = 0.0
	death_t = 0.0
	fail_t = -1.0
	# the player at the drop
	player.spawn_point = fw.player_start["pos"]
	player.respawn()
	player.rotation.y = float(fw.player_start["yaw"])
	player.head.rotation.x = 0.0
	_push_health()
	_place_garrisons()
	hud.reset()
	hud.show_hud(true)
	hud.visible = true
	for n: Array in notes:
		hud.loot(n[0], n[1])
	if s.get("skillsRefunded", false):
		s.erase("skillsRefunded")
		hud.toast("New skill tree: your skill points were refunded (Tab)", 4.0, "note")
	hud.pips(areas.size(), 0, 0)
	if not (smoke or shot_mode):
		ui.intro({"level": map_level(), "name": LEVEL_NAME, "zones": areas.size(), "line": INTRO_LINE}, 2200.0)
	s["level"] = map_level()
	s["owned"] = (s["arsenal"] as Array).duplicate()
	profile.save()
	_hud_level(0)
	_apply_settings()
	_warm_pictures()
	FxEnv.mode = "play"
	FxEnv.level = map_level()
	player.sim_input = shot_mode or smoke
	weapons.sim_input = true      # no shots during the intro hold (game.js: fire && G.run.started)
	if not (shot_mode or smoke):
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	events["start"] = int(events.get("start", 0)) + 1


## the garrisons stand idle at their posts (FarmlandsWorld.garrisons: area, type, x, z, yaw)
func _place_garrisons() -> void:
	posts.clear()
	for g: Dictionary in fw.garrisons:
		var r := ai.spawn_garrison(str(g["type"]), float(g["x"]), float(g["z"]), float(g["yaw"]), int(g["area"]))
		posts.append({"g": g, "area": int(g["area"]), "robot": r, "dead": r == null})


func _on_robot_died(r: EnemyRobot, _paid: bool) -> void:
	for po: Dictionary in posts:
		if not po["dead"] and is_same(po["robot"], r):
			po["dead"] = true
			events["robot_died"] = int(events.get("robot_died", 0)) + 1
			_check_area(int(po["area"]))
			break


## a post is done when its robot is wrecked (or turned rogue by Handy Helpers)
func _post_done(po: Dictionary) -> bool:
	if po["dead"]:
		return true
	var r: EnemyRobot = po["robot"]
	return r == null or not r.on or r.rogue > 0.0


func area_left(i: int) -> int:
	var n := 0
	for po: Dictionary in posts:
		if int(po["area"]) == i and not _post_done(po):
			n += 1
	return n


func areas_cleared() -> int:
	var n := 0
	for i in areas.size():
		if area_left(i) == 0:
			n += 1
	return n


func garrisons_left() -> int:
	var n := 0
	for po: Dictionary in posts:
		if not _post_done(po):
			n += 1
	return n


func _check_area(i: int) -> void:
	if area_left(i) == 0 and not complete:
		var nm := str(areas[i].get("name", "")).capitalize()
		hud.toast("%s cleared · %d of %d camps" % [nm, areas_cleared(), areas.size()], 2.6)
		Sfx.play("hatch")
		profile.save()


## a save that already cleared a level gets what stood at its start (game.js grantCleared); Inkshot's player level
## stands in for the campaign levels cleared (LV - 1)
func _grant_cleared() -> void:
	var s := profile.slot
	var h := profile.level() - 1
	var un: Dictionary = InkData.unlocks()
	if un.has("UNLOCKS"):
		un = un["UNLOCKS"]
	for lv: String in un:
		if int(lv) > h:
			continue
		for id: Variant in un[lv]:
			var def: Variant = InkWeapons.WEAPONS.get(str(id))
			if not (def is Dictionary):
				continue
			if def["cls"] == "melee":
				if not (s["melee"] as Array).has(id):
					(s["melee"] as Array).append(id)
			elif def["cls"] == "grenade":
				s["frag"] = true
			elif weapons.vm.playable(str(id)) and not (s["arsenal"] as Array).has(id):
				(s["arsenal"] as Array).append(id)
	var m: Array = s["melee"]
	if not m.is_empty() and not m.has(s.get("meleeSel", "")):
		s["meleeSel"] = m[m.size() - 1]


## grantStarterShield: a common shield from LV 3 cleared, a vest from LV 5 (LOOT.starters); returns the HUD cards
func _grant_starter_shield() -> Array:
	var g: Dictionary = profile.gear()
	var h := profile.level() - 1
	var notes: Array = []
	for st: Dictionary in InkLoot.T()["starters"]:
		if h < int(st["cleared"]) or g.get(st["flag"], false):
			continue
		g[st["flag"]] = true
		var item: Dictionary = InkLoot.make_item(str(st["type"]), "common", float(st["cleared"]), InkRng.mulberry32(randi()))
		var sl := InkLoot.slot_of(item)
		if InkLoot.add_item(g, item, INF) != null and g.get(sl) == null:
			InkLoot.equip_worn(g, sl, item["id"])
		notes.append([item, str(st["note"])])
	if not notes.is_empty():
		profile.save()
	return notes


func has_frag() -> bool:
	return bool(profile.slot.get("frag", false))


func frag_carry() -> int:
	return int(InkWeapons.WEAPONS["frag"].get("carry", 3)) + SkillFX.grenade_bonus()


## game.js syncArmory + W.setLoadout: the carried guns follow the save's loadout
func apply_loadout() -> void:
	var s := profile.slot
	var mx := profile.loadout_max()
	s["loadout"] = InkLoadout.fix(s["loadout"], s["arsenal"], mx)
	weapons.slot_max = mx
	weapons.loadout.clear()
	for id: Variant in s["loadout"]:
		weapons.loadout.append(str(id))
	weapons._apply_loadout()
	refresh_gear(false)


## IB.Gear.refresh: attachments onto the carried guns, the shield, the vest; the defs follow (weapon_system keeps
## its own def table and would put the plain def back otherwise)
func refresh_gear(fill: bool) -> void:
	weapons.gear.refresh(fill)
	_sync_defs()
	_push_health()


func _sync_defs() -> void:
	for id: String in (weapons.ws["guns"] as Dictionary):
		var d: Dictionary = weapons.ws["guns"][id]["def"]
		d["id"] = id
		weapons.defs[id] = d


func _top_up() -> void:
	for k: String in (weapons.ws["guns"] as Dictionary):
		var g: Dictionary = weapons.ws["guns"][k]
		if InkData.truthy((g["def"] as Dictionary).get("ammo")):
			continue
		g["mag"] = maxf(float(g["mag"]), weapons.vm.mag_size(weapons.ws, g["def"]))
		var r: float = InkWeapons.get_reserve(weapons.ws, g)
		if not is_inf(r):
			InkWeapons.set_reserve(weapons.ws, g, maxf(r, InkWeapons.reserve_of(g["def"])))


## player LV 20+: a third more spare ammo
func _set_ammo_mul() -> bool:
	var k := 1.33 if profile.level() >= 20 else 1.0
	var was := InkWeapons.ammo_mul
	InkWeapons.ammo_mul = k
	return k != was


## applySkillStats(fresh): stat skills on top of the Upgrade Bench; fresh = full health
func _apply_skill_stats(fresh: bool) -> void:
	var p: Dictionary = weapons.p
	var sk: Dictionary = SkillFX.fx
	var hp_was: float = float(p.get("maxHp", 100.0))
	var hurt_by := maxf(0.0, hp_was - float(p.get("health", hp_was)))
	var lv_hp := InkDamage.player_max_hp(float(profile.level()))
	var mx := roundf((float(fx_up.get("maxHp", 100.0)) - 100.0 + lv_hp) * float(sk.get("maxHpMul", 1.0)))
	p["vestHp"] = weapons.gear.vest_hp()
	mx += float(p["vestHp"])
	p["maxHp"] = mx
	p["health"] = mx if fresh else maxf(1.0, minf(mx, mx - hurt_by))
	var st_was: float = player.stamina_max
	player.stamina_secs = 4.0 * float(fx_up.get("staminaMul", 1.0)) * float(sk.get("staminaMul", 1.0))
	player.stamina_max = player.stamina_secs
	player.stamina = player.stamina_max if fresh else minf(player.stamina_max, player.stamina * player.stamina_max / maxf(0.01, st_was))
	player.sprint_speed = base_sprint * float(sk.get("sprintMul", 1.0)) * float(fx_up.get("speedMul", 1.0))
	player.walk_speed = base_walk * float(sk.get("moveMul", 1.0)) * float(fx_up.get("speedMul", 1.0))
	var wf: Dictionary = weapons.ws["fx"]
	weapons.reload_mul = float(fx_up.get("reloadMul", 1.0)) * float(sk.get("reloadMul", 1.0))
	wf["recoilMul"] = float(fx_up.get("recoilMul", 1.0)) * float(sk.get("recoilMul", 1.0))
	wf["torpedo"] = bool(sk.get("torpedo", false))
	wf["spreadMul"] = float(fx_up.get("spreadMul", 1.0)) * float(sk.get("spreadMul", 1.0))
	weapons.mag_mul = float(sk.get("magMul", 1.0))
	weapons.rof_mul = float(sk.get("rateMul", 1.0))
	wf["swapMul"] = float(sk.get("swapMul", 1.0))
	_push_health()


## G.applyProgress: after the field kit (skills, loadout, gear may have changed)
func apply_progress() -> void:
	SkillFX.refresh(profile.slot.get("skills", {}))
	_apply_skill_stats(false)
	apply_loadout()
	_hud_level(0)


func _kit_opened() -> void:
	var am: Array = []
	for id: String in weapons.loadout:
		var g: Variant = (weapons.ws["guns"] as Dictionary).get(id)
		if g is Dictionary:
			am.append({"id": id, "mag": int(g["mag"]), "size": int(weapons.vm.mag_size(weapons.ws, g["def"])), "spare": InkWeapons.get_reserve(weapons.ws, g), "cur": weapons.ws["cur"] == id})
	ui.kit.ammo = am
	ui.kit.max_hp = float(weapons.p.get("maxHp", 100.0))
	_kit_pictures()
	ui.kit.run = {"level": map_level(), "name": LEVEL_NAME, "time": float(run.get("time", 0.0)), "kills": int(run.get("kills", 0)), "retries": int(run.get("retries", 0)), "deaths": int(run.get("deaths", 0))}
	Sfx.play("ui")


## the field kit paints item pictures that are ready when it opens; the ones still being drawn (InkThumbs renders one
## every few frames) appear when the queue is done
func _kit_pictures() -> void:
	if not InkThumbs.busy():
		return
	var t0 := Time.get_ticks_msec()
	while InkThumbs.busy() and Time.get_ticks_msec() - t0 < 20000:
		await get_tree().process_frame
	if ui.kit.is_open:
		ui.kit.render()


## ask InkThumbs for the pictures of every gun and item the player owns, so the field kit and the loot cards open
## with them drawn
func _warm_pictures() -> void:
	if DisplayServer.get_name() == "headless":
		return
	for id: Variant in profile.arsenal():
		var k: String = ui.kit._gun_key(str(id))
		var i := k.find(":")
		if i > 0:
			InkThumbs.pic(k.substr(0, i), k.substr(i + 1))
	for it: Variant in (profile.gear().get("inv", []) as Array):
		var k2: String = ui.kit._gear_key(it)
		var j := k2.find(":")
		if j > 0:
			InkThumbs.pic(k2.substr(0, j), k2.substr(j + 1))


func _kit_closed() -> void:
	apply_progress()
	profile.save()


func _hud_level(gain: int) -> void:
	if _set_ammo_mul() and InkWeapons.ammo_mul > 1.0:
		_top_up()
	hud.level(profile.level(), profile.points(), profile.progress(), gain)


# ------------------------------------------------------------------------------------------------ the frame

## game.js frame / playFrame, the part before the player and the weapons run: hit-stop, intro hold, actions
func _process(dt: float) -> void:
	dt = minf(dt, 0.1)   # game.js frame(): dtRaw = min(0.1, elapsed)
	t_all += dt
	if mode == "boot" or weapons == null:
		return
	if mode == "title":
		_title_frame(dt)
		return
	if mode != "play":
		weapons.frozen = false
		return
	# hit-stop: the simulation stands still while it lasts (G.hitstop; close blasts raise FxEnv.hitstop)
	var hs := maxf(float(weapons.hitstop), FxEnv.hitstop)
	weapons.frozen = hs > 0.0
	if hs > 0.0:
		weapons.hitstop = maxf(0.0, float(weapons.hitstop) - dt)
		FxEnv.hitstop = maxf(0.0, FxEnv.hitstop - dt)
	player.set_physics_process(not weapons.frozen)
	var p: Dictionary = weapons.p
	if _shot_god:
		player.protect = 999.0
	if not bool(run["started"]):
		run["introT"] = float(run["introT"]) - dt
		if float(run["introT"]) <= 0.0:
			run["started"] = true
			weapons.sim_input = shot_mode or smoke
	if run["started"]:
		health_director_tick(dt)
	var alive: bool = player.alive
	var live_input := not (shot_mode or smoke) and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED
	if alive and live_input and not complete:
		if Input.is_action_just_pressed("melee_cycle"):
			cycle_melee()
		if Input.is_action_just_pressed("cloak"):
			SkillFX.try_cloak(_pdict())
		if Input.is_action_just_pressed("interact"):
			use_pressed()
	# the melee weapon on V follows the save's selection (G.meleeId)
	weapons.melee_id = melee_id()
	if weapons.melee_id == "":
		weapons.melee_id = "__none__"
	p["lastHurt"] = float(p.get("lastHurt", 99.0)) + (0.0 if weapons.frozen else dt)


func health_director_tick(dt: float) -> void:
	if not dead and not complete and player.alive:
		pickups.health_director(dt)


## G.meleeId
func melee_id() -> String:
	var m: Array = profile.slot.get("melee", [])
	if m.is_empty():
		return ""
	var sel := str(profile.slot.get("meleeSel", ""))
	return sel if m.has(sel) else str(m[0])


## B: next melee weapon (game.js cycleMelee)
func cycle_melee() -> void:
	var list: Array = profile.slot.get("melee", [])
	if list.size() < 2:
		return
	var i := list.find(melee_id())
	profile.slot["meleeSel"] = list[(i + 1) % list.size()]
	hud.toast("Melee: %s (V)" % InkWeapons.WEAPONS[profile.slot["meleeSel"]]["name"], 1.4, "call")
	Sfx.play("draw")
	events["cycle_melee"] = int(events.get("cycle_melee", 0)) + 1


## E: take the gun on the floor you stand at or look at (updateLoot)
func use_pressed() -> bool:
	var D: Variant = rules.use_target(_pdict())
	if D == null:
		return false
	var ok := WeaponDrops.take(D["d"])
	if ok:
		events["took"] = int(events.get("took", 0)) + 1
	return ok


## one fixed 60 Hz step (called by weapon_system before its projectiles / throwables / launchers): AI.update
func _step(step: float) -> void:
	if mode != "play" or not bool(run.get("started", false)):
		return
	var p: Dictionary = weapons.p
	_aplayer["x"] = float(p.get("x", 0.0)); _aplayer["y"] = float(p.get("y", 0.0)); _aplayer["z"] = float(p.get("z", 0.0))
	_aplayer["vx"] = float(p.get("vx", 0.0)); _aplayer["vz"] = float(p.get("vz", 0.0)); _aplayer["alive"] = player.alive
	_aplayer["knockX"] = 0.0; _aplayer["knockZ"] = 0.0
	_actx["player"] = _aplayer
	_actx["activeZone"] = enemy_world.zone_at(_aplayer["x"], _aplayer["z"])
	_actx["hurt"] = hurt
	_actx["shake"] = player.add_trauma
	_actx["onKill"] = weapons.on_kill
	var t0 := Time.get_ticks_usec()
	ai.update(step, _actx)
	prof["ai_us"] = float(prof["ai_us"]) + Time.get_ticks_usec() - t0
	var kx: float = _aplayer["knockX"]
	var kz: float = _aplayer["knockZ"]
	if kx != 0.0 or kz != 0.0:
		player.velocity += Vector3(kx, 0.0, kz)
	_ground_frags()


# throwables.js bounces frag cans off the floor at y = 0; this map's floor is a terrain: they rest on it
func _ground_frags() -> void:
	var th: Object = weapons.throwables
	for g: Dictionary in th.get("list"):
		if not g["on"]:
			continue
		var gy := world.ground_at(float(g["x"]), float(g["z"])) + 0.15
		if float(g["y"]) < gy:
			g["y"] = gy
			var n: Array = world.bw.ground_normal(float(g["x"]), float(g["z"]))
			th.call("_bounce", g, n[0], n[1], n[2])


func _pdict() -> Dictionary:
	var p: Dictionary = weapons.p
	_pd["x"] = float(p.get("x", 0.0)); _pd["y"] = float(p.get("y", 0.0)); _pd["z"] = float(p.get("z", 0.0))
	_pd["yaw"] = float(p.get("yaw", 0.0)); _pd["alive"] = player.alive and not dead
	_pd["health"] = float(p.get("health", 100.0)); _pd["maxHp"] = float(p.get("maxHp", 100.0))
	_pd["vx"] = float(p.get("vx", 0.0)); _pd["vz"] = float(p.get("vz", 0.0)); _pd["lastHurt"] = float(p.get("lastHurt", 99.0))
	return _pd


func _push_health() -> void:
	var p: Dictionary = weapons.p
	player.max_hp = float(p.get("maxHp", 100.0))
	player.hp = float(p.get("health", 100.0))


## the rest of playFrame, once the player has moved, the weapons have run and the camera is placed
func _late(dt: float) -> void:
	dt = minf(dt, 0.1)   # game.js frame(): dtRaw = min(0.1, elapsed)
	if mode == "title" or mode == "boot":
		return
	var tl0 := Time.get_ticks_usec()
	_late_frame(dt)
	prof["late_us"] = float(prof["late_us"]) + Time.get_ticks_usec() - tl0


func _late_frame(dt: float) -> void:
	var sim_dt: float = 0.0 if weapons.frozen else dt
	var p: Dictionary = weapons.p
	var pd := _pdict()
	FxEnv.player = pd
	if mode == "play":
		if bool(run["started"]):
			InkStatus.update(sim_dt, weapons.on_kill)   # shock / acid damage over time
			if not complete and not dead:
				run["time"] = float(run["time"]) + sim_dt
		# regen: Nanite Welders (bench), Healthy + Tank (skills), campaign level 21+
		if InkData.truthy(fx_up.get("regen")) and player.alive and float(p["lastHurt"]) > 3.0:
			p["health"] = minf(float(p["maxHp"]), float(p["health"]) + float(fx_up["regen"]) * sim_dt)
		SkillFX.regen(p, sim_dt)
		var lrp := InkDamage.level_regen_pct(float(map_level()))
		if lrp > 0.0 and player.alive and float(p["lastHurt"]) > 4.0:
			p["health"] = minf(float(p["maxHp"]), float(p["health"]) + lrp / 100.0 * float(p["maxHp"]) * sim_dt)
		if bool(run["started"]):
			SkillFX.update(sim_dt, weapons.on_kill, p)   # acid pools, wet coats, Undercover timer
		# death sequence
		if dead:
			death_t += dt
			if fail_t < 0.0:
				hud.elim(true, killer.to_upper(), ceili(maxf(0.0, DEATH_T - death_t)), int(run["retries"]))
				if death_t >= DEATH_T:
					respawn()
		if fail_t >= 0.0:
			fail_t += dt
			if fail_t >= 0.9 and mode == "play":
				mode = "fail"
				hud.visible = false
				ui.fail()
		# the camera feel: G.shake from the guns, trauma from the effects (FxEnv.add_trauma) into the player's camera
		player.shake = maxf(player.shake, float(weapons.shake))
		weapons.shake = 0.0
		if FxEnv.trauma > 0.0:
			player.add_trauma(FxEnv.trauma)
			FxEnv.trauma = 0.0
	_push_health()
	Sfx.set_listener(float(p.get("x", 0.0)), float(p.get("z", 0.0)), float(p.get("yaw", 0.0)))
	var feet := player.global_position
	fw.update(dt, cam, feet)
	# render side (game.js order)
	ai.sync(dt)
	ai.update_corpses(dt)
	SkillFX.sync_mesh(t_all)
	pickups.update(dt, t_all)
	Drops.update(dt, t_all, pd)
	WeaponDrops.update(dt, t_all, pd)
	_update_loot(pd)
	var magnet := 2.5 * (1.0 + 0.5 * _up("magnet")) * float(SkillFX.fx.get("magnetMul", 1.0))
	InkFX.update(dt, cam, pd, magnet, collect_gem)
	_skill_hud()
	# the viewmodel draws while alive and not hidden by a full scope (R.render(!G.dead && !G.ws.hidden))
	player.vm.visible = not dead and not bool(weapons.ws.get("hidden", false))
	if mode == "play":
		_feed_hud(dt)
		_camp_tick()
		if not complete and garrisons_left() == 0 and not posts.is_empty() and not dead:
			level_complete()


func _up(id: String) -> float:
	return float((profile.slot.get("upgrades", {}) as Dictionary).get(id, 0.0))


## the E prompt and the floating item cards (updateLoot; wdrops.js peek)
func _update_loot(pd: Dictionary) -> void:
	var live: bool = not (dead or complete or not player.alive) and mode == "play"
	var D: Variant = rules.use_target(pd) if live else null
	if D != null:
		hud.use({"key": "E", "text": D["text"], "sub": D["sub"], "color": D["color"], "gun": D["gun"]})
	else:
		hud.use(null)
	hud.peek("gear", Drops.peek_target(pd) if live else null)
	var wp: WeaponDrops.WDrop = WeaponDrops.peek_target(pd) if live else null
	hud.peek("drop", {"id": wp.id, "tier": wp.tier, "level": wp.level, "roll": wp.roll, "melee": wp.melee, "wx": wp.x, "wy": wp.y + 1.9, "wz": wp.z} if wp != null else null)
	hud.peek_track(cam, player.global_position)


## skillhud.js H.update: the Undercover badge and the cloak look
func _skill_hud() -> void:
	var s := SkillFX.cloak_state()
	var live := mode == "play"
	var on: bool = bool(s.get("active", false)) and live
	var show: bool = bool(s.get("owned", false)) and mode == "play" and not dead
	var el: float = float(s["time"]) - float(s["t"]) if on else 9.0
	var tt: float = s["t"]
	var flick := on and ((el < 0.35 and sin(el * el * 260.0 + el * 40.0) > (el / 0.35) * 1.6 - 0.8) or (tt < 1.0 and sin(tt * 30.0) > 0.2))
	var lit := 1.0 if (on and not flick) else (0.45 if on else 0.0)
	var pulse := sin(Time.get_ticks_msec() * 0.008)
	InkLook.set_cloak(lit, 1.0 + lit * (0.95 + 0.2 * pulse))
	var k := 1.0
	if s["active"]:
		k = tt / maxf(0.01, float(s["time"]))
	elif float(s["cd"]) > 0.0:
		k = 1.0 - float(s["cd"]) / maxf(0.01, float(s["cooldown"]))
	var state := "on" if s["active"] else ("cool" if float(s["cd"]) > 0.0 else "ready")
	var label := ("%ds" % ceili(tt)) if state == "on" else (str(ceili(float(s["cd"]))) if state == "cool" else "UNDERCOVER")
	hud.cloak(state if show else "", k, label)


## the last cleared camp the player stands in becomes the respawn point
func _camp_tick() -> void:
	if dead:
		return
	var p: Dictionary = weapons.p
	var zi := enemy_world.zone_at(float(p["x"]), float(p["z"]))
	if zi >= 0 and zi != camp and area_left(zi) == 0:
		var a: Dictionary = areas[zi]
		var x: float = p["x"]
		var z: float = p["z"]
		if x > float(a["ox"]) and x < float(a["ox"]) + float(a["w"]) and z > float(a["oz"]) and z < float(a["oz"]) + float(a["h"]):
			camp = zi


## the HUD feed of playFrame
func _feed_hud(dt: float) -> void:
	var p: Dictionary = weapons.p
	var ws: Dictionary = weapons.ws
	hud.health(float(p["health"]), float(p["maxHp"]))
	var w: Variant = weapons.vm.current(ws)
	if w != null:
		var id: String = w["id"] if (w as Dictionary).has("id") else str(ws["cur"])
		var res := InkWeapons.get_reserve(ws, w)
		hud.ammo(int(w["mag"]), res)
		var reloading: bool = ws["state"] == "reload"
		hud.weapon({"id": id, "name": rules.name_of(id), "cls": w["def"]["cls"], "level": int(rules.level_of(id)), "mag": int(w["mag"]),
			"magSize": int(weapons.vm.mag_size(ws, w["def"])), "reserve": res, "reloading": reloading,
			"reloadFrac": minf(1.0, float(ws["t"]) / maxf(0.001, float(ws["reloadT"]))) if reloading else 0.0})
	hud.stamina(player.stamina / maxf(0.01, player.stamina_max), player.state == "slide")
	radar_t -= dt
	if radar_t <= 0.0:
		radar_t = 0.1
		var rob: Array = []
		for r in ai.robots:
			if r.on and r.state != "pose":
				rob.append({"x": r.x, "z": r.z, "alert": not (r.rogue > 0.0) and r.state != "idle" and r.state != "spawn", "rogue": r.rogue > 0.0})
		var pk: Array = pickups.radar()
		pk.append_array(Drops.radar())
		pk.append_array(WeaponDrops.radar())
		if weapons.launchers.has_method("radar"):
			pk.append_array(weapons.launchers.radar())
		hud.radar({"px": p["x"], "pz": p["z"], "yaw": p["yaw"], "range": 30.0, "robots": rob, "gates": [], "pickups": pk, "exit": null, "obj": null})
	var mk := melee_id()
	hud.kit(InkWeapons.WEAPONS[mk]["name"] if mk != "" else null, int(weapons.grenades) if has_frag() else -1)
	var sl: Array = []
	for n: Variant in weapons.vm.owned_slots(ws):
		var gid: String = ws["slots"][n]
		sl.append({"slot": int(n), "cls": InkWeapons.WEAPONS[gid]["cls"], "name": InkWeapons.WEAPONS[gid]["name"], "on": gid == ws["cur"]})
	hud.slots(sl)
	var zi := enemy_world.zone_at(float(p["x"]), float(p["z"]))
	var cleared := areas_cleared()
	hud.score(mini(areas.size(), cleared + 1), areas.size(), float(run["time"]), area_left(zi) if zi >= 0 else garrisons_left())
	hud.pips(areas.size(), cleared, cleared)
	hud.gems(profile.gems(), false)
	hud.crosshair(weapons.vm.spread(ws, p), cam.fov, player.sprinting)
	hud.scope(float(ws.get("scopeK", 0.0)))
	ui.level_info["zone"] = mini(areas.size(), cleared + 1)


## the title backdrop: the camera at the drop with a slow drift, the posed robots, the gun in hand
func _title_frame(dt: float) -> void:
	var px := 0.0
	var py := 0.0
	var vp := get_viewport()
	if vp != null:
		var m := vp.get_mouse_position() / vp.get_visible_rect().size
		px = (m.x - 0.5) * 2.0 * 2.0 * PI / 180.0
		py = (m.y - 0.5) * 2.0 * 2.0 * PI / 180.0
	player.head.rotation.x = -0.06 - py * 0.5 + sin(t_all * 0.7) * 0.004
	cam.rotation.y = px * -0.5 + sin(t_all * 0.4) * 0.01
	_aplayer["x"] = player.global_position.x; _aplayer["y"] = 0.0; _aplayer["z"] = player.global_position.z + 30.0
	_aplayer["alive"] = false; _aplayer["vx"] = 0.0; _aplayer["vz"] = 0.0
	ai.update(dt, {"player": _aplayer, "activeZone": -1})
	ai.sync(dt)
	ai.update_corpses(dt)
	fw.update(dt, cam, player.global_position)
	InkFX.update(dt, cam, _pdict(), 0.0, Callable())
	Sfx.set_listener(player.global_position.x, player.global_position.z, player.rotation.y)


# ------------------------------------------------------------------------------------------------ damage, death

## G.hurt(robot, dmg): shield first, the hurt sound, the arc toward the attacker, shake + trauma, the damage flash
func hurt(src: Variant, dmg: float) -> void:
	var p: Dictionary = weapons.p
	if not player.alive or dead or player.protect > 0.0 or complete or mode != "play":
		return
	dmg *= SkillFX.hurt_mul()   # Tank
	var through: float = weapons.gear.absorb(dmg)   # an equipped shield takes it first
	p["health"] = float(p["health"]) - through
	p["lastHurt"] = 0.0
	var sx := float(FxEnv.g(src, "x", p["x"]))
	var sz := float(FxEnv.g(src, "z", p["z"]))
	var proj: bool = InkData.truthy(FxEnv.g(src, "proj", false))
	Sfx.play(("boom" if str(FxEnv.g(src, "type", "")) == "bomber" else "boltHit") if proj else "bite", {"pos": Vector2(sx, sz)})
	if through > 0.0:
		Sfx.play("hurt", {"gain": 0.8})
	# arc pointing toward the attacker
	var dx: float = sx - float(p["x"])
	var dz: float = sz - float(p["z"])
	var yaw: float = p["yaw"]
	var fx := -sin(yaw)
	var fz := -cos(yaw)
	var rx := cos(yaw)
	var rz := -sin(yaw)
	hud.arc(atan2(dx * rx + dz * rz, dx * fx + dz * fz))   # 0 = ahead, + = to the right
	player.shake = maxf(player.shake, 0.5)
	player.add_trauma(minf(0.5, 0.12 + dmg * 0.012))
	hud.damage_flash(minf(1.0, through / 30.0))
	player.since_hit = 0.0
	events["hurt"] = int(events.get("hurt", 0)) + 1
	_push_health()
	if float(p["health"]) <= 0.0:
		die(src)


## die(robot): the player is down; 3 s elimination, then respawn (no retries left: the fail screen)
func die(src: Variant) -> void:
	var p: Dictionary = weapons.p
	p["health"] = 0.0
	player.hp = 0.0
	player.alive = false
	player.dead_t = 0.0
	dead = true
	death_t = 0.0
	run["deaths"] = int(run["deaths"]) + 1
	run["retries"] = int(run["retries"]) - 1
	var nm := str(FxEnv.g(src, "killer", ""))
	if nm == "":
		var row: Variant = InkData.enemies().get(str(FxEnv.g(src, "type", "")))
		nm = str((row as Dictionary).get("name", "Robot")) if row is Dictionary else "Robot"
	killer = nm
	died_area = enemy_world.zone_at(float(p["x"]), float(p["z"]))
	events["died"] = int(events.get("died", 0)) + 1
	if int(run["retries"]) < 0:
		fail_t = 0.0
		player.sim_input = true
		weapons.sim_input = true
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		return
	hud.elim(true, killer.to_upper(), 3, int(run["retries"]))


## respawn(): at the drop or the last camp cleared, 2 s protection, full health, guns refilled, shield full; the
## robots of the area the player died in go back to their posts at full health
func respawn() -> void:
	hud.elim(false)
	var at: Dictionary = area_spawn[camp] if camp >= 0 and camp < area_spawn.size() else {"pos": fw.player_start["pos"], "yaw": fw.player_start["yaw"]}
	player.spawn_point = at["pos"]
	player.respawn()
	player.rotation.y = float(at["yaw"])
	player.head.rotation.x = 0.0
	var p: Dictionary = weapons.p
	p["health"] = p["maxHp"]
	p["alive"] = true
	dead = false
	_reset_area(died_area)
	weapons.vm.refill(weapons.ws)
	weapons.gear.fill_shield()
	_push_health()
	events["respawn"] = int(events.get("respawn", 0)) + 1


## the robots of fight area i that are still standing go back to their posts, idle, at full health
func _reset_area(i: int) -> void:
	if i < 0:
		return
	for po: Dictionary in posts:
		if int(po["area"]) != i or _post_done(po):
			continue
		var r: EnemyRobot = po["robot"]
		var g: Dictionary = po["g"]
		ai.release_token(r)
		r.hp = r.maxHp
		r.x = float(g["x"]); r.z = float(g["z"]); r.yaw = float(g["yaw"])
		r.vx = 0.0; r.vz = 0.0; r.kx = 0.0; r.kz = 0.0; r.flash = 0.0; r.blind = 0.0; r.alert = 0.0
		r.fy = enemy_world.floor_at(r.x, r.z, enemy_world.ground_at(r.x, r.z) + EnemyAI.STEP_UP)
		r.gy = r.fy; r.fvy = 0.0; r.hop = 0.0; r.landY = r.fy
		if r.v.get("flying", false):
			r.ceil = ai.fly_ceil(r); r.y = ai.fly_y(r)
		else:
			r.y = r.gy
		r.wx = r.x; r.wz = r.z; r.wanderT = randf() * 2.0
		r.seesPlayer = false; r.lost = 0.0
		r.postX = r.x; r.postZ = r.z
		InkStatus.clear_robot(r)
		ai.set_state(r, "idle")


## onKill(r): the rest of game.js onKill after weapon_system.on_kill (kills, Surge Up, HUD kill mark, crunch,
## launchers, Overcharge): XP, gems, the kill feed, ammo / health boxes, Leech, the loot and gun drops
func _on_kill(r: Variant) -> void:
	var type := str(FxEnv.g(r, "type", ""))
	var kx := InkSkills.kill_xp(type, float(map_level()))
	run["xp"] = int(run.get("xp", 0)) + kx
	add_xp(kx)
	var row: Variant = InkData.enemies().get(type)
	var drop: Dictionary = InkGems.robot_drop(type, float(map_level()), _up("press"))
	var rx := float(FxEnv.g(r, "x"))
	var rz := float(FxEnv.g(r, "z"))
	var gy := float(FxEnv.g(r, "fy", 0.0)) + 0.4   # from the floor the robot stood on
	var zone := int(FxEnv.g(r, "zone", -1))
	for k: String in ["chip", "shard", "core"]:
		for n in int(drop.get(k, 0)):
			InkFX.drop_gem(k, rx, gy, rz, zone)
	var w: Variant = weapons.vm.current(weapons.ws)
	var cls := str(weapons.last_kill_cls) if str(weapons.last_kill_cls) != "" else (str(w["def"]["cls"]) if w != null else "pistol")
	hud.feed(cls, str((row as Dictionary).get("name", type)) if row is Dictionary else type, int(drop.get("total", 0)))
	weapons.last_kill_cls = ""
	var p: Dictionary = weapons.p
	if randf() < 0.2:
		pickups.spawn("ammo", rx, rz)
	elif float(p["health"]) < float(p["maxHp"]) * 0.4 and randf() < 0.25:
		pickups.spawn("health", rx, rz, float(FxEnv.g(r, "fy", FxEnv.g(r, "y", 0.0))))
	if InkData.truthy(fx_up.get("leech")):
		p["health"] = minf(float(p["maxHp"]), float(p["health"]) + float(fx_up["leech"]))
	Drops.on_kill(r, {"level": map_level(), "cleared": profile.level() - 1})   # ~5 % loot drop
	rules.roll(r)                                                               # gun drops (soldiers 24 %, the others 5 %)
	if not WeaponsEnv.has("WeaponDrops", "roll_launcher"):
		rules.roll_launcher(r)                                                  # launcher drops (levels 14+)
	if type == "blader" and not WeaponsEnv.has("WeaponDrops", "melee"):
		rules.melee(r, str(FxEnv.g(r, "weaponId", "")))                         # the blade bot's own melee weapon
	events["kill"] = int(events.get("kill", 0)) + 1


## collectGem(kind)
func collect_gem(kind: String) -> void:
	var v: int = int(InkGems.VALUES.get(kind, 1))
	run["gems"] = int(run.get("gems", 0)) + v
	profile.slot["gems"] = profile.gems() + v
	profile.dirty = true
	hud.gems(profile.gems(), true)
	Sfx.gem()
	events["gem"] = int(events.get("gem", 0)) + 1


## addXp(n): a level-up raises max health at once (the gain is healed), pays skill points, toasts and saves
func add_xp(n: int) -> void:
	if n <= 0:
		return
	var before := profile.level()
	var bag0 := InkLoot.bag_cap(float(before))
	var up := profile.add_xp(n)
	if up > 0:
		var pts := InkSkills.earned(up - 1) - InkSkills.earned(before - 1)
		var p: Dictionary = weapons.p
		var hp0: float = float(p.get("maxHp", 100.0))
		_apply_skill_stats(false)
		p["health"] = minf(float(p["maxHp"]), float(p["health"]) + maxf(0.0, float(p["maxHp"]) - hp0))
		var bag1 := InkLoot.bag_cap(float(up))
		hud.toast("LEVEL UP · LV %d · max health %d%s%s" % [up, roundi(float(p["maxHp"])), (" · +%d skill point%s (Tab)" % [pts, "s" if pts > 1 else ""]) if pts > 0 else "", (" · bag %d" % bag1) if bag1 > bag0 else ""], 3.2)
		Sfx.play("hatch")
		profile.save()
		_push_health()
	_hud_level(n)


# ------------------------------------------------------------------------------------------------ end of the level

## levelComplete: every garrison is cleared
func level_complete() -> void:
	complete = true
	Sfx.play("hatch")
	var res := _bank_level()
	profile.save()
	hud.dim(0.0)
	events["complete"] = int(events.get("complete", 0)) + 1
	await get_tree().create_timer(1.2).timeout
	mode = "results"
	FxEnv.mode = "results"
	player.sim_input = true
	weapons.sim_input = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	ui.kit.set_profile(null)
	ui.results(res)


## bankLevel: clear bonus, no-death bonus, the clear XP, stats
func _bank_level() -> Dictionary:
	var L := map_level()
	var s := profile.slot
	var robots: int = run["gems"]
	var clear := int(InkGems.clear_bonus(float(L)))
	var nd := InkGems.no_death_bonus(float(robots)) if int(run["deaths"]) == 0 else 0
	s["gems"] = profile.gems() + clear + nd
	var g0: int = run["g0"]
	var cx := InkSkills.clear_xp(float(L))
	run["xp"] = int(run["xp"]) + cx
	add_xp(cx)
	var g1 := InkSkills.gained(s)
	if not (s.get("stats") is Dictionary):
		s["stats"] = {}
	var st: Dictionary = s["stats"]
	st["kills"] = int(st.get("kills", 0)) + int(run["kills"])
	st["deaths"] = int(st.get("deaths", 0)) + int(run["deaths"])
	st["time"] = int(st.get("time", 0)) + roundi(float(run["time"]))
	st["coreHits"] = int(st.get("coreHits", 0)) + int(run["coreHits"])
	if not (s.get("best") is Dictionary):
		s["best"] = {}
	var key := str(L)
	if not (s["best"] as Dictionary).has(key) or float(run["time"]) < float(s["best"][key]):
		s["best"][key] = roundi(float(run["time"]))
	s["owned"] = (s["arsenal"] as Array).duplicate()
	var hits: int = run["hits"]
	return {"time": run["time"], "kills": run["kills"], "corePct": roundi(float(run["coreHits"]) / float(hits) * 100.0) if hits > 0 else 0, "deaths": run["deaths"],
		"gemsRobots": robots, "gemsClear": clear, "gemsNoDeath": nd, "gemsTotal": robots + clear + nd,
		"playerLevel": InkSkills.player_level(g1), "levelUp": InkSkills.player_level(g1) - InkSkills.player_level(g0) > 0,
		"pointsUp": InkSkills.earned(g1) - InkSkills.earned(g0), "xp": run["xp"], "xpClear": cx}


func restart() -> void:
	_reload(true)


func _reload(skip: bool) -> void:
	if profile != null:
		profile.save()
	skip_title = skip
	get_tree().paused = false
	get_tree().reload_current_scene()


func _exit_tree() -> void:
	# static hooks must not outlive this level (fx.md: a lambda left in a static hook corrupts the heap at exit)
	Drops.collect_hook = Callable()
	Drops.free_spot_hook = Callable()
	WeaponDrops.take_hook = Callable()
	Boom.explode_hook = Callable()
	FxEnv.light_sampler = Callable()
	FxEnv.world = null
	FxEnv.ai = null
	FxEnv.camera = null
	FxEnv.player = {}
	WeaponsEnv.world = null
	WeaponsEnv.ai = null
	WeaponsEnv.hud = null
	WeaponsEnv.hurt = Callable()
	EnemyEnv.projectiles = null
	if weapons != null and is_instance_valid(weapons):
		weapons.step_hook = Callable()
		weapons.kill_hook = Callable()
		weapons.dmg_mul_hook = Callable()
	if enemy_world != null:
		enemy_world.close()


# ------------------------------------------------------------------------------------------------ shot mode

## Screenshot presets of the running level (--shot=a,b --out=dir): each places the player and the camera, sets up
## a moment, waits for it, saves <out>/level-<name>.png
const SHOTS := ["drop", "village", "fight", "firing", "explosion", "loot", "fieldkit", "pause", "factory", "relay"]


func _run_shots(names: PackedStringArray, out: String) -> void:
	if out == "":
		out = OS.get_user_data_dir().path_join("shots")
	DirAccess.make_dir_recursive_absolute(out)
	_demo_profile()
	start_level()
	run["introT"] = 0.0
	await _frames(4)
	_shot_god = true
	for nm in names:
		var n := String(nm).strip_edges()
		if n == "":
			continue
		print("level shot: ", n)
		await _shot(n, out)
	print("level shots done")


func _save(out: String, n: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var path := out.path_join("level-%s.png" % n)
	img.save_png(path)
	print("level shot saved ", path)


## stand the player at (x, z) looking toward (tx, tz) (pitch in radians)
func _place(x: float, z: float, tx: float, tz: float, pitch := 0.0) -> void:
	var y := fw.floor_at(x, z) + 0.05
	player.global_position = Vector3(x, y, z)
	player.velocity = Vector3.ZERO
	player.rotation.y = atan2(x - tx, z - tz)
	player.head.rotation.x = pitch
	player.spawn_point = player.global_position


func _shot(n: String, out: String) -> void:
	ui.menus.hide_menu()
	if ui.kit.is_open:
		ui.kit.close()
	get_tree().paused = false
	hud.visible = true
	var A: Dictionary = fw.anchors
	match n:
		"drop":
			var st: Dictionary = fw.player_start
			_place(st["pos"].x, st["pos"].z, A["FACTORY"].x, A["FACTORY"].z, 0.02)
			await _frames(30)
		"village":
			var v: Vector3 = A["VILLAGE"]
			var vs := _open_spot(v.x + 8.0, v.z + 24.0)
			_place(vs.x, vs.y, v.x, v.z, -0.04)
			await _frames(30)
		"factory":
			var f: Vector3 = A["FACTORY"]
			_place(f.x + 18.0, f.z + 48.0, f.x, f.z, 0.05)
			await _frames(30)
		"relay":
			var rl: Vector3 = A["RELAY"]
			_place(rl.x - 30.0, rl.z + 22.0, rl.x, rl.z, 0.02)
			await _frames(30)
		"fight", "firing":
			# a robot and a trooper at about 8 m, awake, on open flat ground; nothing else awake
			_quiet()
			var fs := _flat_spot()
			var yaw: float = fs["yaw"]
			var pos: Vector2 = fs["pos"]
			_place(pos.x, pos.y, pos.x - sin(yaw), pos.y - cos(yaw), -0.05)
			var f := Vector3(-sin(yaw), 0, -cos(yaw))
			var r := Vector3(cos(yaw), 0, -sin(yaw))
			var a := Vector3(pos.x, 0, pos.y) + f * 7.5 - r * 1.9
			var b := Vector3(pos.x, 0, pos.y) + f * 8.5 + r * 1.9
			var face := atan2(-f.x, -f.z)
			var g1 := ai.spawn_garrison("gunner", a.x, a.z, face, -2, {"state": "alert", "leash": 1.0})
			var g2 := ai.spawn_garrison("soldier", b.x, b.z, face, -2, {"state": "alert", "leash": 1.0})
			await _frames(40)
			if n == "firing":
				# the trigger held on full auto, saved on frame 6 (as reference/shots/vfx/tracer-rifle-f6)
				var tgt: EnemyRobot = g2 if g2 != null else g1
				var fr := -1
				for k in 60:
					if tgt != null and tgt.on:
						_aim_at(Vector3(tgt.x, tgt.y + 1.0, tgt.z))
					if weapons.fire() and fr < 0:
						fr = 0
					if fr >= 0:
						fr += 1
						if fr >= 6:
							break
					await get_tree().process_frame
			else:
				_aim_at(Vector3((a.x + b.x) * 0.5, fw.height_at((a.x + b.x) * 0.5, (a.z + b.z) * 0.5) + 0.9, (a.z + b.z) * 0.5))
				await _frames(2)
			await _save(out, n)
			for rr: EnemyRobot in [g1, g2]:
				if rr != null and rr.on:
					ai.kill(rr, null, true)
			await _frames(30)
			return
		"explosion":
			# the standard blast (IB.Projectiles.explode(x, 0.45, z, R 3, bomber), as the reference), 12 m ahead, frame 9
			_quiet()
			var fs2 := _flat_spot()
			var yaw2: float = fs2["yaw"]
			var pos2: Vector2 = fs2["pos"]
			_place(pos2.x, pos2.y, pos2.x - sin(yaw2), pos2.y - cos(yaw2), -0.08)
			await _frames(20)
			var ex := Vector3(pos2.x - sin(yaw2) * 12.0, 0.0, pos2.y - cos(yaw2) * 12.0)
			ex.y = fw.height_at(ex.x, ex.z)
			# the reference is a level-1 blast: the same effect intensity here (Boom.level_start sets it from the level)
			Boom.level_start({"theme": fw.look.shim.theme}, 1.0)
			weapons.projectiles.explode(ex.x, ex.y + 0.45, ex.z, 3.0, 0.0, 0.0, {"type": "bomber", "x": ex.x, "z": ex.z})
			await _frames(5)
			await _save(out, "explosion-f5")
			await _frames(3)
			await _save(out, "explosion-f9")
			await _frames(6)
			await _save(out, "explosion-f16")
			Boom.level_start({"theme": fw.look.shim.theme}, float(map_level()))
			return
		"loot":
			_quiet()
			var fs3 := _flat_spot()
			var yaw3: float = fs3["yaw"]
			var pos3: Vector2 = fs3["pos"]
			_place(pos3.x, pos3.y, pos3.x - sin(yaw3), pos3.y - cos(yaw3), -0.25)
			var fw3 := Vector2(-sin(yaw3), -cos(yaw3))
			var rt3 := Vector2(cos(yaw3), -sin(yaw3))
			var gpos := pos3 + fw3 * 3.4 - rt3 * 1.2
			var wpos := pos3 + fw3 * 4.6 + rt3 * 1.4
			var it: Dictionary = InkLoot.make_item("shield", "epic", float(map_level()), InkRng.mulberry32(5))
			Drops.spawn(it, gpos.x, gpos.y, fw.floor_at(gpos.x, gpos.y))
			WeaponDrops.spawn("buzz", "purple", wpos.x, wpos.y, false, fw.floor_at(wpos.x, wpos.y), map_level())
			await _frames(40)
			# the gun card: look at it from within reach
			_place(pos3.x + fw3.x * 2.4 + rt3.x * 0.6, pos3.y + fw3.y * 2.4 + rt3.y * 0.6, wpos.x, wpos.y, -0.3)
			await _frames(20)
		"perf", "perf_village":
			# the busiest views with ~10 robots awake round the player: draw calls, primitives, CPU per frame
			var v2: Vector3 = A["VILLAGE"] if n == "perf_village" else fw.player_start["pos"]
			var sp := _open_spot(v2.x + (24.0 if n == "perf_village" else 0.0), v2.z + (30.0 if n == "perf_village" else -6.0))
			_place(sp.x, sp.y, A["FACTORY"].x if n == "perf" else v2.x, A["FACTORY"].z if n == "perf" else v2.z, 0.0)
			var types := ["gunner", "soldier", "crawler", "drone", "soldier", "grenadier", "gunner", "rocketeer", "crawler", "soldier"]
			var extra: Array = []
			for k in types.size():
				var ang := -PI * 0.5 + PI * k / float(types.size() - 1)
				var dist := 12.0 + 3.0 * (k % 3)
				var yaw0 := player.rotation.y
				var fx0 := -sin(yaw0 + ang * 0.6)
				var fz0 := -cos(yaw0 + ang * 0.6)
				var rr2 := ai.spawn_garrison(types[k], sp.x + fx0 * dist, sp.y + fz0 * dist, 0.0, -2, {"state": "alert"})
				if rr2 != null:
					extra.append(rr2)
			player.protect = 999.0
			await _frames(60)
			var frames := 120
			var draws := 0.0
			var prims := 0.0
			var proc := 0.0
			var t0 := Time.get_ticks_usec()
			prof["ai_us"] = 0.0
			prof["late_us"] = 0.0
			for k in frames:
				player.protect = 999.0
				await get_tree().process_frame
				draws += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
				prims += Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)
				proc += Performance.get_monitor(Performance.TIME_PROCESS)
			var wall := (Time.get_ticks_usec() - t0) / 1000.0 / frames
			print("level perf %s: robots awake %d, draw calls %.0f, primitives %.2f M, process (CPU) %.2f ms, AI.update %.2f ms, late frame (AI.sync, fx, HUD) %.2f ms, wall frame %.1f ms (software rendering)" % [n, extra.size(), draws / frames, prims / frames / 1e6, proc / frames * 1000.0, float(prof["ai_us"]) / frames / 1000.0, float(prof["late_us"]) / frames / 1000.0, wall])
			await _save(out, n)
			for rr3: EnemyRobot in extra:
				if rr3.on:
					ai.kill(rr3, null, true)
			player.protect = 0.0
			await _frames(20)
			return
		"fieldkit":
			ui.kit.open(0)
			await _frames(10)
			while InkThumbs.busy():
				await get_tree().process_frame
			await _frames(10)
		"pause":
			ui.pause_game()
			await _frames(20)
			await _save(out, n)
			ui.resume_game()
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			return
		_:
			push_warning("level shot: unknown preset " + n)
			return
	await _save(out, n)
	if n == "fieldkit":
		ui.kit.close()
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE


## shot staging: no robots, no effects or ink left on screen from the moment before
func _quiet() -> void:
	ai.clear()
	posts.clear()
	InkFX.clear()
	InkStatus.clear()
	weapons.projectiles.clear()
	Drops.clear()
	WeaponDrops.clear()
	pickups.clear()
	hud.damage_flash(0.0)
	var p: Dictionary = weapons.p
	p["health"] = p["maxHp"]
	weapons.gear.fill_shield()


## a spot on open, nearly flat ground with 16 m clear ahead, in the fields / drop / evac / village areas
func _flat_spot() -> Dictionary:
	for ai_i: int in [1, 0, 6, 2]:
		var a: Dictionary = areas[ai_i]
		var cx := float(a["ox"]) + float(a["w"]) * 0.5
		var cz := float(a["oz"]) + float(a["h"]) * 0.5
		for r in range(0, 48, 3):
			for k in (1 if r == 0 else 16):
				var x := cx + cos(TAU * k / 16.0) * r
				var z := cz + sin(TAU * k / 16.0) * r
				for yaw: float in [0.0, PI * 0.5, -PI * 0.5, PI]:
					var g0 := fw.height_at(x, z)
					var ok := true
					var d := 0.0
					while d <= 16.0 and ok:
						var tx := x - sin(yaw) * d
						var tz := z - cos(yaw) * d
						for side: float in [-3.0, 0.0, 3.0]:
							var sx := tx + cos(yaw) * side
							var sz := tz - sin(yaw) * side
							if not enemy_world.is_open(ai_i, sx, sz) or absf(fw.height_at(sx, sz) - g0) > 0.7 or absf(fw.floor_at(sx, sz) - fw.height_at(sx, sz)) > 0.05:
								ok = false
						d += 2.0
					if ok:
						return {"pos": Vector2(x, z), "yaw": yaw}
	return {"pos": Vector2(fw.player_start["pos"].x, fw.player_start["pos"].z), "yaw": 0.0}


func _aim_at(t: Vector3) -> void:
	var e := cam.global_position
	var d := t - e
	player.rotation.y = atan2(-d.x, -d.z)
	player.head.rotation.x = atan2(d.y, Vector2(d.x, d.z).length())


## an open spot near (x, z) in the nearest fight area (no boxes within 1 m), as a Vector2 (x, z)
func _open_spot(x: float, z: float) -> Vector2:
	var zi := maxi(0, enemy_world.zone_at(x, z))
	for r in range(0, 40, 2):
		for k in (1 if r == 0 else 16):
			var tx := x + cos(TAU * k / 16.0) * r
			var tz := z + sin(TAU * k / 16.0) * r
			var ok := true
			for d in [0.0, 4.0, 8.0, 10.0]:
				if not _clear_spot(zi, tx, tz - d):
					ok = false
			if ok:
				return Vector2(tx, tz)
	return Vector2(x, z)


## the shot runner's profile: a levelled player with gear, guns and skills (not saved)
func _demo_profile() -> void:
	var s := profile.slot
	s["xp"] = InkSkills.xp_for_level(10.0) + 140
	profile.sync_progress()
	s["gems"] = 265
	for g: Array in [["handcannon", "green"], ["buzz", "blue"], ["triplet", "purple"]]:
		if not (s["arsenal"] as Array).has(g[0]):
			(s["arsenal"] as Array).append(g[0])
		s["gunTier"][g[0]] = g[1]
		s["gunLevel"][g[0]] = 7.0
	s["loadout"] = ["rivet", "buzz", "pip"]
	s["skills"] = {"overload": 2, "heavyink": 1, "rapid": 1}
	var rng := InkRng.mulberry32(7)
	var gear: Dictionary = profile.gear()
	for t: Array in [["shield", "rare"], ["armor", "rare"], ["grip", "common"], ["scope", "rare"], ["mag", "epic"], ["acid", "legendary"]]:
		InkLoot.add_item(gear, InkLoot.make_item(t[0], t[1], 10.0, rng), 40.0)
	InkLoot.equip_worn(gear, "shield", gear["inv"][0]["id"])
	InkLoot.equip_worn(gear, "armor", gear["inv"][1]["id"])
	gear["starter"] = true
	gear["starterVest"] = true
