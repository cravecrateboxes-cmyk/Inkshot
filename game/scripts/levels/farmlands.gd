extends Node3D
## Farmlands, greybox operation: "Destroy the robot factory".
## Open valley ringed by hills. Three ways to the factory: the main road, the east ridge (radio relay)
## and the west windmill gully. Optional job: destroy the relay to cap the alarm. Cards after each job.

const PLAYER := preload("res://scenes/player.tscn")
const ENEMY := preload("res://scripts/enemies/enemy.gd")
const TERRAIN := preload("res://scripts/world/terrain.gd")
const DESTRUCTIBLE := preload("res://scripts/run/destructible.gd")
const ALARM := preload("res://scripts/run/alarm.gd")
const CARDS := preload("res://scripts/run/cards.gd")
const BOLT := preload("res://scripts/run/bolt.gd")

const DROP := Vector3(0, 0, 165)
const VILLAGE := Vector3(-45, 0, 45)
const RELAY := Vector3(105, 0, 10)
const FACTORY := Vector3(0, 0, -95)
const WINDMILLS := Vector3(-115, 0, -25)
const EVAC := Vector3(-70, 0, 125)
const BOUNDARY := 190.0

var terrain: TERRAIN
var player: CharacterBody3D
var alarm: Node
var cards: CanvasLayer
var bolt: Node
var stage := "approach"         ## approach -> evac -> done
var cores_left := 3
var relay_done := false
var kills := 0
var timer := 0.0
var hud: InkHud                 ## scripts/ui/hud.gd (Inkbolt HUD)
var loot: LootManager           ## scripts/loot/loot_manager.gd (XP, drops, pickups, gear)
var profile: InkProfile         ## persistent progress (user://inkshot_save.json)
var kit: FieldKit               ## scripts/ui/field_kit.gd (TAB)
var shot_mode := false
var evac_marker: Node3D
var mat_block: StandardMaterial3D
var mat_wood: StandardMaterial3D
var mat_metal: StandardMaterial3D
var mat_roof: StandardMaterial3D


func _ready() -> void:
	_env()
	_mats()
	terrain = TERRAIN.new()
	for p in [[VILLAGE, 32.0], [RELAY, 10.0], [FACTORY, 42.0], [WINDMILLS, 22.0], [DROP, 10.0], [EVAC, 12.0]]:
		terrain.add_pad(Vector3(p[0].x, NAN, p[0].z), p[1])
	terrain.add_path(Vector2(DROP.x, DROP.z), Vector2(VILLAGE.x, VILLAGE.z), 7.0)
	terrain.add_path(Vector2(VILLAGE.x, VILLAGE.z), Vector2(FACTORY.x, FACTORY.z + 30), 7.0)
	terrain.add_path(Vector2(DROP.x, DROP.z), Vector2(RELAY.x, RELAY.z), 4.0)
	terrain.add_path(Vector2(VILLAGE.x, VILLAGE.z), Vector2(WINDMILLS.x, WINDMILLS.z), 4.0)
	terrain.settle_pads()
	add_child(terrain)
	terrain.build()
	_build_village()
	_build_relay()
	_build_factory()
	_build_windmills()
	_scatter()
	alarm = ALARM.new()
	add_child(alarm)
	alarm.reinforce.connect(_on_reinforce)
	cards = CARDS.new()
	add_child(cards)
	cards.picked.connect(func(c): CARDS.apply(c, player); _toast("CARD: " + String(c.name)))
	_bake_nav()
	_spawn_enemies()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			shot_mode = true
	profile = InkProfile.new(not shot_mode)
	profile.load_or_new()
	if shot_mode and OS.get_cmdline_user_args().has("--demo"):
		_demo_profile()
	player = PLAYER.instantiate()
	player.player_level = profile.level()
	var ids: Array[String] = []
	for id in profile.loadout():
		ids.append(str(id))
	ids.append_array(["frag", "dagger"])
	player.start_weapons = ids
	add_child(player)
	player.global_position = _ground(DROP) + Vector3.UP * 0.5
	player.spawn_point = player.global_position
	player.rotation.y = 0.0
	player.state_changed.connect(_on_player_state)
	bolt = BOLT.new()
	add_child(bolt)
	bolt.setup(player)
	if cards.has("bolt_link"):
		bolt.rate *= 1.4
	_hud()
	_toast("OPERATION: COLD IRON\nDestroy the robot factory to the north")
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--shot="):
			_shot(a.substr(7))


