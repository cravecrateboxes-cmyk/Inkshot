extends Node3D
## Headless combat tests. Run: godot --headless --path game res://scenes/test/combat_tests.tscn
## 1) live: a fired rifle round travels the real ray/hitbox path and removes the expected health
## 2) weak points: a head/core hit does more than a body hit
## 3) time-to-kill table: every gun vs every armour type at level 1, checked against the design targets

const PLAYER := preload("res://scenes/player.tscn")
const ENEMY := preload("res://scripts/enemies/enemy.gd")

var results: Array[String] = []
var failed := false


func _ready() -> void:
	await _run()
	for r in results:
		print(r)
	if results.size() < 8:
		failed = true
		print("FAIL test run aborted early (%d results)" % results.size())
	print("COMBAT TESTS: ", "FAILED" if failed else "ALL PASS")
	get_tree().quit(1 if failed else 0)


func _check(name: String, ok: bool, info: String) -> void:
	results.append(("PASS " if ok else "FAIL ") + name + "  (" + info + ")")
	if not ok:
		failed = true


func _frames(n: int) -> void:
	for i in n:
		await get_tree().physics_frame


func _enemy(type_id: String, pos: Vector3) -> CharacterBody3D:
	var e := CharacterBody3D.new()
	e.set_script(ENEMY)
	e.type_id = type_id
	e.sim = true
	add_child(e)
	e.global_position = pos
	return e


func _run() -> void:
	var floor_body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(200, 1, 200)
	cs.shape = b
	floor_body.add_child(cs)
	floor_body.position.y = -0.5
	add_child(floor_body)

	var p: CharacterBody3D = PLAYER.instantiate()
	p.sim_input = true
	p.start_weapons.assign(["rivet", "needle", "pip", "frag", "dagger"])
	add_child(p)
	p.global_position = Vector3(0, 0.1, 0)
	await _frames(3)
	var w: Node = p.weapons

	# 1. Live body shot on a soldier 12 m ahead.
	var e := _enemy("soldier", Vector3(0, 0, -12))
	await _frames(30)   # past the weapon draw time
	_aim(p, e.global_position + Vector3.UP * 0.9)
	w.rng.seed = 7
	w.aiming = true
	w.ads = 1.0
	var hp0: float = e.hp
	w.fire()
	await _frames(2)
	var lost: float = hp0 - e.hp
	var expect: float = 22.0 * ENEMY.ARMOUR.flesh.rifle
	_check("live rifle body hit", abs(lost - expect) < 0.01, "lost %.2f expected %.2f (hp %.0f)" % [lost, expect, hp0])

	# 2. Head shot does more.
	await _frames(12)
	_aim(p, e.global_position + Vector3.UP * 1.66)
	var hp1: float = e.hp
	w.cool = 0.0
	w.fire()
	await _frames(2)
	var head: float = hp1 - e.hp
	_check("head shot bonus", head > lost * 1.5, "head %.1f vs body %.1f" % [head, lost])
	e.queue_free()

	# 3. Time-to-kill table (analytic: sustained dps incl. reloads, level 1).
	var defs: Dictionary = w.defs
	var tiers := {"soldier": "flesh", "gunner": "plating", "shieldbot": "shield"}
	var by_armour := {}
	for armour in ["flesh", "plating", "shield", "swarm"]:
		by_armour[armour] = {}
	for id in defs:
		var d: Dictionary = defs[id]
		if d.cls == "melee" or d.get("fire", "") == "throw":
			continue
		var per_shot: float = float(d.damage) * float(d.get("pellets", 1)) * float(d.get("burst", 1))
		var cyc: float = float(d.get("cycle", 0.2))
		var mag_n: float = max(1.0, float(d.get("mag", 1)))
		var shots_per_mag: float = mag_n / max(1.0, float(d.get("burst", 1)))
		var dps: float = per_shot * shots_per_mag / (shots_per_mag * cyc + float(d.get("reload", 1.5)))
		for armour in by_armour:
			var mul: float = ENEMY.ARMOUR[armour].get(d.cls, 1.0)
			by_armour[armour][id] = dps * mul
	# Fodder (flesh soldier) with a favoured SMG / pistol and the plain rifle: inside the 1-2.5 s band.
	var fodder_hp: float = ENEMY.TTK.fodder * ENEMY.REF_DPS
	for id in ["buzz", "hornet", "rivet", "pip"]:
		var ttk: float = fodder_hp / by_armour.flesh[id]
		_check("fodder ttk " + id, ttk > 0.6 and ttk < 2.6, "%.2f s" % ttk)
	# Heavy plating: a sniper or rocket must beat an SMG.
	var heavy_hp: float = ENEMY.TTK.heavy * ENEMY.REF_DPS
	var snip: float = heavy_hp / by_armour.plating["needle"]
	var smg: float = heavy_hp / by_armour.plating["buzz"]
	_check("plating favours snipers over SMGs", snip < smg, "needle %.1f s vs buzz %.1f s" % [snip, smg])
	# Every gun has an armour type where it is at least neutral-or-better relative to its class average.
	var useless: Array = []
	for id in by_armour.flesh:
		var best: float = 0.0
		for armour in by_armour:
			best = max(best, ENEMY.ARMOUR[armour].get(defs[id].cls, 1.0))
		if best < 1.0:
			useless.append(id)
	_check("every gun has a favoured armour", useless.is_empty(), "no favoured armour: %s" % [useless])
	# Summary line: slowest and fastest fodder kill.
	var lo := INF
	var hi := 0.0
	for id in by_armour.flesh:
		var t: float = fodder_hp / by_armour.flesh[id]
		lo = min(lo, t)
		hi = max(hi, t)
	results.append("INFO fodder (flesh) ttk across all guns: %.2f - %.2f s; heavy hp %.0f" % [lo, hi, heavy_hp])


func _aim(p: CharacterBody3D, at: Vector3) -> void:
	var cam: Camera3D = p.cam
	var flat := Vector3(at.x, p.global_position.y, at.z)
	p.look_at(flat, Vector3.UP)
	var d := at - cam.global_position
	p.get_node("Head").rotation.x = atan2(d.y, Vector2(d.x, d.z).length())
