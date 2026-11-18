extends Node
## Autoload "Fx": the entry to the effects ported from Inkbolt (scripts/fx/: InkFX = fx.js, Boom = boom.js,
## DmgNum = dmgnum.js, InkStatus = status.js, SkillFX = skillfx.js, Drops = drops.js, WeaponDrops = wdrops.js,
## MuzzleFlash = the weapons.js flash, FxScreenInk = boom.js B.Screen). Those classes are static: call them directly
## (Boom.explode(x, y, z, "gunner"), InkFX.puff(...), Boom.tracer(...)), named and ordered as the JS.
##
## This node builds the pools under the current scene on first use, drives InkFX.update every frame (set
## Fx.auto_update = false when the game loop calls InkFX.update itself, in Inkbolt's order: InkStatus.update,
## SkillFX.update, SkillFX.sync_mesh, Drops.update, WeaponDrops.update, InkFX.update), and carries the camera feel the
## effects ask for:
##   signal trauma_added(amount) / FxEnv.trauma   0..1, camera shake = trauma^2 (shake_offsets), decays 1.6 / s
##   signal hitstop_requested(seconds) / FxEnv.hitstop   freeze play for that long (effects crawl at 20 %)
##   screen flash, impact lines, hurt ink: drawn by Boom.screen (FxScreenInk), nothing to do
## The old helper calls (tracer / impact / explosion / label / damage_number) are kept as thin wrappers.

signal trauma_added(amount: float)
signal hitstop_requested(seconds: float)

const INK := Color(0.08235, 0.07059, 0.1098)
const AMBER := Color(1.0, 0.69804, 0.11765)
const PAPER := Color(1.0, 0.99216, 0.96863)

## false: the game loop calls InkFX.update (and the other updates) itself
var auto_update := true
var _t := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	process_priority = 1000    # after the camera has been placed this frame
	var tb: Variant = FxAssets.tables().get("VIS")
	if tb is Dictionary and FxEnv.VIS.is_empty():
		FxEnv.VIS = tb


# Callables (lambdas above all) and object references left in static variables are destroyed after the scripts they
# point into: release every hook of the effect classes while the tree is still alive.
func _exit_tree() -> void:
	FxEnv.light_sampler = Callable()
	FxEnv.ai = null
	FxEnv.world = null
	FxEnv.camera = null
	FxEnv.player = {}
	Boom.set_cells_hook = Callable()
	Boom.explode_hook = Callable()
	Boom.zone_visible_hook = Callable()
	Drops.collect_hook = Callable()
	Drops.free_spot_hook = Callable()
	WeaponDrops.take_hook = Callable()
	FxAssets._tex.clear()
	FxAssets._geo.clear()
	FxAssets._glb.clear()
	FxAssets._shaders.clear()


## build the pools under `scene_root` (default: the current scene). Safe to call every time.
func ensure(scene_root: Node = null) -> bool:
	if scene_root == null or not (scene_root is Node) or scene_root is Window:
		scene_root = get_tree().current_scene
	if scene_root == null:
		return false
	if not InkFX.ready or not is_instance_valid(InkFX.root) or InkFX.root.get_parent() != scene_root:
		InkFX.init(scene_root)
	return InkFX.ready


func _process(delta: float) -> void:
	if not auto_update or not InkFX.ready:
		return
	if not is_instance_valid(InkFX.root):
		InkFX.ready = false
		return
	if get_tree().paused:
		return
	_t += delta
	# game.js: hit-stop counts down in real time, trauma decays 1.6 a second
	if FxEnv.hitstop > 0.0:
		FxEnv.hitstop -= delta
	FxEnv.trauma = maxf(0.0, FxEnv.trauma - delta * 1.6)
	InkStatus.update(delta if FxEnv.hitstop <= 0.0 else 0.0)
	SkillFX.sync_mesh(_t)
	if Drops.ready:
		Drops.update(delta, _t)
	if WeaponDrops.ready:
		WeaponDrops.update(delta, _t)
	InkFX.update(delta)


## game.js camera shake from trauma: add to the camera's (pitch, yaw, roll) each frame; t = the game clock
func shake_offsets(t: float) -> Vector3:
	var tr := FxEnv.trauma * FxEnv.trauma
	var tt := t * 31.0
	var nx := sin(tt * 1.3) * cos(tt * 0.7)
	var ny := sin(tt * 1.1 + 2.0) * cos(tt * 0.9)
	var nr := sin(tt * 0.8 + 4.0)
	return Vector3(ny * tr * 0.05, nx * tr * 0.05, nr * tr * 0.06)


# ------------------------------------------------------------------ thin wrappers for the older call sites

## a bullet's comic streak from a to b (Boom.tracer)
func tracer(parent: Node, a: Vector3, b: Vector3, def: Variant = null) -> void:
	if not ensure(parent):
		return
	Boom.tracer(a.x, a.y, a.z, b.x, b.y, b.z, def)


## a bullet hits the world: hole + ink puff (InkFX.impact, a splat one time in three) and sparks / chips / dust
## (Boom.impact). box: see Boom.impact (surface class of what was hit).
func impact(parent: Node, p: Vector3, n: Vector3, box: Variant = null) -> void:
	if not ensure(parent):
		return
	InkFX.impact(p.x, p.y, p.z, n.x, n.y, n.z, FxRand.r() < 1.0 / 3.0)
	Boom.impact(p.x, p.y, p.z, n.x, n.y, n.z, box)


## a blast of that radius (Boom.blast: fireball, smoke, debris, ring, scorch, word, shake) + canisters in reach
func explosion(parent: Node, p: Vector3, radius: float, src_type := "") -> void:
	if not ensure(parent):
		return
	Boom.blast(p.x, p.y, p.z, radius, src_type)
	Boom.on_blast(p.x, p.y, p.z, radius)


## a comic word. Inkbolt has twelve (Boom.WORDS: KRAK! BLAM! ZZAP! KA-BOOM! KRUNCH! POW! BOOM! FWOOM! CLANG! WHAM!
## KA-CHUNK! KA-POW!); any other text has no Inkbolt counterpart and is shown as plain outlined text.
func label(parent: Node, p: Vector3, text: String, size := 1.0, color := PAPER) -> void:
	if not ensure(parent):
		return
	var key := text.to_upper()
	if Boom.WORDS.has(key) or Boom.WORDS.has(key + "!") or Boom.ALIAS.has(key):
		Boom.word(key if Boom.WORDS.has(key) else (key + "!" if Boom.WORDS.has(key + "!") else key), p.x, p.y, p.z, size, true)
		return
	var l := Label3D.new()
	l.text = text
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.no_depth_test = true
	l.font = DmgNum.font
	l.font_size = 48
	l.pixel_size = 0.006 * size
	l.outline_size = 14
	l.outline_modulate = INK
	l.modulate = color
	InkFX.root.add_child(l)
	l.global_position = p
	var tw := l.create_tween()
	tw.tween_property(l, "position", l.position + Vector3.UP * 0.25, 0.7)
	tw.parallel().tween_property(l, "modulate:a", 0.0, 0.25).set_delay(0.45)
	tw.tween_callback(l.queue_free)


## a damage counter (DmgNum.damage_number); crit: true or a kind ('hit' | 'core' | 'crit' | 'shock' | 'acid')
func damage_number(parent: Node, p: Vector3, amount: float, crit: Variant = false) -> void:
	if not ensure(parent):
		return
	var kind: String = crit if crit is String else ("crit" if crit else "hit")
	InkFX.damage_number(p.x, p.y, p.z, amount, kind)