func _ground(p: Vector3) -> Vector3:
	return Vector3(p.x, terrain.height_at(p.x, p.z), p.z)


# ---------------------------------------------------------------- world

func _env() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.32, 0.58, 0.9)
	sm.sky_horizon_color = Color(0.8, 0.86, 0.92)
	sm.ground_horizon_color = Color(0.7, 0.74, 0.7)
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.7
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.fog_enabled = true
	env.fog_light_color = Color(0.8, 0.86, 0.92)
	env.fog_density = 0.0016
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, -30, 0)
	sun.light_energy = 1.45
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 180.0
	add_child(sun)


func _mk(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.9
	return m


func _mats() -> void:
	mat_block = _mk(Color(0.75, 0.74, 0.72))
	mat_wood = _mk(Color(0.62, 0.32, 0.22))
	mat_metal = _mk(Color(0.45, 0.48, 0.55))
	mat_roof = _mk(Color(0.3, 0.3, 0.34))


func box(pos: Vector3, size: Vector3, mat: Material, rot_deg := Vector3.ZERO) -> StaticBody3D:
	var b := StaticBody3D.new()
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	b.add_child(mi)
	b.add_child(cs)
	b.position = pos
	b.rotation_degrees = rot_deg
	add_child(b)
	return b


## Box standing on the terrain at x,z (pos.y is the offset of its base above the ground).
func gbox(x: float, z: float, size: Vector3, mat: Material, base := 0.0, yaw := 0.0) -> StaticBody3D:
	var g := terrain.height_at(x, z)
	return box(Vector3(x, g + base + size.y * 0.5, z), size, mat, Vector3(0, yaw, 0))


func cylinder(x: float, z: float, r: float, h: float, mat: Material, base := 0.0) -> StaticBody3D:
	var b := StaticBody3D.new()
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = r
	cm.bottom_radius = r
	cm.height = h
	mi.mesh = cm
	mi.material_override = mat
	var cs := CollisionShape3D.new()
	var sh := CylinderShape3D.new()
	sh.radius = r
	sh.height = h
	cs.shape = sh
	b.add_child(mi)
	b.add_child(cs)
	b.position = Vector3(x, terrain.height_at(x, z) + base + h * 0.5, z)
	add_child(b)
	return b


func _build_village() -> void:
	var v := VILLAGE
	# Barn (wall-run sides), farmhouse, silo with a sniper perch, fences and hay cover.
	gbox(v.x - 8, v.z - 6, Vector3(16, 9, 22), mat_wood)
	gbox(v.x - 8, v.z - 6, Vector3(17, 1.2, 23), mat_roof, 9.0)
	gbox(v.x + 14, v.z + 8, Vector3(10, 6, 9), mat_block)
	gbox(v.x + 14, v.z + 8, Vector3(11, 1, 10), mat_roof, 6.0)
	cylinder(v.x + 6, v.z - 18, 3.0, 16.0, mat_metal)
	gbox(v.x + 6, v.z - 18, Vector3(4.5, 0.5, 4.5), mat_metal, 16.0)
	for i in 6:
		gbox(v.x - 20 + i * 7, v.z + 22, Vector3(6, 1.2, 0.3), mat_wood)
	for o in [Vector2(4, 4), Vector2(-2, 14), Vector2(18, -6), Vector2(-20, 6), Vector2(10, 18)]:
		gbox(v.x + o.x, v.z + o.y, Vector3(2.4, 1.4, 1.6), _mk(Color(0.85, 0.75, 0.4)))


func _build_relay() -> void:
	var g := _ground(RELAY)
	var r := DESTRUCTIBLE.new()
	r.label_text = "RADIO RELAY"
	r.max_hp = 700.0
	r.size = Vector3(1.6, 9.0, 1.6)
	r.color = Color(0.85, 0.2, 0.2)
	add_child(r)
	r.global_position = g
	r.destroyed.connect(func(_n): _relay_destroyed())
	gbox(RELAY.x - 5, RELAY.z + 4, Vector3(4, 2.5, 4), mat_block)
	gbox(RELAY.x + 6, RELAY.z - 3, Vector3(3, 1.2, 1.2), mat_block)


func _build_factory() -> void:
	var f := FACTORY
	# Main hall (open front), yard walls with gaps, conveyor gantry, smokestacks: the north landmark.
	gbox(f.x, f.z - 18, Vector3(46, 16, 18), mat_metal)
	gbox(f.x, f.z - 18, Vector3(48, 1.5, 20), mat_roof, 16.0)
	for x in [-18.0, 18.0]:
		cylinder(f.x + x, f.z - 24, 2.5, 34.0, mat_roof, 0.0)
	for s in [-1.0, 1.0]:
		gbox(f.x + s * 26, f.z + 2, Vector3(1.2, 4, 26), mat_block)
		gbox(f.x + s * 14, f.z + 16, Vector3(18, 4, 1.2), mat_block)
	gbox(f.x, f.z - 2, Vector3(30, 1.0, 3), mat_metal, 6.0)          # gantry walkway
	for x in [-14.0, 14.0]:
		gbox(f.x + x, f.z - 2, Vector3(1, 6, 1), mat_metal)
	for o in [Vector2(-10, 6), Vector2(8, 9), Vector2(0, -6), Vector2(-16, -4), Vector2(16, -6)]:
		gbox(f.x + o.x, f.z + o.y, Vector3(3, 1.6, 1.4), mat_block)
	# The three power cores.
	for o in [Vector2(-12, -8), Vector2(12, -8), Vector2(0, 4)]:
		var c := DESTRUCTIBLE.new()
		c.label_text = "POWER CORE"
		c.max_hp = 1100.0
		c.size = Vector3(2.2, 3.4, 2.2)
		add_child(c)
		c.global_position = _ground(Vector3(f.x + o.x, 0, f.z + o.y))
		c.destroyed.connect(func(_n): _core_destroyed())


func _build_windmills() -> void:
	for i in 3:
		var x := WINDMILLS.x + i * 16.0 - 16.0
		var z := WINDMILLS.z + (i % 2) * 12.0
		cylinder(x, z, 1.6, 24.0, mat_block)
		var hub := gbox(x, z + 1.8, Vector3(1.2, 1.2, 1.2), mat_metal, 23.0)
		for k in 3:
			var blade := box(hub.position + Vector3(0, 0, 0.8), Vector3(1.0, 11.0, 0.2), mat_block, Vector3(0, 0, k * 120.0))
			blade.position += Vector3(sin(deg_to_rad(k * 120.0)) * -5.5, cos(deg_to_rad(k * 120.0)) * 5.5, 0)


func _scatter() -> void:
	# Rocks and hay bales across the valley: cover on every route, nothing empty.
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var stone := _mk(Color(0.55, 0.54, 0.52))
	for i in 140:
		var a := rng.randf() * TAU
		var r := rng.randf_range(20.0, 175.0)
		var x := cos(a) * r
		var z := sin(a) * r
		var near := false
		for p in [VILLAGE, FACTORY, RELAY, DROP, EVAC]:
			if Vector2(x - p.x, z - p.z).length() < 28.0:
				near = true
		if near:
			continue
		var s := rng.randf_range(1.0, 3.5)
		gbox(x, z, Vector3(s * rng.randf_range(1.0, 2.0), s, s * rng.randf_range(1.0, 1.8)), stone, -0.4, rng.randf() * 90.0)
	# Tree clumps (greybox cones) on the hillsides.
	var leaf := _mk(Color(0.3, 0.45, 0.25))
	for i in 90:
		var a := rng.randf() * TAU
		var r := rng.randf_range(120.0, 200.0)
		var x := cos(a) * r
		var z := sin(a) * r
		var blocked := false
		for p in [VILLAGE, FACTORY, RELAY, DROP, EVAC, WINDMILLS]:
			if Vector2(x - p.x, z - p.z).length() < 30.0:
				blocked = true
		if blocked:
			continue
		var mi := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.0
		cm.bottom_radius = rng.randf_range(2.0, 3.5)
		cm.height = rng.randf_range(7.0, 12.0)
		mi.mesh = cm
		mi.material_override = leaf
		mi.position = Vector3(x, terrain.height_at(x, z) + cm.height * 0.5, z)
		add_child(mi)


func _bake_nav() -> void:
	var region := NavigationRegion3D.new()
	var nm := NavigationMesh.new()
	nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
	nm.geometry_collision_mask = 1
	nm.agent_radius = 0.75
	nm.agent_height = 2.0
	nm.agent_max_climb = 0.75
	nm.agent_max_slope = 40.0
	nm.cell_size = 0.5
	nm.cell_height = 0.25
	nm.filter_baking_aabb = AABB(Vector3(-175, -20, -175), Vector3(350, 120, 350))
	region.navigation_mesh = nm
	add_child(region)
	var src := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(nm, src, self)
	NavigationServer3D.bake_from_source_geometry_data(nm, src)
	region.navigation_mesh = nm


# ---------------------------------------------------------------- enemies

func _spawn(type_id: String, at: Vector3, elite := false) -> Node:
	var e := CharacterBody3D.new()
	e.set_script(ENEMY)
	e.type_id = type_id
	e.elite = elite
	add_child(e)
	e.global_position = _ground(at) + Vector3.UP * 0.2
	e.rotation.y = randf() * TAU
	e.died.connect(_on_enemy_died)
	e.plate_off.connect(_on_plate_off)
	if type_id == "spotter":
		e.spotted_player.connect(func(_e): alarm.raise_now(1); _toast("SPOTTED! Alarm raised"))
	return e


func _spawn_enemies() -> void:
	var v := VILLAGE
	for o in [Vector2(0, 0), Vector2(-14, 12), Vector2(16, -2)]:
		_spawn("soldier", Vector3(v.x + o.x, 0, v.z + o.y))
	var silo := _spawn("spotter", Vector3(v.x + 6, 0, v.z - 18))
	silo.global_position.y = terrain.height_at(v.x + 6, v.z - 18) + 16.6
	_spawn("gunner", Vector3(v.x - 20, 0, v.z - 14))
	for o in [Vector2(-4, 5), Vector2(4, -4)]:
		_spawn("soldier", Vector3(RELAY.x + o.x, 0, RELAY.z + o.y))
	var f := FACTORY
	for o in [Vector2(-8, 10), Vector2(10, 12), Vector2(-20, -2), Vector2(20, 0)]:
		_spawn("gunner", Vector3(f.x + o.x, 0, f.z + o.y))
	_spawn("shieldbot", Vector3(f.x, 0, f.z - 2))
	_spawn("bruiser", Vector3(f.x + 4, 0, f.z - 10), true)
	_spawn("soldier", Vector3(f.x - 12, 0, f.z + 14))
	_spawn("spotter", Vector3(f.x + 2, 0, f.z + 18))
	for o in [Vector2(0, 0), Vector2(8, 6)]:
		_spawn("soldier", Vector3(WINDMILLS.x + o.x, 0, WINDMILLS.z + o.y))


func _on_reinforce(level: int) -> void:
	# A dropship drops a squad 30 m from the player, off to one side.
	var side := player.global_transform.basis.x * (1.0 if randf() < 0.5 else -1.0)
	var at := player.global_position + side * 30.0 - player.global_transform.basis.z * 10.0
	at.y = terrain.height_at(at.x, at.z)
	var ship := box(at + Vector3.UP * 40.0, Vector3(8, 3, 14), mat_roof)
	var tw := ship.create_tween()
	tw.tween_property(ship, "position", at + Vector3.UP * 12.0, 1.5)
	tw.tween_callback(func():
		var types := ["soldier", "soldier", "gunner"] + (["bruiser"] if level >= 2 else []) + (["shieldbot"] if level >= 3 else [])
		var k := 0
		for t in types:
			var e := _spawn(t, at + Vector3(k * 2.0 - 3.0, 0, k % 2 * 2.0))
			e._alert(player)
			k += 1)
	tw.tween_property(ship, "position", at + Vector3.UP * 80.0, 2.5)
	tw.tween_callback(ship.queue_free)
	_toast("ALARM %d: HARDLINE DROPSHIP INBOUND" % level)


func _on_enemy_died(e: Node) -> void:
	kills += 1
	profile.slot["stats"]["kills"] = int(profile.slot["stats"]["kills"]) + 1
	loot.on_enemy_died(e)
	if cards.has("wall_ace") and player.state == "wallrun":
		player.weapons.grenades += 1
		_toast("WALL ACE: +1 grenade")


func _on_plate_off(e: Node, at: Vector3) -> void:
	if not cards.has("shrapnel"):
		return
	for o in get_tree().get_nodes_in_group("enemies"):
		if o != e and (o as Node3D).global_position.distance_to(at) < 6.0:
			o.take_hit({"damage": 60.0, "cls": "rocket", "part": "body", "point": (o as Node3D).global_position + Vector3.UP, "element": "blast", "splash": true})


func _on_player_state(s: String) -> void:
	if s == "slide" and cards.has("slide_loader"):
		var w: Node = player.weapons
		var g: Dictionary = w.guns.get(w.cur, {})
		if not g.is_empty():
			var full: int = w.mag_size(w.def())
			var add: int = min(int(full * 0.25), int(g.reserve))
			var room: int = full - int(g.mag)
			add = min(add, room)
			g.mag = int(g.mag) + add
			g.reserve = int(g.reserve) - add


# ---------------------------------------------------------------- mission flow

func _relay_destroyed() -> void:
	relay_done = true
	alarm.relay_alive = false
	if alarm.level > 1:
		alarm.level = 1
	_toast("RELAY DOWN: alarm capped at level 1")
	cards.offer()


func _core_destroyed() -> void:
	cores_left -= 1
	if cores_left > 0:
		_toast("POWER CORE DESTROYED: %d left" % cores_left)
		return
	_toast("FACTORY DESTROYED!\nGet to the evac point")
	for i in 5:
		Fx.explosion(self, _ground(FACTORY) + Vector3(randf_range(-20, 20), randf_range(4, 14), randf_range(-24, -10)), 9.0)
	stage = "evac"
	_evac_marker()
	cards.offer()


func _evac_marker() -> void:
	evac_marker = Node3D.new()
	add_child(evac_marker)
	evac_marker.global_position = _ground(EVAC)
	var mi := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = 6.0
	cm.bottom_radius = 6.0
	cm.height = 60.0
	mi.mesh = cm
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.3, 1.0, 0.5, 0.25)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	mi.material_override = m
	mi.position.y = 30.0
	evac_marker.add_child(mi)


