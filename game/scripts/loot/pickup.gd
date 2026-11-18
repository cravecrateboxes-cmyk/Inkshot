class_name LootPickup
extends Node3D
## A loot drop in the world (core of game/drops.js): the item model turning on a ground ring, a light beam and a glow in
## the rarity colour (Common bone, Rare blue, Epic violet, Legendary orange; guns use their tier colour; gems are cyan).
## kind: "item" (a rolled gear item), "gun" ({id, tier}) or "gems" ({n}).

## beam height / alpha / width per rarity (drops.js BEAM)
const BEAM := {"common": [2.4, 0.12, 0.05], "rare": [4.5, 0.16, 0.06], "epic": [7.0, 0.2, 0.07], "legendary": [11.0, 0.26, 0.09]}
const GEM_COL := Color(0.31, 0.839, 1.0)

var kind := "item"
var data: Dictionary = {}
var rarity := "common"          ## rarity id (guns: tier mapped to rarity)
var col := Color.WHITE
var age := 0.0
var fall_y := 0.0               ## target ground height
var arm := 0.6                  ## seconds before it can be taken (armTime)
var spin: Node3D
var base_y := 0.0


static func make(k: String, d: Dictionary, color: Color, rar: String) -> LootPickup:
	var p := LootPickup.new()
	p.kind = k
	p.data = d
	p.col = color
	p.rarity = rar
	return p


func _ready() -> void:
	add_to_group("loot_pickups")
	var b: Array = BEAM.get(rarity, BEAM["common"])
	if kind == "gems":
		b = [1.6, 0.25, 0.05]
	var hot: Color = col.lerp(Color.WHITE, 0.4)
	# light beam
	var beam := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = float(b[2]) * 0.4
	cm.bottom_radius = float(b[2])
	cm.height = float(b[0])
	cm.radial_segments = 10
	beam.mesh = cm
	beam.material_override = _glow_mat(Color(hot.r, hot.g, hot.b, float(b[1])))
	beam.position.y = float(b[0]) * 0.5
	beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(beam)
	# ground ring + disc
	var ring := MeshInstance3D.new()
	var tm := TorusMesh.new()
	tm.inner_radius = 0.62 if kind != "gems" else 0.3
	tm.outer_radius = 0.72 if kind != "gems" else 0.36
	tm.rings = 24
	tm.ring_segments = 6
	ring.mesh = tm
	ring.material_override = _glow_mat(Color(col.r, col.g, col.b, 0.9))
	ring.scale = Vector3(1, 0.12, 1)
	ring.position.y = 0.05
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ring)
	var disc := MeshInstance3D.new()
	var dm := CylinderMesh.new()
	dm.top_radius = 0.62 if kind != "gems" else 0.3
	dm.bottom_radius = dm.top_radius
	dm.height = 0.01
	disc.mesh = dm
	disc.material_override = _glow_mat(Color(col.r, col.g, col.b, 0.22))
	disc.position.y = 0.04
	disc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(disc)
	# the thing itself
	spin = Node3D.new()
	base_y = 0.95 if kind != "gems" else 0.6
	spin.position.y = base_y
	add_child(spin)
	_build_model()
	var light := OmniLight3D.new()
	light.light_color = col
	light.light_energy = {"common": 0.7, "rare": 1.0, "epic": 1.3, "legendary": 1.8}.get(rarity, 0.8)
	light.omni_range = 4.5 if kind != "gems" else 2.5
	light.position.y = 0.9
	light.shadow_enabled = false
	add_child(light)


func _glow_mat(c: Color) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.albedo_color = c
	return m


func _body_mat(c: Color, glow: float = 0.55) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = 0.45
	m.metallic = 0.3
	m.emission_enabled = true
	m.emission = c
	m.emission_energy_multiplier = glow
	return m


func _part(mesh: Mesh, pos: Vector3, c: Color, rot: Vector3 = Vector3.ZERO, glow: float = 0.55) -> void:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = _body_mat(c, glow)
	mi.position = pos
	mi.rotation_degrees = rot
	spin.add_child(mi)


func _box(sz: Vector3) -> BoxMesh:
	var b := BoxMesh.new()
	b.size = sz
	return b


func _cyl(r: float, h: float, sides: int = 12) -> CylinderMesh:
	var c := CylinderMesh.new()
	c.top_radius = r
	c.bottom_radius = r
	c.height = h
	c.radial_segments = sides
	return c


