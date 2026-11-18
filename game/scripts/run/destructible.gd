extends StaticBody3D
## A shootable objective (factory power core, radio relay). Plating armour: snipers and explosives excel.

signal destroyed(node: Node)

@export var max_hp := 900.0
@export var label_text := "CORE"
@export var size := Vector3(2, 3, 2)
@export var color := Color(1.0, 0.55, 0.15)
var hp := 900.0
var alive := true


func _ready() -> void:
	hp = max_hp
	add_to_group("objectives")
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.emission_enabled = true
	m.emission = color * 0.6
	mi.material_override = m
	mi.position.y = size.y * 0.5
	add_child(mi)
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = size
	cs.shape = b
	cs.position.y = size.y * 0.5
	add_child(cs)
	var a := Area3D.new()
	a.collision_layer = 8
	a.collision_mask = 0
	a.monitoring = false
	a.set_meta("target", self)
	a.set_meta("part", "body")
	var cs2 := CollisionShape3D.new()
	var b2 := BoxShape3D.new()
	b2.size = size * 1.05
	cs2.shape = b2
	cs2.position.y = size.y * 0.5
	a.add_child(cs2)
	add_child(a)
	var l := Label3D.new()
	l.text = label_text
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.font_size = 64
	l.pixel_size = 0.012
	l.outline_size = 16
	l.position.y = size.y + 1.2
	l.name = "Tag"
	add_child(l)


func take_hit(hit: Dictionary) -> void:
	if not alive:
		return
	var mul := 1.0
	match String(hit.get("cls", "")):
		"sniper", "rocket": mul = 1.35
		"pistol", "smg": mul = 0.7
	if hit.get("element", "") == "blast":
		mul = 1.35
	var dmg: float = float(hit.damage) * mul
	hp -= dmg
	Fx.damage_number(get_tree().current_scene, hit.point, dmg, false)
	(get_node("Tag") as Label3D).text = "%s  %d%%" % [label_text, int(100.0 * max(hp, 0.0) / max_hp)]
	if hp <= 0.0:
		alive = false
		Fx.explosion(get_tree().current_scene, global_position + Vector3.UP * size.y * 0.5, 6.0)
		destroyed.emit(self)
		queue_free()