func _process(dt: float) -> void:
	if stage != "done":
		timer += dt
	if player == null:
		return
	# Soft world edge: the hills are the border; past them you are turned back.
	var flat := Vector2(player.global_position.x, player.global_position.z)
	if flat.length() > BOUNDARY:
		var back := -flat.normalized() * 6.0
		player.velocity.x = back.x
		player.velocity.z = back.y
		_toast("Turn back: you're leaving the operation area")
	if stage == "evac" and player.global_position.distance_to(_ground(EVAC)) < 7.0:
		_complete()
	if Input.is_action_just_pressed("restart"):
		get_tree().reload_current_scene()
	_update_hud()


func _complete() -> void:
	stage = "done"
	loot.award_clear()
	_toast("OPERATION COMPLETE\nTime %d:%02d   Kills %d   Cards %d\nF5 to play again" % [int(timer) / 60, int(timer) % 60, kills, cards.owned.size()], 9999.0)


# ---------------------------------------------------------------- HUD (scripts/ui/hud.gd, field kit, loot)

func _hud() -> void:
	hud = InkHud.new()
	add_child(hud)
	loot = LootManager.new()
	add_child(loot)
	loot.setup(player, hud, profile)
	hud.bind(player, alarm, bolt, loot)
	hud.set_zone("Farmlands")
	kit = FieldKit.new()
	add_child(kit)
	kit.bind(loot, player, hud)
	player.downed.connect(func(): profile.slot["stats"]["deaths"] = int(profile.slot["stats"]["deaths"]) + 1)


