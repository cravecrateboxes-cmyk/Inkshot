extends Node
## Headless smoke test of the playable Farmlands level (scenes/levels/farmlands_level.tscn): boots it (map, robots,
## effects, UI), then about 20 s of scripted play: move, shoot a robot dead, take a gun from the floor and walk over
## a gear drop, die, respawn, pause / resume. Asserts the expected events; the runner greps the log for
## "SCRIPT ERROR" / "ERROR:".
##   tools/gd.sh run res://scenes/test/level_smoke.tscn

var L: FarmlandsLevel
var checks := 0
var failed := 0
var t0 := 0


func _ok(cond: bool, what: String) -> void:
	checks += 1
	if not cond:
		failed += 1
		print("level_smoke: FAIL ", what)
	else:
		print("level_smoke: ok   ", what)


func _ready() -> void:
	FarmlandsLevel.boot_opts = {"smoke": true}
	t0 = Time.get_ticks_msec()
	L = (load("res://scenes/levels/farmlands_level.tscn") as PackedScene).instantiate()
	add_child(L)
	var guard := 0
	while L.mode != "play" and guard < 4000:
		await get_tree().process_frame
		guard += 1
	print("level_smoke: booted in %d ms" % (Time.get_ticks_msec() - t0))
	_ok(L.mode == "play", "level reaches play")
	_ok(L.posts.size() >= 30, "garrisons posted (%d)" % L.posts.size())
	_ok(L.ai.alive() >= 30, "robots standing (%d)" % L.ai.alive())
	_ok(InkFX.ready and Drops.ready and WeaponDrops.ready and Boom.ready, "effects initialised")
	await _wait(0.3)
	await _move()
	await _shoot()
	await _loot()
	await _die()
	await _pause()
	print("level_smoke: %d checks, %d failed, %d ms, events %s" % [checks, failed, Time.get_ticks_msec() - t0, JSON.stringify(L.events)])
	_ok(checks >= 18, "enough checks ran")
	print("level_smoke: %s" % ("PASSED" if failed == 0 else "FAILED"))
	get_tree().quit(0 if failed == 0 else 1)


func _wait(secs: float) -> void:
	var t := Time.get_ticks_msec()
	while Time.get_ticks_msec() - t < int(secs * 1000.0):
		await get_tree().process_frame


func _move() -> void:
	var p := L.player
	var a := p.global_position
	p.sim_move = Vector2(0, 1)
	await _wait(1.5)
	p.sim_move = Vector2.ZERO
	var d := Vector2(p.global_position.x - a.x, p.global_position.z - a.z).length()
	_ok(d > 3.0, "player moved %.1f m" % d)
	_ok(p.is_on_floor() or p.global_position.y > L.fw.height_at(p.global_position.x, p.global_position.z) - 0.5, "player stays on the terrain")


func _shoot() -> void:
	# a real garrison robot: the nearest light one, the player 8 m from it
	var r: EnemyRobot = null
	var bd := INF
	var p := L.player
	for po: Dictionary in L.posts:
		var rr: EnemyRobot = po["robot"]
		if rr != null and rr.on and rr.type in ["gunner", "crawler"]:
			var dd := Vector2(rr.x - p.global_position.x, rr.z - p.global_position.z).length()
			if dd < bd:
				bd = dd; r = rr
	_ok(r != null, "a garrison robot to fight")
	if r == null:
		return
	var left0 := L.garrisons_left()
	var dir := Vector2(p.global_position.x - r.x, p.global_position.z - r.z).normalized()
	var at := Vector2(r.x, r.z) + dir * 8.0
	L._place(at.x, at.y, r.x, r.z)
	await _wait(0.2)
	var k0 := int(L.events.get("kill", 0))
	var shots := 0
	var t := Time.get_ticks_msec()
	while r.on and Time.get_ticks_msec() - t < 15000:
		L.player.protect = 1.0
		L._aim_at(Vector3(r.x, r.y + 0.6, r.z))
		if L.weapons.fire():
			shots += 1
		if L.weapons.mag() == 0:
			L.weapons.reload()
		await get_tree().process_frame
	_ok(not r.on, "the %s was shot dead (%d shots)" % [r.type, shots])
	_ok(int(L.events.get("kill", 0)) > k0, "onKill ran")
	_ok(int(L.run.get("kills", 0)) >= 1, "run kills counted")
	_ok(L.garrisons_left() == left0 - 1, "its post is cleared (%d -> %d)" % [left0, L.garrisons_left()])
	await _wait(0.6)


func _loot() -> void:
	var p := L.player
	var x := p.global_position.x
	var z := p.global_position.z
	var yaw := p.rotation.y
	var fx := -sin(yaw)
	var fz := -cos(yaw)
	var d := WeaponDrops.spawn("buzz", "blue", x + fx * 1.0, z + fz * 1.0, false, p.global_position.y, L.map_level())
	_ok(d != null, "a gun lies on the floor")
	await _wait(0.6)
	var took := L.use_pressed()
	_ok(took, "E takes the gun")
	_ok((L.profile.arsenal() as Array).has("buzz"), "the gun joined the arsenal")
	var inv0: int = (L.profile.gear()["inv"] as Array).size()
	var it: Dictionary = InkLoot.make_item("grip", "rare", 3.0, InkRng.mulberry32(11))
	Drops.spawn(it, x, z, p.global_position.y)
	await _wait(1.0)
	var inv1: int = (L.profile.gear()["inv"] as Array).size()
	_ok(inv1 > inv0, "walking over a gear drop bags it (%d -> %d)" % [inv0, inv1])


func _die() -> void:
	var p := L.player
	p.protect = 0.0
	L.hurt({"x": p.global_position.x, "z": p.global_position.z - 1.0, "type": "crawler"}, 100000.0)
	_ok(L.dead and not p.alive, "the player died")
	await _wait(1.0)
	_ok(L.dead, "still down after 1 s (elimination)")
	await _wait(2.4)
	_ok(not L.dead and p.alive, "respawned after 3 s")
	_ok(p.protect > 0.0, "spawn protection")
	_ok(int(L.events.get("respawn", 0)) == 1, "one respawn")
	_ok(float(L.weapons.p["health"]) == float(L.weapons.p["maxHp"]), "full health")


func _pause() -> void:
	L.ui.pause_game()
	await get_tree().process_frame
	_ok(get_tree().paused and L.ui.menus.is_open(), "pause menu")
	L.ui.resume_game()
	await get_tree().process_frame
	_ok(not get_tree().paused, "resumed")
	await _wait(0.5)