func _build_model() -> void:
	var dark: Color = col.darkened(0.55)
	if kind == "gems":
		var m := CylinderMesh.new()
		m.top_radius = 0.0
		m.bottom_radius = 0.17
		m.height = 0.3
		m.radial_segments = 5
		_part(m, Vector3(0, 0.12, 0), GEM_COL, Vector3.ZERO, 1.2)
		var m2 := CylinderMesh.new()
		m2.top_radius = 0.17
		m2.bottom_radius = 0.0
		m2.height = 0.22
		m2.radial_segments = 5
		_part(m2, Vector3(0, -0.14, 0), GEM_COL.darkened(0.2), Vector3.ZERO, 1.0)
		return
	if kind == "gun":
		var cls: String = str(InkData.weapons()[str(data["id"])]["cls"])
		var len: float = 0.95 if cls in ["rifle", "sniper", "shotgun", "rocket"] else 0.6
		_part(_box(Vector3(len, 0.16, 0.1)), Vector3.ZERO, dark.lightened(0.15), Vector3.ZERO, 0.2)
		_part(_box(Vector3(len * 0.35, 0.1, 0.12)), Vector3(len * 0.25, 0.07, 0), col, Vector3.ZERO, 0.8)
		_part(_box(Vector3(0.14, 0.3, 0.09)), Vector3(-len * 0.28, -0.2, 0), dark, Vector3(0, 0, 14), 0.2)
		_part(_box(Vector3(0.12, 0.26, 0.08)), Vector3(0.0, -0.18, 0), dark, Vector3.ZERO, 0.2)
		spin.scale = Vector3.ONE * 1.1
		return
	match str(data.get("type", "")):
		"shield":
			_part(_cyl(0.21, 0.48), Vector3.ZERO, col.darkened(0.2), Vector3.ZERO, 0.9)
			_part(_cyl(0.23, 0.07), Vector3(0, 0.26, 0), dark, Vector3.ZERO, 0.2)
			_part(_cyl(0.23, 0.07), Vector3(0, -0.26, 0), dark, Vector3.ZERO, 0.2)
		"armor":
			_part(_box(Vector3(0.6, 0.62, 0.26)), Vector3.ZERO, dark.lightened(0.2), Vector3.ZERO, 0.25)
			_part(_box(Vector3(0.42, 0.18, 0.3)), Vector3(0, 0.12, 0), col, Vector3.ZERO, 0.7)
		"scope":
			_part(_cyl(0.1, 0.62), Vector3.ZERO, dark.lightened(0.1), Vector3(0, 0, 90), 0.3)
			_part(_cyl(0.13, 0.06), Vector3(0.32, 0, 0), col, Vector3(0, 0, 90), 1.0)
		"grip":
			_part(_box(Vector3(0.14, 0.52, 0.2)), Vector3.ZERO, dark.lightened(0.1), Vector3(0, 0, 12), 0.3)
			_part(_box(Vector3(0.16, 0.1, 0.22)), Vector3(0, 0.22, 0), col, Vector3(0, 0, 12), 0.8)
		"mag":
			_part(_box(Vector3(0.2, 0.5, 0.12)), Vector3.ZERO, dark.lightened(0.1), Vector3(0, 0, 8), 0.3)
			_part(_box(Vector3(0.22, 0.1, 0.14)), Vector3(0, -0.2, 0), col, Vector3(0, 0, 8), 0.8)
		_:   # muzzle devices: acid, shock, blast, void
			_part(_cyl(0.11, 0.5), Vector3.ZERO, dark.lightened(0.1), Vector3(0, 0, 90), 0.3)
			_part(_cyl(0.13, 0.12), Vector3(0.28, 0, 0), col, Vector3(0, 0, 90), 1.1)


func title() -> String:
	match kind:
		"gun":
			return str(InkData.weapons()[str(data["id"])]["name"])
		"gems":
			return "%d gems" % int(data.get("n", 1))
	return str(data.get("name", "Item"))


func _process(dt: float) -> void:
	age += dt
	arm = maxf(0.0, arm - dt)
	if spin:
		spin.rotation.y += dt * 1.4
		spin.position.y = base_y + sin(age * 2.2) * 0.07
	var s: float = clampf(age / 0.25, 0.01, 1.0)
	scale = Vector3.ONE * s
