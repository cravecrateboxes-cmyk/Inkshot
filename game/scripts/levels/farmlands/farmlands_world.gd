class_name FarmlandsWorld
extends Node3D
## The Farmlands map (Sector 1: a farm valley near the city of Halden): an open heightmap valley with Inkbolt's map
## look (ZoneLook through FarmLook: surface light model with the detail array, inked outlines, sky dome, haze, sun
## shadow map following the player, decals, clutter, dust; the post grade on the camera), composed from the studio's
## kit pieces in a new layout (FarmLayout) plus code-built pieces with the same finish (FarmPieces).
##
## USE
##   var fw := FarmlandsWorld.new(); add_child(fw); fw.build()
##   fw.begin_look(post, feet)                        # after the camera exists; post: InkPost (InkLook.install_post(cam))
##   cam.environment = InkLook.make_environment(fw.look.clear_color()); cam.far = fw.look.camera_far()
##   fw.update(dt, cam, feet)                         # every frame (shadow box, rotors, dust)
##   fw.player_start  -> {pos: Vector3, yaw: float}
##   fw.height_at(x, z) ; fw.anchors["VILLAGE"] ...
##
## CONTRACT FOR THE ENEMY AI (EnemyWorld.open(box_world, areas)):
##   box_world   ZoneBoxWorld: terrains[0] = the 1 m heightfield (corner heights, as Inkbolt's terrain), one
##               axis-aligned box per solid obstacle (kit _COL / _WCOL boxes, hedges, trunks, rocks ...): kinds
##               "wall" (buildings, big structures), "cover" (low and mid obstacles: walls, hedges, crates, trunks),
##               "bound" (movement-only boundary in the woods round the map; rays pass). Walkable tops (stairs,
##               decks, foundations) have walk = 1. ray / los / floor_at / query agree with what is drawn.
##   fight_areas Array of {name, ox, oz, w, h}: rectangles (60 - 120 m a side) round each camp
##   garrisons   Array of {area: int, type: String, x, z, yaw}: suggested enemy posts (Inkbolt types)
## Colliders: StaticBody3D on layer 1 (stops movement) and 2 (stops shots and sight), as ZonePhysics; the terrain is a
## HeightMapShape3D.

signal built

var box_world: ZoneBoxWorld
var fight_areas: Array = []
var garrisons: Array = []
var anchors := {}
var player_start := {"pos": Vector3.ZERO, "yaw": 0.0}
var look: FarmLook
var terrain: FarmTerrain
var kit: FarmKit
var layout: FarmLayout
var physics: ZonePhysics
var level_root: Node3D          # every mesh of the map (the sun shadow casters are found under it)
var report := {}
var _rotors: Array = []         # [Node3D pivot, speed]


## build the map: terrain, layout, dressing, meshes, colliders. Takes a few seconds.
func build(with_physics := true) -> void:
	var t0 := Time.get_ticks_msec()
	report = {"ms": {}}
	box_world = ZoneBoxWorld.new()
	for k: String in ["wall", "cover", "bound", "prop", "step"]:
		box_world.kind_index(k)
	terrain = FarmTerrain.new()
	terrain.build()
	report["ms"]["terrain"] = Time.get_ticks_msec() - t0
	box_world.terrains.append({"ox": terrain.ox, "oz": terrain.oz, "w": terrain.W - 1, "h": terrain.H - 1, "hf": terrain.hf})
	box_world.terrain_top = terrain.top
	level_root = Node3D.new()
	level_root.name = "Level"
	add_child(level_root)
	kit = FarmKit.new(box_world, terrain)
	layout = FarmLayout.new(self)
	var t1 := Time.get_ticks_msec()
	layout.place_all()
	report["ms"]["layout"] = Time.get_ticks_msec() - t1
	t1 = Time.get_ticks_msec()
	terrain.paint()
	report["ms"]["paint"] = Time.get_ticks_msec() - t1
	t1 = Time.get_ticks_msec()
	var ground := Node3D.new()
	ground.name = "Ground"
	level_root.add_child(ground)
	report["near"] = FarmGround.build_near(terrain, ground)
	report["far"] = FarmGround.build_far(terrain, ground)
	report["water"] = FarmGround.build_water(terrain, ground)
	report["ms"]["ground"] = Time.get_ticks_msec() - t1
	t1 = Time.get_ticks_msec()
	var props := Node3D.new()
	props.name = "Props"
	level_root.add_child(props)
	report["kit"] = kit.build(props)
	layout.build_extras(level_root)
	report["ms"]["meshes"] = Time.get_ticks_msec() - t1
	if with_physics:
		t1 = Time.get_ticks_msec()
		physics = ZonePhysics.new()
		physics.name = "Colliders"
		add_child(physics)
		physics.build(box_world, {})
		report["ms"]["physics"] = Time.get_ticks_msec() - t1
		report["bodies"] = physics.body_count
	report["boxes"] = box_world.count
	report["ms"]["total"] = Time.get_ticks_msec() - t0
	built.emit()


## the map look (look.js Look.begin): call once the camera exists. post: the camera's InkPost (or null)
func begin_look(post: Variant = null, feet: Variant = null) -> Dictionary:
	if look == null:
		look = FarmLook.new()
		look.name = "Look"
		add_child(look)
	look.terrain = terrain
	var p: Vector3 = feet if feet is Vector3 else player_start["pos"]
	var L := look.begin(level_root, box_world, kit.piece_names, post, p)
	layout.begin_look()
	return L


## every frame, before drawing: shadow box follows the feet, viewmodel light, dust, the turbines' rotors
func update(dt: float, cam: Camera3D, feet: Variant = null) -> void:
	for r: Array in _rotors:
		var pv := r[0] as Node3D
		if is_instance_valid(pv):
			pv.rotate_object_local(Vector3(0, 0, 1), -dt * float(r[1]))
	if look != null:
		look.update(dt, cam, feet)


func add_rotor(pivot: Node3D, speed: float) -> void:
	_rotors.append([pivot, speed])


## the ground height (the same bilinear 1 m field as box_world.ground_at)
func height_at(x: float, z: float) -> float:
	return terrain.height_at(x, z)


## top of whatever stands under (x, z) at or below y (box world floor_at: walkable boxes, else the ground)
func floor_at(x: float, z: float, y := 1e9) -> float:
	return box_world.floor_at(x, z, y)
