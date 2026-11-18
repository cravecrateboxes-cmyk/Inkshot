extends Node
## BOLT call-in: the meter fills from damage you deal; press B when full. BOLT drops in front of you,
## you climb in and pilot it for 25 s (heavy cannon, stomp, 75% damage reduction), then hop back out.

signal meter_changed(v: float)
signal piloting_changed(on: bool)

const DURATION := 25.0
const CANNON := {"id": "bolt_cannon", "name": "BOLT Cannon", "cls": "bolt", "fire": "auto", "damage": 95.0,
	"cycle": 0.2, "pellets": 1, "spreadHip": 0.5, "spreadAim": 0.3, "recoil": 0.5, "coreMul": 1.5, "headMul": 1.5}

var player: Node
var meter := 0.0
var rate := 1.0 / 2600.0       ## meter per point of damage dealt
var active := 0.0
var mech: Node3D


func setup(p: Node) -> void:
	player = p
	p.weapons.hit_landed.connect(_on_hit)


func _on_hit(hit: Dictionary) -> void:
	if active > 0.0:
		return
	meter = min(1.0, meter + float(hit.damage) * rate)
	meter_changed.emit(meter)


func _unhandled_input(e: InputEvent) -> void:
	if e.is_action_pressed("call_bolt"):
		call_in()


func call_in() -> bool:
	if meter < 1.0 or active > 0.0 or player == null:
		return false
	meter = 0.0
	meter_changed.emit(meter)
	var fwd: Vector3 = -player.global_transform.basis.z
	var at: Vector3 = player.global_position + fwd * 5.0
	mech = _mech_model()
	get_tree().current_scene.add_child(mech)
	mech.global_position = at + Vector3.UP * 40.0
	var tw := mech.create_tween()
	tw.tween_property(mech, "global_position", at, 0.6).set_ease(Tween.EASE_IN)
	tw.tween_callback(func():
		Fx.explosion(get_tree().current_scene, at, 5.0)
		Fx.label(get_tree().current_scene, at + Vector3.UP * 4, "BOLT!", 3.0, Fx.AMBER)
		_enter())
	return true


func _enter() -> void:
	active = DURATION
	mech.visible = false
	player.global_position = mech.global_position
	player.piloting = true
	player.weapons.override_def = CANNON
	player.vm.visible = false
	piloting_changed.emit(true)


func _exit() -> void:
	active = 0.0
	player.piloting = false
	player.weapons.override_def = {}
	player.vm.visible = true
	if mech:
		mech.visible = true
		mech.global_position = player.global_position - player.global_transform.basis.z * -3.0
		var tw := mech.create_tween()
		tw.tween_interval(1.5)
		tw.tween_property(mech, "global_position", mech.global_position + Vector3.UP * 60.0, 1.2)
		tw.tween_callback(mech.queue_free)
	piloting_changed.emit(false)


func _process(dt: float) -> void:
	if active > 0.0:
		active -= dt
		if active <= 0.0:
			_exit()


## Greybox BOLT: a faceless heavy frame with a single light panel (placeholder until the real model).
func _mech_model() -> Node3D:
	var n := Node3D.new()
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color(0.22, 0.24, 0.3)
	var light := StandardMaterial3D.new()
	light.albedo_color = Color(0.4, 0.9, 1.0)
	light.emission_enabled = true
	light.emission = Color(0.4, 0.9, 1.0)
	for part in [[Vector3(0, 3.2, 0), Vector3(2.6, 2.2, 1.8), dark], [Vector3(0, 3.5, -0.92), Vector3(1.2, 0.35, 0.05), light],
			[Vector3(-1.7, 3.0, 0), Vector3(0.8, 2.0, 0.9), dark], [Vector3(1.7, 3.0, 0), Vector3(0.8, 2.0, 0.9), dark],
			[Vector3(-0.7, 1.05, 0), Vector3(0.7, 2.1, 0.8), dark], [Vector3(0.7, 1.05, 0), Vector3(0.7, 2.1, 0.8), dark]]:
		var mi := MeshInstance3D.new()
		var bm := BoxMesh.new()
		bm.size = part[1]
		mi.mesh = bm
		mi.material_override = part[2]
		mi.position = part[0]
		n.add_child(mi)
	return n
