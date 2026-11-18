class_name FarmLook
extends Node3D
## The map look on the open Farmlands map: the same technology the test-bed maps run through ZoneWorld.begin_look /
## update_look (ZoneLook: look.js Look.begin / Look.update, atmo.js sky dome and haze, surface.js detail array,
## shadows.js sun shadow map that follows the player, dust), driven from FarmlandsWorld without a ZoneWorld level.
##
## THE ADAPTER. ZoneLook reads a few fields of a ZoneWorld (theme, theme_id, plan_id, zones, clouds, elevators, root,
## world, piece_names). A bare ZoneWorld node (no level loaded, never load_level()) carries them here: the theme is
## Inkbolt's 'windfarm' theme (a breezy spring day over open farmland: deep blue sky, big clouds, clear horizon, high
## bright sun), root is the Farmlands scene root (every look mesh under it casts into the sun shadow map unless it is
## flagged noShadow), world is the Farmlands box world. No zone list: decals and clutter come from FarmDress, not
## from a level look file; there is no light volume (an outdoor day map has no lamps: sky visibility is 1).
##
## USE (FarmlandsWorld does it):
##   look.begin(farm_world, root, box_world, post, feet)
##   cam.environment = InkLook.make_environment(look.clear_color()); cam.far = look.camera_far()
##   look.update(dt, cam, feet)                    every frame
##   look.light_at(x, y, z) / look.hit_class(box_id, x, z) / look.shadows

const THEME := "windfarm"
const LOOK_DIR := "res://data/farmlands/look/"

var zl: ZoneLook                 # the map look itself
var shim: ZoneWorld              # the fields ZoneLook reads
var shadows: ZoneShadows
var report := {}
var terrain: FarmTerrain


## look.js Look.begin for the Farmlands map. root: the node whose meshes are the level; world: the box world;
## post: InkPost (or an Array of them) that takes the level's grade; feet: where the shadow box starts.
func begin(root: Node3D, world: ZoneBoxWorld, piece_names: Array, post: Variant = null, feet := Vector3.ZERO) -> Dictionary:
	end()
	shim = ZoneWorld.new()
	shim.name = "LookShim"
	shim.build_physics = false
	shim.build_nav = false
	shim.build_can_lids = false
	add_child(shim)
	shim.theme_id = THEME
	shim.theme = ZoneData.theme(THEME).duplicate(true)
	shim.plan_id = "farmlands"
	shim.root = root
	shim.world = world
	shim.piece_names = piece_names
	zl = ZoneLook.new()
	zl.name = "ZoneLook"
	add_child(zl)
	var keep_dir := ZoneLook.look_dir
	ZoneLook.look_dir = LOOK_DIR          # an empty look file: no zone dressing, no light volume
	var L := zl.begin(shim, post, feet)
	ZoneLook.look_dir = keep_dir
	shadows = zl.shadows
	report = zl.report
	return L


## look.js Look.update (level part): shadow box follows the feet, viewmodel light link, dust
func update(dt: float, cam: Camera3D, feet: Variant = null) -> void:
	if zl != null:
		zl.update(dt, cam, feet)


func clear_color() -> Variant:
	return zl.clear_color() if zl != null else "#D3E0E8"


func camera_far() -> float:
	return zl.camera_far() if zl != null else 1700.0


## look.js Look.lightAt: multiplier for unlit marks placed in the world (bullet holes, scorch). Outdoors in daylight
## with no light volume: the sun side is lit, a mark in a building's or tree's shadow (sight line to the sun blocked
## by a box) gets the ambient share, as InkLook.light_at does for a volume sample of sky 1.
func light_at(x: float, y: float, z: float) -> Vector3:
	if shim == null or shim.world == null:
		return Vector3.ONE
	var d: Vector3 = InkLook.U["u_sun_dir_w"]
	var sun := shim.world.los(x + d.x * 0.3, y + d.y * 0.3, z + d.z * 0.3, x + d.x * 60.0, y + d.y * 60.0, z + d.z * 60.0)
	return InkLook.light_at({"local": [0.0, 0.0, 0.0], "sky": 1.0, "sun_los": sun})


## surface.js S.hitClass: the surface class a bullet hit (data/surfaces: 6 soil, 7 vegetation, 8 rock, 1 concrete,
## 4 wood ...). box_id -1 = the ground: the class painted on the terrain at (x, z) when given.
func hit_class(box_id: int, x := NAN, z := NAN) -> int:
	if box_id < 0:
		if terrain != null and not is_nan(x):
			return terrain.class_at(x, z)
		return 7
	if zl == null:
		return 1
	var pi := int(shim.world.piece[box_id]) if box_id < shim.world.count else -1
	if pi >= 0 and String(shim.piece_names[pi]).begins_with("farm:"):
		return FarmPieces.hit_class(String(shim.piece_names[pi]).substr(5))
	return zl.hit_class(box_id)


func end() -> void:
	if zl != null:
		zl.end()
		zl.queue_free()
		zl = null
	if shim != null:
		shim.root = null
		shim.world = null
		shim.queue_free()
		shim = null
	shadows = null
