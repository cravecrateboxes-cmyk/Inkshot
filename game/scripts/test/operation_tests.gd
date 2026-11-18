extends Node
## Headless playthrough of Operation Cold Iron (Farmlands): load the level, take out the relay,
## destroy the three power cores, pick cards, reach evac. Run:
##   godot --headless --path game res://scenes/test/operation_tests.tscn

const LEVEL := preload("res://scenes/levels/farmlands.tscn")

var results: Array[String] = []
var failed := false


func _ready() -> void:
	await _run()
	for r in results:
		print(r)
	if results.size() < 7:
		failed = true
		print("FAIL run aborted early (%d results)" % results.size())
	print("OPERATION TESTS: ", "FAILED" if failed else "ALL PASS")
	get_tree().quit(1 if failed else 0)


func _check(name: String, ok: bool, info: String) -> void:
	results.append(("PASS " if ok else "FAIL ") + name + "  (" + info + ")")
	if not ok:
		failed = true


func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame


func _pick_card(lv: Node) -> void:
	await _frames(2)
	var c: Node = lv.cards
	if c.panel and is_instance_valid(c.panel):
		c._pick(c.CARDS[0])
	await _frames(2)


func _run() -> void:
	var lv: Node = LEVEL.instantiate()
	add_child(lv)
	await _frames(10)
	var enemies := get_tree().get_nodes_in_group("enemies").size()
	_check("level loads with enemies", enemies >= 15, "%d enemies" % enemies)
	var objs := get_tree().get_nodes_in_group("objectives")
	_check("relay + 3 cores present", objs.size() == 4, "%d objectives" % objs.size())
	var p: Node3D = lv.player
	_check("player on the ground at drop", abs(p.global_position.y - lv.terrain.height_at(p.global_position.x, p.global_position.z)) < 2.0, "y %.1f" % p.global_position.y)
	# Freeze the AI so the test is deterministic.
	for e in get_tree().get_nodes_in_group("enemies"):
		e.sim = true

	# Relay (the tall red one).
	var relay: Node = null
	for o in objs:
		if o.label_text == "RADIO RELAY":
			relay = o
	relay.take_hit({"damage": 5000.0, "cls": "sniper", "point": relay.global_position})
	await _frames(3)
	_check("relay down caps alarm", lv.alarm.cap() == 1 and lv.relay_done, "cap %d" % lv.alarm.cap())
	_check("card offered after relay", lv.cards.panel != null and get_tree().paused, "paused %s" % get_tree().paused)
	await _pick_card(lv)
	_check("card applied", lv.cards.owned.size() == 1 and not get_tree().paused, "owned %d" % lv.cards.owned.size())

	# Cores.
	for o in get_tree().get_nodes_in_group("objectives"):
		if is_instance_valid(o) and o.label_text == "POWER CORE":
			o.take_hit({"damage": 5000.0, "cls": "rocket", "point": o.global_position})
			await _frames(2)
	await _frames(3)
	_check("factory destroyed -> evac", lv.stage == "evac" and lv.cores_left == 0, "stage %s cores %d" % [lv.stage, lv.cores_left])
	await _pick_card(lv)

	# Evac.
	p.global_position = lv._ground(lv.EVAC) + Vector3.UP * 0.5
	await _frames(5)
	_check("evac completes the operation", lv.stage == "done", "stage %s" % lv.stage)

	# BOLT call-in works when the meter is full.
	lv.bolt.meter = 1.0
	var ok: bool = lv.bolt.call_in()
	await get_tree().create_timer(1.0).timeout
	_check("BOLT call-in and pilot", ok and p.piloting, "called %s piloting %s" % [ok, p.piloting])