func _toast(text: String, t := 3.5) -> void:
	if hud:
		hud.toast(text, t)


func _update_hud() -> void:
	var lines := []
	if stage == "approach":
		lines.append("Destroy the factory power cores  %d/3" % (3 - cores_left))
		if not relay_done:
			lines.append("Optional: destroy the radio relay (east ridge)")
	elif stage == "evac":
		lines.append("Reach the evac point (green beam, south-west)")
	hud.set_objective(lines)
	hud.set_timer(timer)
	profile.slot["stats"]["time"] = float(profile.slot["stats"]["time"]) + (get_process_delta_time() if stage != "done" else 0.0)


## Screenshot demo: a levelled profile with gear, guns and a loot drop in front of the player.
func _demo_profile() -> void:
	profile.slot["xp"] = InkSkills.xp_for_level(10.0) + 140
	profile.sync_progress()
	profile.slot["gems"] = 265
	for g in [["handcannon", "green"], ["buzz", "blue"], ["triplet", "purple"], ["twintap", "gray"]]:
		profile.slot["arsenal"].append(g[0])
		profile.slot["gunTier"][g[0]] = g[1]
		profile.slot["gunLevel"][g[0]] = 7.0
	profile.slot["loadout"] = ["rivet", "buzz", "pip"]
	profile.slot["gunTier"]["buzz"] = "blue"
	profile.slot["skills"] = {"overload": 2, "heavyink": 1, "rapid": 1}
	var rng := InkRng.mulberry32(7)
	var g: Dictionary = profile.gear()
	for t in [["shield", "rare"], ["shield", "epic"], ["armor", "rare"], ["grip", "common"], ["scope", "rare"], ["mag", "epic"], ["acid", "legendary"], ["shock", "rare"], ["grip", "epic"]]:
		var it: Dictionary = InkLoot.make_item(t[0], t[1], 10.0, rng)
		InkLoot.add_item(g, it, 40.0)
	InkLoot.equip_worn(g, "shield", g["inv"][0]["id"])
	InkLoot.equip_worn(g, "armor", g["inv"][2]["id"])
	InkLoot.attach(g, "rivet", InkData.weapons()["rivet"], g["inv"][4]["id"])
	InkLoot.attach(g, "rivet", InkData.weapons()["rivet"], g["inv"][3]["id"])
	g["found"] = 9
	g["starter"] = true
	g["starterVest"] = true
	profile.slot["stats"]["kills"] = 61
	profile.slot["stats"]["deaths"] = 3
	profile.slot["stats"]["time"] = 1260


