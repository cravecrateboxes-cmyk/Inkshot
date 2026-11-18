extends Node
## Autoload: cheap combat effects (tracers, impacts, explosions, damage numbers).
## Placeholder visuals in the ink palette; the art pass replaces them.

const INK := Color(0.08, 0.07, 0.11)
const AMBER := Color(1.0, 0.7, 0.18)
const PAPER := Color(0.98, 0.96, 0.9)


func _unshaded(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = c
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA if c.a < 1.0 else BaseMaterial3D.TRANSPARENCY_DISABLED
	return m


func _fade(n: Node3D, t: float) -> void:
	var tw := n.create_tween()
	tw.tween_property(n, "scale", n.scale * 0.2, t)
	tw.tween_callback(n.queue_free)


func tracer(parent: Node, a: Vector3, b: Vector3) -> void:
	if parent == null or a.distance_to(b) < 0.5:
		return
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = Vector3(0.02, 0.02, 1.0)
	mi.mesh = bm
	mi.material_override = _unshaded(AMBER)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	mi.global_position = (a + b) * 0.5
	mi.look_at(b, Vector3.UP if abs((b - a).normalized().y) < 0.99 else Vector3.RIGHT)
	mi.scale = Vector3(1, 1, a.distance_to(b))
	parent.get_tree().create_timer(0.04).timeout.connect(mi.queue_free)


func impact(parent: Node, p: Vector3, n: Vector3) -> void:
	if parent == null:
		return
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.08
	sm.height = 0.16
	mi.mesh = sm
	mi.material_override = _unshaded(PAPER)
	parent.add_child(mi)
	mi.global_position = p + n * 0.03
	_fade(mi, 0.12)


func explosion(parent: Node, p: Vector3, radius: float) -> void:
	if parent == null:
		return
	for c in [[INK, 1.0], [AMBER, 0.8], [PAPER, 0.45]]:
		var mi := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = radius * float(c[1]) * 0.5
		sm.height = sm.radius * 2.0
		mi.mesh = sm
		mi.material_override = _unshaded(c[0])
		parent.add_child(mi)
		mi.global_position = p
		_fade(mi, 0.3)
	label(parent, p + Vector3.UP, "BOOM", 2.4, AMBER)


func label(parent: Node, p: Vector3, text: String, size := 1.0, color := PAPER) -> void:
	if parent == null:
		return
	var l := Label3D.new()
	l.text = text
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.font_size = 48
	l.pixel_size = 0.006 * size
	l.outline_size = 14
	l.outline_modulate = INK
	l.modulate = color
	parent.add_child(l)
	l.global_position = p
	var tw := l.create_tween()
	tw.tween_property(l, "global_position", p + Vector3(randf_range(-0.3, 0.3), 0.9, 0), 0.6)
	tw.parallel().tween_property(l, "modulate:a", 0.0, 0.6).set_delay(0.25)
	tw.tween_callback(l.queue_free)


## Inkbolt-style damage number: white normal, amber crit.
func damage_number(parent: Node, p: Vector3, amount: float, crit: bool) -> void:
	label(parent, p, str(int(round(amount))), 1.3 if crit else 1.0, AMBER if crit else PAPER)
