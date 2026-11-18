class_name FxEnv
extends RefCounted
## The one adapter between the ported effect files (fx.js, boom.js, dmgnum.js, status.js, skillfx.js, drops.js,
## wdrops.js) and the parts of the game other code owns: the camera, the map (IB.Zones / level.world), the game state
## (IB.Game: mode, hitstop, trauma, settings, player) and the robots (IB.AI). Every call is guarded, so the effects run
## before those parts exist; the game loop fills the fields below.
##
## CAMERA FEEL the effects ask for (read these, or connect the signals of the Fx autoload):
##   FxEnv.trauma       IB.Game.trauma: add_trauma(t) adds, capped at 1; the camera code decays it (game.js)
##   FxEnv.hitstop      IB.Game.hitstop (s): big close blasts raise it; the game loop counts it down and freezes
##                      play while it is above 0 (effects crawl at 20 % speed meanwhile)
##   screen flash / impact lines / hurt ink: drawn by FxScreenInk itself (boom.js B.Screen), nothing to do

## --- game state (IB.Game) ---
static var mode := "play"                  ## 'play' | 'title' | 'loading' | 'results' | anything else = paused / menu
static var hitstop := 0.0
static var trauma := 0.0
static var reduce_flash := false           ## settings.reduceFlash
## the player as the effects read it (IB.Game.player): x, y, z (feet), yaw, alive, health, maxHp. Empty = no player.
static var player := {}
static var level := 1                      ## campaign level (G.plan.level)
## the clock of the gem spin / bob (performance.now() * 0.001 in fx.js); < 0 = the engine clock
static var clock := -1.0

## --- providers set by other systems (all optional) ---
static var camera: Camera3D                ## IB.Render.camera; null = the viewport's current camera
static var world: Object                   ## ZoneWorld / level.world: floor_y, ray, los, query
static var ai: Object                      ## IB.AI: damage(r, amount, opts, on_kill), robots(), raycast(...), cloak(on, x, z)
static var light_sampler: Callable         ## func(pos: Vector3) -> Variant: Vector3 light multipliers (look.js lightAt) or null
static var viewport_tree: SceneTree

## ai.js AI.VIS: the visible body of each robot type (radius, y0, y1, flying), from the running game
static var VIS := {}

signal _unused


static func now() -> float:
	return clock if clock >= 0.0 else Time.get_ticks_msec() * 0.001


static func cam() -> Camera3D:
	if is_instance_valid(camera):
		return camera
	var t := viewport_tree if viewport_tree != null else (Engine.get_main_loop() as SceneTree)
	if t != null and t.root != null:
		return t.root.get_camera_3d()
	return null


static func playing() -> bool:
	return mode == "play"


## IB.Game.addTrauma
static func add_trauma(t: float) -> void:
	trauma = minf(1.0, trauma + t)
	var fx: Node = _fx_node()
	if fx != null and fx.has_signal("trauma_added"):
		fx.emit_signal("trauma_added", t)


static func set_hitstop(s: float) -> void:
	if s > hitstop:
		hitstop = s
		var fx: Node = _fx_node()
		if fx != null and fx.has_signal("hitstop_requested"):
			fx.emit_signal("hitstop_requested", s)


static func _fx_node() -> Node:
	var t := Engine.get_main_loop() as SceneTree
	if t == null or t.root == null:
		return null
	return t.root.get_node_or_null("Fx")


## IB.Zones.floorY(x, z, y): the floor / deck top under a point (0 without a map)
static func floor_y(x: float, z: float, y: float) -> float:
	if world != null:
		if world.has_method("floor_y"):
			return float(world.call("floor_y", x, z, y))
		if world.has_method("floor_at"):
			return float(world.call("floor_at", x, z, y))
	return 0.0


## level.world.ray(x, y, z, dx, dy, dz, max): {t: distance} or null
static func ray(x: float, y: float, z: float, dx: float, dy: float, dz: float, max_t: float) -> Variant:
	if world != null and world.has_method("ray"):
		return world.call("ray", x, y, z, dx, dy, dz, max_t)
	return null


## level.world.los(ax, ay, az, bx, by, bz): clear sight line?
static func los(ax: float, ay: float, az: float, bx: float, by: float, bz: float) -> bool:
	if world != null and world.has_method("los"):
		return bool(world.call("los", ax, ay, az, bx, by, bz))
	return true


## look.js Look.lightAt(x, y, z): [r, g, b] multipliers for unlit marks, or null (no light volume)
static func light_at(x: float, y: float, z: float) -> Variant:
	if light_sampler.is_valid():
		return light_sampler.call(Vector3(x, y, z))
	return null


## a robot / player field, whatever the owner's representation (Dictionary or Object)
static func g(o: Variant, key: String, def: Variant = 0.0) -> Variant:
	if o is Dictionary:
		return (o as Dictionary).get(key, def)
	if o is Object and o != null:
		var v: Variant = (o as Object).get(key)
		return def if v == null else v
	return def


static func s(o: Variant, key: String, value: Variant) -> void:
	if o is Dictionary:
		(o as Dictionary)[key] = value
	elif o is Object and o != null:
		(o as Object).set(key, value)


static func vis(type: String) -> Variant:
	return VIS.get(type)


static func pnum(key: String, def := 0.0) -> float:
	return float(player.get(key, def))


static func player_alive() -> bool:
	return not player.is_empty() and bool(player.get("alive", true))