# ---------------------------------------------------------------- screenshot helper

func _shot(path: String) -> void:
	player.sim_input = true
	for e in get_tree().get_nodes_in_group("enemies"):
		e.sim = true
	var spots := {"drop": [DROP + Vector3(0, 2, 0), FACTORY], "village": [VILLAGE + Vector3(30, 6, 40), VILLAGE], "factory": [FACTORY + Vector3(25, 10, 60), FACTORY]}
	var key := "drop"
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--view="):
			key = a.substr(7)
	var s: Array = spots[key]
	player.global_position = _ground(s[0]) + Vector3.UP * (s[0] as Vector3).y
	player.look_at(Vector3(s[1].x, player.global_position.y, s[1].z))
	player.velocity = Vector3.ZERO
	player.set_physics_process(false)
	for i in 40:
		await get_tree().process_frame
	var args: PackedStringArray = OS.get_cmdline_user_args()
	if args.has("--demo"):
		_demo_scene()
		for i in 6:
			await get_tree().process_frame
	if args.has("--fieldkit"):
		var tab := 0
		for a in args:
			if a.begins_with("--tab="):
				tab = int(a.substr(6))
		kit.open(tab)
		for i in 12:
			await get_tree().process_frame
	get_viewport().get_texture().get_image().save_png(path)
	get_tree().quit()


## Shot helper: HUD state worth looking at (a drop to pick up, a hit, a toast, XP).
func _demo_scene() -> void:
	var fwd: Vector3 = -player.global_transform.basis.z
	var base: Vector3 = player.global_position + fwd * 1.3
	var rng := InkRng.mulberry32(3)
	var it: Dictionary = InkLoot.make_item("shield", "epic", 10.0, rng)
	loot.drop_item(it, base)
	for pk in get_tree().get_nodes_in_group("loot_pickups"):
		pk.arm = 0.0
	player.take_damage(34.0, null)
	player.since_hit = 0.0
	hud.hit_marker("hit")
	hud.xp_gain(60)
	hud.ticker("+12 gems", "ammo")
	hud.ticker("Tin Cell · Shield equipped", "gear")
	hud.kill_feed("Rifle", "Hardline Soldier", 4)
	hud.toast("RELAY DOWN: alarm capped at level 1", 30.0)
	alarm.relay_alive = false
	alarm.level = 1
	alarm.meter = 0.4
	bolt.meter = 0.62
