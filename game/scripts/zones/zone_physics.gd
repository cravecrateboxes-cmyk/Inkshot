class_name ZonePhysics
extends Node3D
## Godot colliders for a built level, made from Inkbolt's own collision boxes (ZoneBoxWorld) so a CharacterBody3D
## meets the same solids as Inkbolt's player.
##   layers: every box is on layer 1; boxes that also stop shots and sight lines are on layer 2 as well. A character
##   uses mask 1; a physics ray that must behave like Inkbolt's World.ray uses mask 2 (it skips the movement-only
##   "bound" boxes round every zone, which are on layer 1 only).
## Static boxes are grouped into a few StaticBody3D per zone (tiles of TILE metres, so a body stays a small compound).
## Boxes that switch or move at run time (gates, breakable doors, lift cabs and lift doors) get a body of their own:
## set_on() / move() then touch one small body instead of rebuilding a big compound.
## The ground: a plane at y = 0, a height map per terrain, or slabs round the void / sunk-floor masks.

const LAYER_MOVE := 1
const LAYER_RAY := 2
const TILE := 48.0

var world: ZoneBoxWorld
var _box_body := {}        # box id -> StaticBody3D
var _box_shape := {}       # box id -> shape index in its body
var _shapes: Array[RID] = []
var _tiles := {}
var body_count := 0


func build(w: ZoneBoxWorld, dynamic_ids: Dictionary) -> void:
	world = w
	for id in w.count:
		_add_box(id, dynamic_ids.has(id))
	_build_ground()


func _body_for(id: int, dynamic: bool) -> StaticBody3D:
	var W := world
	var ray := W.no_ray[id] == 0
	var key: String
	if dynamic:
		key = "dyn%d" % id
	else:
		key = "%d|%d|%d|%d" % [W.zone[id], 1 if ray else 0, floori((W.bx0[id] + W.bx1[id]) * 0.5 / TILE), floori((W.bz0[id] + W.bz1[id]) * 0.5 / TILE)]
	if _tiles.has(key):
		return _tiles[key]
	var b := StaticBody3D.new()
	b.name = ("Box%d" % id) if dynamic else ("Z%d_%s_%d" % [W.zone[id], "solid" if ray else "bound", _tiles.size()])
	b.collision_layer = (LAYER_MOVE | LAYER_RAY) if ray else LAYER_MOVE
	b.collision_mask = 0
	b.set_meta("zone", W.zone[id])
	add_child(b)
	_tiles[key] = b
	body_count += 1
	return b


func _add_box(id: int, dynamic: bool) -> void:
	var W := world
	var body := _body_for(id, dynamic)
	var sx := W.bx1[id] - W.bx0[id]
	var sy := W.by1[id] - W.by0[id]
	var sz := W.bz1[id] - W.bz0[id]
	var shape := PhysicsServer3D.box_shape_create()
	PhysicsServer3D.shape_set_data(shape, Vector3(maxf(sx, 0.002), maxf(sy, 0.002), maxf(sz, 0.002)) * 0.5)
	_shapes.append(shape)
	var rid := body.get_rid()
	var index := PhysicsServer3D.body_get_shape_count(rid)
	PhysicsServer3D.body_add_shape(rid, shape, Transform3D(Basis(), Vector3((W.bx0[id] + W.bx1[id]) * 0.5, (W.by0[id] + W.by1[id]) * 0.5, (W.bz0[id] + W.bz1[id]) * 0.5)), W.on[id] == 0)
	_box_body[id] = body
	_box_shape[id] = index
	if dynamic:
		body.set_meta("box", id)


## a box added to the world after build() (a plank laid across a gap): its own body
func add_runtime_box(id: int) -> void:
	_add_box(id, true)


## box.on changed
func set_on(id: int, on: bool) -> void:
	if _box_body.has(id):
		PhysicsServer3D.body_set_shape_disabled((_box_body[id] as StaticBody3D).get_rid(), _box_shape[id], not on)


## a box's corners changed (a lift cab riding up)
func move(id: int) -> void:
	if not _box_body.has(id):
		return
	var W := world
	PhysicsServer3D.body_set_shape_transform((_box_body[id] as StaticBody3D).get_rid(), _box_shape[id],
		Transform3D(Basis(), Vector3((W.bx0[id] + W.bx1[id]) * 0.5, (W.by0[id] + W.by1[id]) * 0.5, (W.bz0[id] + W.bz1[id]) * 0.5)))


func body_of(id: int) -> StaticBody3D:
	return _box_body.get(id)


func _ground_body(nm: String) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.name = nm
	b.collision_layer = LAYER_MOVE | LAYER_RAY
	b.collision_mask = 0
	add_child(b)
	body_count += 1
	return b


func _slab(body: StaticBody3D, x0: float, z0: float, x1: float, z1: float, top: float, thick := 2.0) -> void:
	if x1 - x0 <= 0.0 or z1 - z0 <= 0.0:
		return
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(x1 - x0, thick, z1 - z0)
	cs.shape = bs
	cs.position = Vector3((x0 + x1) * 0.5, top - thick * 0.5, (z0 + z1) * 0.5)
	body.add_child(cs)


func _build_ground() -> void:
	var W := world
	var g := _ground_body("Ground")
	if not W.has_voids:
		var cs := CollisionShape3D.new()
		cs.shape = WorldBoundaryShape3D.new()   # plane y = 0, normal up
		g.add_child(cs)
	else:
		# the ground at 0 everywhere except inside the masks; each mask cell is solid floor (NaN) or lies at its own height
		var far := 2000.0
		var masks: Array[Dictionary] = W.voids.duplicate()
		masks.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["oz"]) < float(b["oz"]))
		var z_prev := -far
		for V: Dictionary in masks:
			var vx: float = V["ox"]; var vz: float = V["oz"]; var vw: int = V["w"]; var vh: int = V["h"]
			_slab(g, -far, z_prev, far, vz, 0.0)
			_slab(g, -far, vz, vx, vz + vh, 0.0)
			_slab(g, vx + vw, vz, far, vz + vh, 0.0)
			z_prev = maxf(z_prev, vz + vh)
			var d: PackedFloat32Array = V["d"]
			# rows of equal height merged along x
			for r in vh:
				var c := 0
				while c < vw:
					var v0 := d[r * vw + c]
					var c1 := c + 1
					while c1 < vw and (d[r * vw + c1] == v0 or (is_nan(v0) and is_nan(d[r * vw + c1]))):
						c1 += 1
					_slab(g, vx + c, vz + r, vx + c1, vz + r + 1, 0.0 if is_nan(v0) else v0)
					c = c1
		_slab(g, -far, z_prev, far, far, 0.0)
	for T: Dictionary in W.terrains:
		var tw: int = T["w"]; var th: int = T["h"]
		var hm := HeightMapShape3D.new()
		hm.map_width = tw + 1
		hm.map_depth = th + 1
		hm.map_data = T["hf"]
		var cs2 := CollisionShape3D.new()
		cs2.shape = hm
		cs2.position = Vector3(float(T["ox"]) + tw * 0.5, 0.0, float(T["oz"]) + th * 0.5)
		g.add_child(cs2)


func _exit_tree() -> void:
	for s in _shapes:
		PhysicsServer3D.free_rid(s)
	_shapes.clear()
