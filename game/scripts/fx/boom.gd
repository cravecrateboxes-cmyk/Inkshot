class_name Boom
extends RefCounted
## Port of Inkbolt src/game/boom.js (IB.Boom): comic VFX. Explosions, debris, sparks, arcs, onomatopoeia words,
## shell casings, explosive canisters and screen ink. Everything is pooled at init and drawn by a handful of
## instanced batches that only draw while something in them is alive:
##   puffs    toon fireball / smoke spheres (shaders/fx/fx_puff)                                        1 draw
##   cards    flat comic cards from one atlas: flash bursts, rings, speed lines, sparks, chips, dust,
##            arcs, stars, bubbles, drips, tracers (shaders/fx/fx_card)                                 1 draw
##   words    onomatopoeia, drawn over the world after the post stack (overlay viewport)               1 draw
##   debris   gears / bolts / plates / springs + per-robot parts with ink outlines                  <= 9 draws
##   casings  shells from the gun's EJECT socket (viewmodel scene: Boom.init_casings)                  1 draw
##   cans     explosive canisters
## Static API: the snake_case of the JS names, same argument order (IB.Boom.explode(x, y, z, kind, sMul, quiet) ->
## Boom.explode(x, y, z, kind, s_mul, quiet)). Colours are 0xRRGGBB; -1 stands for JS `undefined`.
## Driven by InkFX.init / InkFX.update / InkFX.clear, as boom.js hooks itself into IB.FX.

const PAL := InkLook.PAL

# ---------------- pure rules ----------------
## how hard the campaign hits: 1.0 on level 1, +0.15 a level, capped at 2.2 (level 9 on)
static func intensity(L: float) -> float:
	L = maxf(1.0, L if L != 0.0 else 1.0)
	return minf(2.2, 1.0 + 0.15 * (L - 1.0))
## explosive canisters per zone: none on levels 1-2, then 1, 2, 3, up to 4
static func canisters_per_zone(L: float) -> int:
	if L == 0.0:
		L = 1.0
	return 0 if L < 3.0 else mini(4, int(floor((L - 1.0) / 2.0)))
## chance that a wreck throws a chain of secondary scrap pops (cosmetic)
static func chain_chance(L: float) -> float:
	if L == 0.0:
		L = 1.0
	return 0.0 if L < 2.0 else minf(0.55, 0.08 * (L - 1.0))
## chance of a comic word on a robot death (big blasts always get one)
static func word_chance(L: float, big: bool) -> float:
	if L == 0.0:
		L = 1.0
	return 1.0 if big else minf(0.85, 0.4 + 0.06 * (L - 1.0))
## open: func(i, j) -> bool for nav cells; true when every cell within rc cells of (i, j) is open
static func clear_patch(open: Callable, i: int, j: int, rc: int) -> bool:
	for dj in range(-rc, rc + 1):
		for di in range(-rc, rc + 1):
			if di * di + dj * dj > rc * rc + 1:
				continue
			if not open.call(i + di, j + dj):
				return false
	return true
## canister rules: hp, fuse when shot (telegraphed by a red ring), fuse when a blast reaches it, blast
const CAN := {"hp": 24.0, "fuse": 0.55, "chainFuse": 0.2, "radius": 3.4, "dmgPlayer": 30.0, "dmgRobots": 90.0, "gap": 6.0, "fromEntry": 7.0, "fromSpawn": 3.0, "fromGate": 5.0}

# card atlas cells
const C_BURST := 0
const C_CLOUD := 1
const C_RING := 2
const C_STREAK := 3
const C_CHIP := 4
const C_STAR := 5
const C_DUST := 6
const C_LINES := 7
const C_DOTS := 8
const C_ZIG0 := 9
const C_ZIG1 := 10
const C_BUBBLE := 11
const C_DRIP := 12
const C_EMBER := 13
const C_PETAL := 14
const C_SHINE := 15
const WORDS := ["KRAK!", "BLAM!", "ZZAP!", "KA-BOOM!", "KRUNCH!", "POW!", "BOOM!", "FWOOM!", "CLANG!", "WHAM!", "KA-CHUNK!", "KA-POW!"]
const ALIAS := {"BLAM": "BLAM!", "KRUNCH": "KRUNCH!", "CLANG": "CLANG!", "FWOOM": "FWOOM!", "ZAP": "ZZAP!", "KA-CHUNK": "KA-CHUNK!", "KRAK": "KRAK!", "POW": "POW!", "BOOM": "BOOM!", "WHAM": "WHAM!"}

const CARD_CAP := 480
const PUFF_CAP := 200
const WORD_CAP := 6
const EVENT_CAP := 48
const FALL_CAP := 12
const CAN_CAP := 40
const CASE_CAP := 24
const M_BILL := 0
const M_GROUND := 1
const M_STREAK := 2
const M_SEG := 3
const M_TRACER := 4
const E_OUT := 0
const E_POP := 1
const E_LIN := 2
const P_FIRE := 0
const P_SMOKE := 1
const F_WORD := 1
const F_SCORCH := 2
const F_RING := 4
const F_QUIET := 8
const F_NOCHAIN := 16
const F_NOSHAKE := 32
const SPARK_COLS := [0xFFE15A, 0xFFB21E, 0xFFFDF7, 0xFF8A3D]
const FW_COLS := [0x12C7B6, 0xFF7FB0, 0xFFB21E, 0x8A6CD8, 0x8ED2FF, 0x5BCF4A]

# ---------------- explosion flavours ----------------
const FLAV := {
	"crawler": {"S": 1.0, "words": [0, 5, 4], "debris": 5, "parts": ["BOT_CRAWLER_Leg"], "nParts": 2, "color": 0xC9CFD6, "sound": 0.6},
	"gunner": {"S": 1.32, "words": [1, 0, 6], "debris": 7, "parts": ["BOT_GUNNER_Lid", "BOT_GUNNER_Wheel"], "nParts": 2, "color": 0x4FA36A, "sound": 0.75},
	"bomber": {"S": 0.75, "words": null, "debris": 3, "parts": ["BOT_BOMBER_Cap"], "nParts": 1, "color": 0x3E86D8, "sound": 0.0},
	"drone": {"S": 1.18, "words": [0, 6, 9], "debris": 5, "parts": ["BOT_DRONE_Rotor", "BOT_DRONE_Lid"], "nParts": 2, "color": 0xE2483D, "sound": 0.8},
	# Soldier: armour plates in its own colour, the helmet pops off spinning, a blue burst where the shield cell blows
	"soldier": {"S": 1.4, "words": [0, 4, 10], "debris": 8, "parts": ["BOT_SOLDIER_ArmL", "BOT_SOLDIER_Shin"], "nParts": 2, "color": 0x9EA5B0, "sound": 0.8},
	"soldierHelm": {"S": 1.0, "words": null, "debris": 0, "parts": ["BOT_SOLDIER_HelmA", "BOT_SOLDIER_HelmB", "BOT_SOLDIER_HelmC"], "nParts": 0, "color": 0xFFFFFF, "sound": 0.0},
	# Blade Bot: the hub flies off with its blade still turning, sparks (blue arcs for the Voltaxe)
	"blader": {"S": 1.2, "words": [8, 0, 5], "debris": 6, "parts": ["BOT_BLADER_Hub"], "nParts": 1, "color": 0x8A6CD8, "sound": 0.75},
	"bladerWpn": {"S": 1.0, "words": null, "debris": 0, "parts": ["BOT_BLADER_Katana", "BOT_BLADER_Axe"], "nParts": 0, "color": 0xFFFFFF, "sound": 0.0},
	# levels 20+: the Grenadier blows like a Soldier; the Robot Trooper sheds gunmetal plates; the Hawk drops like a Drone
	"grenadier": {"S": 1.4, "words": [0, 4, 10], "debris": 8, "parts": ["BOT_SOLDIER_ArmL", "BOT_SOLDIER_Shin"], "nParts": 2, "color": 0x9EA5B0, "sound": 0.8},
	"mech": {"S": 1.4, "words": [1, 0, 10], "debris": 9, "parts": ["BOT_SOLDIER_Shin", "BOT_CRAWLER_Leg"], "nParts": 2, "color": 0x5E6670, "sound": 0.85},
	"hawk": {"S": 1.25, "words": [0, 6, 9], "debris": 6, "parts": ["BOT_HAWK_Rotor", "BOT_HAWK_Fan"], "nParts": 2, "color": 0x363B47, "sound": 0.85},
	# levels 35+: the Jet Trooper drops out of the air like a Hawk and sheds its pods; the Rocket Soldier blows like a Soldier
	"jet": {"S": 1.5, "words": [1, 6, 10], "debris": 9, "parts": ["BOT_JET_Pod", "BOT_JET_Lid", "BOT_JET_Shin"], "nParts": 3, "color": 0x2A2D34, "sound": 0.95},
	"rocketeer": {"S": 1.4, "words": [0, 4, 10], "debris": 8, "parts": ["BOT_SOLDIER_ArmL", "BOT_SOLDIER_Shin"], "nParts": 2, "color": 0x9EA5B0, "sound": 0.8},
	"blast": {"S": 1.75, "words": [3, 6, 7], "debris": 5, "parts": null, "nParts": 0, "color": 0x3E86D8, "big": true, "sound": 0.0},
	"canister": {"S": 2.0, "words": [3, 6, 7], "debris": 6, "parts": null, "nParts": 0, "color": 0xF0443A, "big": true, "sound": 0.0},
	"chain": {"S": 0.95, "words": [4, 10], "debris": 2, "parts": null, "nParts": 0, "color": 0xFFB21E, "sound": 0.0},
	"pop": {"S": 0.48, "words": null, "debris": 1, "parts": null, "nParts": 0, "color": 0xC9CFD6, "sound": 0.25},
	"big": {"S": 1.6, "words": [3, 6, 9], "debris": 9, "parts": null, "nParts": 0, "color": 0x7D8796, "big": true, "sound": 1.0},
}
## tactical look: the hit's surface class picks the impact effect (classes: 0 paint, 1 concrete, 2 metal, 3 painted
## metal, 4 wood, 5 fabric, 6 soil, 7 vegetation, 8 rock, 9 brick, 10 tile, 11 glass, 12 rubber, 13 snow, 14 water, 15 emissive)
const CLS_COL := {0: 0xCFC8BC, 1: 0xB9B3A8, 4: 0x9A6E44, 5: 0x8C8478, 6: 0x8A6E4E, 7: 0x6E8A44, 8: 0xA39D92, 9: 0xA45A42, 10: 0xD8D4CC, 12: 0x3A383C, 13: 0xF2F4F8}
const CASE_SKIP := {"handcannon": true}
# fire ramp (paper, yellow, amber, tangerine, red, cooling ink) then smoke (two inks)
const RAMP_HEX := [0xFFFDF7, 0xFFE15A, 0xFFB21E, 0xFF8A3D, 0xF0443A, 0x4A3A48, 0x4A3F55, 0x2A2433]

class Card:
	var on := false
	var idx := 0; var mode := 0; var cell := 0
	var x := 0.0; var y := 0.0; var z := 0.0
	var vx := 0.0; var vy := 0.0; var vz := 0.0
	var g := 0.0; var drag := 0.0; var t := 0.0; var life := 1.0
	var s0 := 0.0; var s1 := 0.0; var ease := 0; var fd := 0.6; var a0 := 1.0
	var rot := 0.0; var vr := 0.0; var w := 0.1; var st := 0.0
	var ex := 0.0; var ey := 0.0; var ez := 0.0; var sp := 0.0; var seg := 0.0
	var flick := 0.0; var ft := 0.0; var floor := -99.0
	var r := 1.0; var gg := 1.0; var b := 1.0
	var dx := 1.0; var dy := 0.0; var dz := 0.0

class Puff:
	var on := false
	var idx := 0; var kind := 0
	var x := 0.0; var y := 0.0; var z := 0.0
	var vx := 0.0; var vy := 0.0; var vz := 0.0
	var buoy := 0.0; var drag := 0.0; var t := 0.0; var life := 1.0; var s1 := 1.0; var sq := 1.0
	var seed := 0.0; var hl := 0.6; var ramp := 0.0

class Deb:
	var on := false
	var x := 0.0; var y := 0.0; var z := 0.0
	var vx := 0.0; var vy := 0.0; var vz := 0.0
	var rx := 0.0; var ry := 0.0; var rz := 0.0
	var wx := 0.0; var wy := 0.0; var wz := 0.0
	var t := 0.0; var life := 2.0; var s := 1.0; var rest := 0.05; var smoke := -1.0; var idx := 0

class Bin:
	var name := ""
	var mesh: FxAssets.Batch
	var pool: Array[Deb] = []
	var hi := -1; var n := 0; var cap := 0

class Word:
	var on := false
	var t := 0.0; var x := 0.0; var y := 0.0; var z := 0.0
	var size := 2.0; var id := 0; var tilt := 0.0; var idx := 0

class Ev:
	var on := false
	var kind := 0; var x := 0.0; var y := 0.0; var z := 0.0; var t := 0.0; var s := 1.0

class Faller:
	var on := false
	var x := 0.0; var y := 0.0; var z := 0.0; var vy := 0.0; var t := 0.0; var smoke := 0.0
	var quiet := false; var base := 0.0; var f: Dictionary = {}

class Can:
	var on := false
	var idx := 0; var state := 0; var def: Variant = null
	var x := 0.0; var z := 0.0; var zone := 0; var box: Variant = null
	var hp := 0.0; var fuse := 0.0; var fuse0 := 1.0; var flash := 0.0; var t := 0.0; var hiss := 0.0
	var node: MeshInstance3D

class Casing:
	var on := false
	var t := 0.0
	var x := 0.0; var y := 0.0; var z := 0.0
	var vx := 0.0; var vy := 0.0; var vz := 0.0
	var rx := 0.0; var ry := 0.0; var rz := 0.0
	var wx := 0.0; var wy := 0.0; var wz := 0.0
	var s := 1.0; var idx := 0

static var ready := false
static var I := 1.0                      ## B.I: intensity of the level
static var lvl := 1.0                    ## B.lvl
static var dust_col := 0xE6DCC8          ## B.dustCol
static var wall_col := 0xF0E8D8          ## B.wallCol
static var word_t := 9.0                 ## B.wordT
static var scene: Node
static var root: Node3D
static var card_mesh: FxAssets.Batch
static var word_mesh: FxAssets.Batch
static var puff_mesh: FxAssets.Batch
static var case_mesh: FxAssets.Batch
static var puff_mat: ShaderMaterial
static var word_mat: ShaderMaterial
static var can_mat: ShaderMaterial
static var screen: FxScreenInk           ## B.Screen
static var cards: Array[Card] = []
static var puffs: Array[Puff] = []
static var words: Array[Word] = []
static var events: Array[Ev] = []
static var fallers: Array[Faller] = []
static var cans: Array[Can] = []
static var casings: Array[Casing] = []
static var bins: Array[Bin] = []
static var BIN := {}
static var bin_lists := {}               # flavour name -> Array[Bin] (f.binList)
static var n_cards := 0
static var card_hint := 0
static var card_hi := -1
static var n_puffs := 0
static var puff_hint := 0
static var puff_hi := -1
static var level_zones: Variant = null   # B.level (zones: visibility of a canister's zone)
static var _dummy_card := Card.new()
static var _dummy_puff := Puff.new()
static var _dummy_deb := Deb.new()
static var _cam := Vector3.ZERO
static var _ramp := PackedFloat32Array()
static var _layer: CanvasLayer
static var _word_view: SubViewport
static var _word_cam: Camera3D
static var _word_rect: TextureRect
static var _can_src := {"type": "canister", "x": 0.0, "z": 0.0, "proj": true}
## bench / tests: fixed smoke light (uPuffK) instead of the viewmodel light link; null = follow InkLook
static var puff_k_override: Variant = null
## words are drawn after the post stack in their own viewport (Inkbolt: IB.Post.overlay). false = in the world scene.
static var words_overlay := true


static func _ps() -> float:
	return InkFX.particle_scale if InkFX.particle_scale > 0.0 else 1.0


## boom.js cnt(n): a count scaled by the quality tier, the fraction rolled
static func cnt(n: float) -> int:
	var k := n * _ps()
	var fl := floorf(k)
	return int(fl) + (1 if FxRand.r() < k - fl else 0)


static func _reduce() -> bool:
	return FxEnv.reduce_flash


static func _sfx(name: String, x: float, z: float, gain := 1.0, pitch := 1.0) -> void:
	Sfx.at(name, Vector3(x, 0.0, z), gain, pitch)


static func _hex(hex: int) -> Vector3:
	return Vector3(((hex >> 16) & 255) / 255.0, ((hex >> 8) & 255) / 255.0, (hex & 255) / 255.0)


# ---------------- init ----------------
static func init(scene_root: Node) -> void:
	if ready and is_instance_valid(root) and root.get_parent() == scene_root:
		return
	shutdown()
	scene = scene_root
	root = Node3D.new()
	root.name = "Boom"
	scene_root.add_child(root)
	# cards
	card_mesh = FxAssets.Batch.new(FxAssets.plane(1, 1), FxAssets.material("fx_card", {"u_map": FxAssets.tex("boom_cards"), "u_card_ink": _hex(PAL["ink"]), "u_card_paper": _hex(PAL["paper"])}, true, 6), CARD_CAP, root, "Cards")
	cards.clear()
	for i in CARD_CAP:
		cards.append(Card.new())
	n_cards = 0; card_hint = 0; card_hi = -1
	# 2D layers: screen ink, word overlay
	_layer = CanvasLayer.new()
	_layer.name = "BoomLayer"
	_layer.layer = -6
	root.add_child(_layer)
	# words
	word_mat = FxAssets.material("fx_word", {"u_map": FxAssets.tex("boom_words"), "u_premul": words_overlay}, false, 20)
	var word_parent: Node = root
	if words_overlay:
		_word_view = SubViewport.new()
		_word_view.name = "WordView"
		_word_view.own_world_3d = true
		_word_view.transparent_bg = true
		_word_view.msaa_3d = Viewport.MSAA_DISABLED
		_word_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
		_word_view.size = Vector2i(16, 16)
		root.add_child(_word_view)
		var env := Environment.new()
		env.background_mode = Environment.BG_CLEAR_COLOR
		env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
		_word_cam = Camera3D.new()
		_word_cam.environment = env
		_word_view.add_child(_word_cam)
		_word_cam.current = true
		word_parent = _word_view
		_word_rect = TextureRect.new()
		_word_rect.name = "Words"
		_word_rect.texture = _word_view.get_texture()
		_word_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
		_word_rect.stretch_mode = TextureRect.STRETCH_SCALE
		_word_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var cm := CanvasItemMaterial.new()
		cm.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
		_word_rect.material = cm
		_word_rect.visible = false
		_layer.add_child(_word_rect)
	word_mesh = FxAssets.Batch.new(FxAssets.plane(1, 1), word_mat, WORD_CAP, word_parent, "WordCards")
	words.clear()
	for i in WORD_CAP:
		var w := Word.new()
		w.idx = i
		words.append(w)
	# toon puffs
	puff_mat = FxAssets.material("fx_puff", {"u_puff_ink": _hex(PAL["ink"]), "u_hl": _hex(0xFFF8D8), "u_shade": Vector3(0.68, 0.58, 0.8),
		"u_light": Vector3(-0.42, 0.78, 0.46).normalized(), "u_dot": 6.0, "u_puff_k": Vector3.ONE})
	puff_mesh = FxAssets.Batch.new(FxAssets.geo("puff"), puff_mat, PUFF_CAP, root, "PuffSpheres")
	puffs.clear()
	for i in PUFF_CAP:
		puffs.append(Puff.new())
	n_puffs = 0; puff_hint = 0; puff_hi = -1
	_ramp.resize(24)
	for i in 8:
		var c := _hex(RAMP_HEX[i])
		_ramp[i * 3] = c.x; _ramp[i * 3 + 1] = c.y; _ramp[i * 3 + 2] = c.z
	# debris
	bins.clear(); BIN.clear(); bin_lists.clear()
	var dmat := InkLook.toon_material({"look": "actor", "surf": InkLook.surf_flat(3, 0.4)})
	_make_bin("gear", FxAssets.geo("gear"), dmat, 40)
	_make_bin("bolt", FxAssets.geo("bolt"), dmat, 40)
	_make_bin("plate", FxAssets.geo("plate"), dmat, 48)
	_make_bin("spring", FxAssets.geo("spring"), dmat, 16)
	var pmat := InkLook.toon_material({"map": InkLook.palette("bots"), "baked": InkLook.BAKED["bots"], "look": "actor", "surf": InkLook.surf_texture("bots")})
	for k: String in FLAV.keys():
		var f: Dictionary = FLAV[k]
		if f["parts"] == null:
			continue
		var list: Array[Bin] = []
		for pname: String in f["parts"]:
			if not FxAssets.has_mesh("bots", pname):
				continue
			if not BIN.has(pname):
				_make_bin(pname, FxAssets.glb_mesh("bots", pname), pmat, 10)
			list.append(BIN[pname])
		if not list.is_empty():
			bin_lists[k] = list
	# canisters: one mesh instance each (the flash is a per-instance uniform of the toon material)
	can_mat = InkLook.toon_material({"look": "actor", "surf": InkLook.surf_flat(3, 0.45)})
	cans.clear()
	for i in CAN_CAP:
		var c := Can.new()
		c.idx = i
		c.node = MeshInstance3D.new()
		c.node.mesh = FxAssets.geo("canister")
		c.node.material_override = can_mat
		c.node.visible = false
		c.node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(c.node)
		cans.append(c)
	events.clear()
	for i in EVENT_CAP:
		events.append(Ev.new())
	fallers.clear()
	for i in FALL_CAP:
		fallers.append(Faller.new())
	casings.clear()
	for i in CASE_CAP:
		var cs := Casing.new()
		cs.idx = i
		casings.append(cs)
	dust_col = 0xE6DCC8; wall_col = 0xF0E8D8
	screen = FxScreenInk.new()
	screen.name = "ScreenInk"
	_layer.add_child(screen)
	ready = true


## casings live in the viewmodel scene (R.vmScene): give its root once the viewmodel exists
static func init_casings(vm_scene_root: Node) -> void:
	if case_mesh != null and is_instance_valid(case_mesh.node):
		case_mesh.node.queue_free()
	case_mesh = FxAssets.Batch.new(FxAssets.geo("casing"), InkLook.toon_material({"uni": "vm"}), CASE_CAP, vm_scene_root, "Casings")
	(case_mesh.node.material_override as ShaderMaterial).render_priority = 12


static func shutdown() -> void:
	if is_instance_valid(root):
		root.queue_free()
	if case_mesh != null and is_instance_valid(case_mesh.node):
		case_mesh.node.queue_free()
	case_mesh = null
	root = null
	screen = null
	_word_view = null
	_word_cam = null
	_word_rect = null
	ready = false


static func _make_bin(name: String, mesh: Mesh, mat: Material, cap: int) -> Bin:
	var bin := Bin.new()
	bin.name = name
	bin.cap = cap
	bin.mesh = FxAssets.Batch.new(mesh, mat, cap, root, "Deb_" + name)
	for i in cap:
		var d := Deb.new()
		d.idx = i
		bin.pool.append(d)
	bins.append(bin)
	BIN[name] = bin
	return bin


static func clear() -> void:
	if not ready:
		return
	for i in CARD_CAP:
		cards[i].on = false
		card_mesh.zero(i)
	n_cards = 0; card_hint = 0
	for i in PUFF_CAP:
		puffs[i].on = false
		puff_mesh.zero(i)
	n_puffs = 0; puff_hint = 0
	for w in words:
		w.on = false
	for e in events:
		e.on = false
	for f in fallers:
		f.on = false
	for c in casings:
		c.on = false
	for b in bins:
		b.n = 0
		for i in b.cap:
			b.pool[i].on = false
			b.mesh.zero(i)
	if screen != null:
		screen.clear()


static func stats() -> Dictionary:
	var dn := 0
	for b in bins:
		for d in b.pool:
			if d.on:
				dn += 1
	var wn := 0
	for w in words:
		if w.on:
			wn += 1
	var en := 0
	for e in events:
		if e.on:
			en += 1
	var cs := 0
	for c in casings:
		if c.on:
			cs += 1
	var fn := 0
	for f in fallers:
		if f.on:
			fn += 1
	return {"cards": n_cards, "puffs": n_puffs, "debris": dn, "words": wn, "events": en, "casings": cs, "intensity": I, "level": lvl, "cans": canisters().size(), "fallers": fn}


# ---------------- pools ----------------
static func card(cell: int, mode: int, x: float, y: float, z: float, life: float, s0: float, s1: float, color := -1) -> Card:
	var limit := roundi(CARD_CAP * (0.45 + 0.55 * _ps()))
	if not ready or n_cards >= limit:
		return _dummy_card
	var c: Card = null
	var i := card_hint
	while i < CARD_CAP:
		if not cards[i].on:
			c = cards[i]
			card_hint = i + 1
			break
		i += 1
	if c == null:
		return _dummy_card
	c.on = true; n_cards += 1; c.idx = i
	c.mode = mode; c.cell = cell; c.x = x; c.y = y; c.z = z; c.vx = 0.0; c.vy = 0.0; c.vz = 0.0; c.g = 0.0; c.drag = 0.0; c.t = 0.0; c.life = life
	c.s0 = s0; c.s1 = s1; c.ease = E_OUT; c.fd = 0.6; c.a0 = 1.0; c.rot = FxRand.r() * TAU; c.vr = 0.0; c.w = 0.06; c.st = 0.0
	c.flick = 0.0; c.ft = 0.0; c.floor = -99.0; c.dx = 1.0; c.dy = 0.0; c.dz = 0.0
	var hex := 0xFFFFFF if color < 0 else color
	c.r = ((hex >> 16) & 255) / 255.0; c.gg = ((hex >> 8) & 255) / 255.0; c.b = (hex & 255) / 255.0
	if i > card_hi:
		card_hi = i
	return c


static func roomy() -> bool:
	return n_cards < CARD_CAP * (0.45 + 0.55 * _ps()) * 0.7


static func _free_card(c: Card) -> void:
	c.on = false
	n_cards -= 1
	if c.idx < card_hint:
		card_hint = c.idx


static func puff(kind: int, x: float, y: float, z: float, s1: float, life: float, delay := 0.0) -> Puff:
	var limit := roundi(PUFF_CAP * (0.4 + 0.6 * _ps()))
	if not ready or n_puffs >= limit:
		return _dummy_puff
	var p: Puff = null
	var i := puff_hint
	while i < PUFF_CAP:
		if not puffs[i].on:
			p = puffs[i]
			puff_hint = i + 1
			break
		i += 1
	if p == null:
		return _dummy_puff
	p.on = true; n_puffs += 1; p.idx = i; p.kind = kind; p.x = x; p.y = y; p.z = z; p.vx = 0.0; p.vy = 0.0; p.vz = 0.0; p.t = -delay; p.life = life; p.s1 = s1
	p.sq = 0.85 + FxRand.r() * 0.25; p.seed = FxRand.r() * 50.0; p.hl = 0.7 if kind == P_FIRE else 0.28
	p.buoy = 2.2 if kind == P_FIRE else 1.1; p.drag = 3.2 if kind == P_FIRE else 1.4; p.ramp = 1.0
	if i > puff_hi:
		puff_hi = i
	return p


static func _free_puff(p: Puff) -> void:
	p.on = false
	n_puffs -= 1
	if p.idx < puff_hint:
		puff_hint = p.idx


static func debris(bin: Bin, x: float, y: float, z: float, power: float, color := -1, scale := 1.0) -> Deb:
	if bin == null:
		return _dummy_deb
	var e: Deb = null
	for i in bin.cap:
		if not bin.pool[i].on:
			e = bin.pool[i]
			break
	if e == null:
		return _dummy_deb
	e.on = true; bin.n += 1; e.t = 0.0; e.life = FxRand.rnd(1.5, 2.3); e.x = x; e.y = y; e.z = z
	var a := FxRand.r() * TAU
	var sp := power * FxRand.rnd(0.45, 1.1)
	e.vx = cos(a) * sp; e.vz = sin(a) * sp; e.vy = FxRand.rnd(3, 6.5) * minf(1.5, 0.6 + power * 0.12)
	e.rx = FxRand.r() * TAU; e.ry = FxRand.r() * TAU; e.rz = FxRand.r() * TAU
	e.wx = FxRand.rnd(-16, 16); e.wy = FxRand.rnd(-12, 12); e.wz = FxRand.rnd(-16, 16)
	e.s = (scale if scale != 0.0 else 1.0) * (1.0 if bin.name.begins_with("BOT_") else 1.6); e.rest = 0.05 * e.s
	e.smoke = 0.0 if FxRand.r() < 0.35 + 0.15 * (I - 1.0) else -1.0
	var c := _hex(0xFFFFFF if color < 0 else color)
	bin.mesh.set_color(e.idx, c.x, c.y, c.z)
	if e.idx > bin.hi:
		bin.hi = e.idx
	return e


static func spark_burst(x: float, y: float, z: float, n: int, speed: float, nx: float, ny: float, nz: float, spread: float, color := -1, life := 0.0) -> void:
	for i in n:
		var lf := (life if life != 0.0 else 0.4) * FxRand.rnd(0.6, 1.2)
		var col: int = SPARK_COLS[int(FxRand.r() * 4.0)] if color < 0 else color
		var c := card(C_STREAK, M_STREAK, x, y, z, lf, 0.05, 0.02, col)
		var dx := nx + FxRand.rnd(-spread, spread)
		var dy := ny + FxRand.rnd(-spread, spread) + 0.25
		var dz := nz + FxRand.rnd(-spread, spread)
		var L := sqrt(dx * dx + dy * dy + dz * dz)
		if L == 0.0:
			L = 1.0
		var sp := speed * FxRand.rnd(0.5, 1.15)
		c.vx = dx / L * sp; c.vy = dy / L * sp; c.vz = dz / L * sp; c.g = 14.0; c.drag = 1.2; c.w = 0.06 + speed * 0.004; c.st = 0.055; c.fd = 0.5; c.floor = 0.02; c.ease = E_LIN


## B.sparks(x, y, z, nx, ny, nz, n, color)
static func sparks(x: float, y: float, z: float, nx: float, ny: float, nz: float, n: float, color := -1) -> void:
	spark_burst(x, y, z, cnt(n), 5.0, nx, ny if ny != 0.0 else 0.4, nz, 0.9, color, 0.32)


# flat flash cards sit a little in front of what they flash (toward the camera) so the fireball never hides them
static func flash(x: float, y: float, z: float, size: float, color: int, life: float, cell := C_BURST) -> Card:
	var red := _reduce()
	var cam := FxEnv.cam()
	if cam != null:
		var cp := cam.global_position
		var dx := cp.x - x
		var dy := cp.y - y
		var dz := cp.z - z
		var d := sqrt(dx * dx + dy * dy + dz * dz)
		if d == 0.0:
			d = 1.0
		var o := minf(size * 0.3, d * 0.4)
		x += dx / d * o; y += dy / d * o; z += dz / d * o
	var c := card(cell, M_BILL, x, y, z, life, size * 0.35, size * (0.8 if red else 1.0), color)
	c.ease = E_POP; c.a0 = 0.45 if red else 1.0; c.fd = 0.35
	return c


## the comic explosion: layered flash, toon fire puffs, ink smoke, sparks, embers, debris, ring, scorch, word,
## shake / hit-stop, and (later levels) a chain of secondary scrap pops
static func _explode(x: float, y: float, z: float, fname: String, s_mul: float, flags: int, part_color := -1) -> void:
	if not ready:
		return
	var f: Dictionary = FLAV[fname]
	var S: float = f["S"] * (s_mul if s_mul != 0.0 else 1.0)
	var sz := S * (0.88 + 0.12 * I)
	var red := _reduce()
	var c: Card
	var p: Puff
	var a := 0.0
	# the floor under the blast: a deck or stair top on levels with walkable surfaces (zones.js), else the ground (0)
	var fy := FxEnv.floor_y(x, z, y)
	var ground := y - fy < 1.7
	var big := S * I >= 1.6
	# 1. flash: amber starburst, red cloud behind, speed lines and halftone dots for the big ones
	flash(x, y, z, sz * 1.8, PAL["amber"], 0.16)
	c = flash(x, y, z, sz * 2.25, PAL["red"], 0.17, C_CLOUD); c.t = -0.02
	if big:
		c = card(C_LINES, M_BILL, x, y, z, 0.16, sz * 2.2, sz * 3.6, PAL["ink"]); c.a0 = 0.45 if red else 0.9; c.fd = 0.3
		c = card(C_DOTS, M_BILL, x, y, z, 0.24, sz * 1.6, sz * 3.2, PAL["amber"]); c.a0 = 0.4 if red else 0.85; c.fd = 0.4
	# 2. toon fire puffs
	var nf := maxi(3, cnt((4.0 + 3.2 * S) * pow(I, 0.8)))
	for i in nf:
		a = FxRand.r() * TAU
		var el := FxRand.rnd(-0.2, 1)
		var rr := FxRand.rnd(0.05, 0.42) * S
		var ps1 := FxRand.rnd(0.3, 0.52) * sz * (1.0 if i > 0 else 1.35)
		var plife := FxRand.rnd(0.36, 0.56)
		p = puff(P_FIRE, x + cos(a) * rr, y + el * 0.3 * S + 0.05, z + sin(a) * rr, ps1, plife, i * 0.012)
		p.vx = cos(a) * FxRand.rnd(1, 2.6) * S; p.vz = sin(a) * FxRand.rnd(1, 2.6) * S; p.vy = FxRand.rnd(0.4, 2.4) * S
	# 3. ink smoke: billows out of the top of the fireball and climbs as a column after the fire is gone
	var ns := maxi(2, cnt((3.0 + 2.6 * S) * pow(I, 0.7)))
	for i in ns:
		a = FxRand.r() * TAU
		var rr2 := FxRand.rnd(0.05, 0.45) * S
		var sy := y + FxRand.rnd(0.25, 0.75) * S
		var ss1 := FxRand.rnd(0.4, 0.7) * sz
		var slife := FxRand.rnd(1.1, 1.7)
		var sdelay := FxRand.rnd(0.05, 0.16) + i * 0.025
		p = puff(P_SMOKE, x + cos(a) * rr2, sy, z + sin(a) * rr2, ss1, slife, sdelay)
		p.vx = cos(a) * FxRand.rnd(0.3, 1.1); p.vz = sin(a) * FxRand.rnd(0.3, 1.1); p.vy = FxRand.rnd(1.4, 2.6) * sqrt(S)
	# 4. sparks + embers
	spark_burst(x, y, z, cnt((8.0 + 7.0 * S) * I), 9.0 * sqrt(S), 0, 0.35, 0, 1, -1, 0.5)
	var ne := cnt(3.0 * S * I) if roomy() else 0
	for i in ne:
		var ex := x + FxRand.rnd(-0.3, 0.3) * S
		var ey := y + FxRand.rnd(0, 0.4) * S
		var ez := z + FxRand.rnd(-0.3, 0.3) * S
		var elife := FxRand.rnd(0.6, 1.1)
		var ecol: int = PAL["amber"] if FxRand.r() < 0.5 else 0xFFE15A
		c = card(C_EMBER, M_BILL, ex, ey, ez, elife, 0.07, 0.03, ecol)
		c.vx = FxRand.rnd(-2.5, 2.5); c.vy = FxRand.rnd(2, 5); c.vz = FxRand.rnd(-2.5, 2.5); c.g = 5.0; c.drag = 1.5; c.ease = E_LIN
	# 5. debris: plates in the robot's colour, gears, bolts, springs, and the robot's own parts
	var nd := roundi(f["debris"] * I * sqrt(_ps()) * FxRand.rnd(0.8, 1.2))
	var pw := 2.6 + 1.6 * S
	for i in nd:
		var k := FxRand.r()
		if k < 0.38:
			debris(BIN.get("plate"), x, y, z, pw, part_color if part_color > 0 else int(f["color"]), FxRand.rnd(0.7, 1.15))
		elif k < 0.62:
			debris(BIN.get("gear"), x, y, z, pw, 0xFFFFFF, FxRand.rnd(0.7, 1.3))
		elif k < 0.88:
			debris(BIN.get("bolt"), x, y, z, pw, 0xFFFFFF, FxRand.rnd(0.8, 1.3))
		else:
			debris(BIN.get("spring"), x, y, z, pw, 0xFFFFFF, FxRand.rnd(0.8, 1.1))
	if bin_lists.has(fname):
		var bl: Array = bin_lists[fname]
		for i in int(f["nParts"]):
			debris(bl[i % bl.size()], x, y, z, pw * 0.8, 0xFFFFFF, 1.0)
	# 6. shock ring along the floor (an air ring when it blows up high)
	if flags & F_RING:
		if ground:
			c = card(C_RING, M_GROUND, x, fy + 0.05, z, 0.32, sz * 0.5, sz * 3.4, 0xFFF1D6); c.fd = 0.45
		else:
			c = card(C_RING, M_BILL, x, y, z, 0.26, sz * 0.4, sz * 2.8, 0xFFF1D6); c.fd = 0.4
		# dust kicked out along the floor
		if ground:
			var nk := cnt(3.0 + 2.0 * S)
			for i in nk:
				a = FxRand.r() * TAU
				var dlife := FxRand.rnd(0.6, 0.9)
				var ds1 := FxRand.rnd(0.7, 1.1) * S
				c = card(C_DUST, M_BILL, x + cos(a) * 0.4 * S, fy + 0.25, z + sin(a) * 0.4 * S, dlife, 0.3 * S, ds1, dust_col)
				c.vx = cos(a) * 3.2 * S; c.vz = sin(a) * 3.2 * S; c.vy = 0.4; c.drag = 3.5; c.fd = 0.45; c.a0 = 0.9
	# 7. scorch on the floor
	if (flags & F_SCORCH) and ground:
		InkFX.decal(x, fy + 0.012, z, 0, 1, 0, "scorch", 1.3 * sz + 0.3)
	# 8. the word
	var is_big: bool = f.get("big", false)
	if (flags & F_WORD) and not (flags & F_QUIET) and f["words"] != null and FxRand.r() < word_chance(lvl, is_big):
		var wl: Array = f["words"]
		word(wl[int(FxRand.r() * wl.size())], x, y + 0.6 * S + 0.55, z, 1.2 + 0.6 * S + 0.12 * (I - 1.0), is_big)
	# 9. shake, hit-stop, screen ink
	if not (flags & (F_QUIET | F_NOSHAKE)):
		feel(x, y, z, S)
	# 10. scrap chain: secondary pops ripple out of the wreck (cosmetic)
	if not (flags & F_NOCHAIN) and fname != "pop" and FxRand.r() < chain_chance(lvl):
		var np := 1 + int(floor(FxRand.r() * I + 0.3 * (I - 1.0)))
		for i in np:
			a = FxRand.r() * TAU
			var d := FxRand.rnd(0.7, 1.9) * maxf(0.8, S)
			var et := 0.16 + i * FxRand.rnd(0.1, 0.2)
			var es := FxRand.rnd(0.8, 1.2)
			event(1, x + cos(a) * d, maxf(0.3, y * 0.6), z + sin(a) * d, et, es)
	if f["sound"] > 0.0:
		_sfx("boom", x, z, f["sound"] * 0.55, 1.25 - 0.15 * S)


## B.explode(x, y, z, kind, sMul, quiet)
static func explode(x: float, y: float, z: float, kind: String, s_mul := 0.0, quiet := false) -> void:
	InkLook.flash(Vector3(x, y + 0.6, z), 0xFF9A3C, 9.0 * (s_mul if s_mul != 0.0 else 1.0), 0.25, 1.6)
	_explode(x, y, z, kind if FLAV.has(kind) else "crawler", s_mul, F_WORD | F_SCORCH | F_RING | (F_QUIET if quiet else 0))


# camera feel: trauma by distance, a short hit-stop on big close blasts, screen ink / flash
static func feel(x: float, y: float, z: float, S: float) -> void:
	if not FxEnv.playing() or FxEnv.player.is_empty():
		return
	var dx := FxEnv.pnum("x") - x
	var dy := FxEnv.pnum("y") + 1.5 - y
	var dz := FxEnv.pnum("z") - z
	var d := sqrt(dx * dx + dy * dy + dz * dz)
	var reach := 9.0 + 7.0 * S
	var k := maxf(0.0, 1.0 - d / reach)
	if k <= 0.0:
		return
	FxEnv.add_trauma(minf(0.75, (0.12 + 0.3 * S) * k * k * (0.9 + 0.1 * I)))
	if S >= 1.5 and d < 3.0 + 3.0 * S:
		FxEnv.set_hitstop(0.03 + 0.008 * minf(2.2, S))   # a beat of hit-stop on big close blasts
	if d < 2.5 + 2.0 * S and screen != null:
		screen.kick(minf(1.0, (1.0 - d / (2.5 + 2.0 * S)) * 0.6 + 0.3 * S / 2.0))


# ---------------- words ----------------
## B.word(id, x, y, z, size, force): id = index into WORDS or the text ('KRAK!', or an old name: 'BLAM', 'ZAP' ...)
static func word(id: Variant, x: float, y: float, z: float, size := 0.0, force := false) -> void:
	if not ready:
		return
	var wid := 0
	if id is String:
		var nm: String = ALIAS.get(id, id)
		wid = WORDS.find(nm)
		if wid < 0:
			wid = 0
	else:
		wid = int(id)
	if not force and word_t < 0.14:
		return
	word_t = 0.0
	var w: Word = words[0]
	for i in WORD_CAP:
		if not words[i].on:
			w = words[i]
			break
		if words[i].t > w.t:
			w = words[i]
	w.on = true; w.t = 0.0; w.x = x; w.y = y; w.z = z; w.size = size if size != 0.0 else 2.0; w.id = wid; w.tilt = FxRand.rnd(-0.16, 0.16)


# ---------------- events (delayed pops, fireworks) ----------------
static func event(kind: int, x: float, y: float, z: float, t: float, s := 1.0) -> Ev:
	for e in events:
		if not e.on:
			e.on = true; e.kind = kind; e.x = x; e.y = y; e.z = z; e.t = t; e.s = s if s != 0.0 else 1.0
			return e
	return null


static func firework(x: float, y: float, z: float, s: float, first: bool) -> void:
	var col: int = FW_COLS[int(FxRand.r() * FW_COLS.size())]
	var col2: int = FW_COLS[int(FxRand.r() * FW_COLS.size())]
	var c: Card
	flash(x, y, z, 2.2 * s, col, 0.18)
	c = card(C_RING, M_BILL, x, y, z, 0.4, 0.6 * s, 4.2 * s, col2); c.fd = 0.4
	var n := cnt(16.0 + 6.0 * I)
	for i in n:
		var a := float(i) / n * TAU + FxRand.rnd(-0.1, 0.1)
		var e := FxRand.rnd(-0.9, 0.9)
		var sp := FxRand.rnd(5, 8) * s
		var lf := FxRand.rnd(0.8, 1.3)
		c = card(C_STAR if i % 3 else C_STREAK, M_BILL if i % 3 else M_STREAK, x, y, z, lf, 0.32 * s, 0.12 * s, col if i % 2 else col2)
		c.vx = cos(a) * cos(e) * sp; c.vy = sin(e) * sp + 1.0; c.vz = sin(a) * cos(e) * sp; c.g = 3.2; c.drag = 1.8; c.w = 0.09; c.st = 0.06; c.ease = E_LIN; c.vr = FxRand.rnd(-6, 6)
	if first:
		word(11 if FxRand.r() < 0.5 else 9, x, y + 1.2, z, 3.2, true)
	_sfx("boom", x, z, 0.3, 1.7)


static func confetti(x: float, y: float, z: float, n: int, spread: float, lift := 0.0) -> void:
	for i in n:
		var cell := C_CHIP if FxRand.r() < 0.7 else C_STAR
		var cx := x + FxRand.rnd(-spread, spread)
		var cz := z + FxRand.rnd(-0.5, 0.5)
		var lf := FxRand.rnd(1.4, 2.2)
		var s0 := FxRand.rnd(0.1, 0.16)
		var s1 := FxRand.rnd(0.1, 0.16)
		var col: int = FW_COLS[int(FxRand.r() * FW_COLS.size())]
		var c := card(cell, M_BILL, cx, y, cz, lf, s0, s1, col)
		c.vx = FxRand.rnd(-2.5, 2.5); c.vy = FxRand.rnd(3, 6.5) * (lift if lift != 0.0 else 1.0); c.vz = FxRand.rnd(-2.5, 2.5); c.g = 5.5; c.drag = 1.6; c.vr = FxRand.rnd(-9, 9); c.fd = 0.75; c.ease = E_LIN; c.floor = 0.03


# ---------------- public effect hooks ----------------
## B.robotDeath(r, quiet). r: the robot (Dictionary or object) with type, x, y, z and, where they apply, fy (floor
## under a flyer), tintHex, helm ('A' | 'B' | 'C'), maxShield, weaponId. quiet = test / zone-wipe kills.
static func robot_death(r: Variant, quiet := false) -> void:
	if not ready:
		return
	var type: String = FxEnv.g(r, "type", "crawler")
	var v: Variant = FxEnv.vis(type)
	var fname := type if FLAV.has(type) else "crawler"
	var s_mul := 1.0
	if not FLAV.has(type) and v != null:
		s_mul = maxf(0.9, minf(2.2, float(v["radius"]) * 2.3))
	var rx: float = FxEnv.g(r, "x"); var ry: float = FxEnv.g(r, "y"); var rz: float = FxEnv.g(r, "z")
	var rfy: float = FxEnv.g(r, "fy", 0.0)
	var y := ry + ((float(v["y0"]) + float(v["y1"])) * 0.5 if v != null else 0.5)
	var fl := F_WORD | F_SCORCH | F_RING | (F_QUIET if quiet else 0)
	if ((type == "drone" or type == "hawk") and ry > 0.9) or (type == "jet" and ry - rfy > 0.9):
		# shot out of the air: a crackle, then it drops and blows up where it lands (see fallers)
		flash(rx, y, rz, 1.1, 0x8ED2FF, 0.1, C_CLOUD)
		spark_burst(rx, y, rz, cnt(10.0 * I), 6, 0, 0.2, 0, 1, -1, 0.35)
		var pf := puff(P_SMOKE, rx, y, rz, 0.35, 0.8, 0); pf.vy = 0.5
		if not quiet and FxRand.r() < 0.6:
			word(2, rx, y + 0.6, rz, 1.4)
		for fa in fallers:
			if fa.on:
				continue
			fa.on = true; fa.x = rx; fa.y = y; fa.z = rz; fa.vy = 0.0; fa.t = 0.0; fa.smoke = 0.0; fa.quiet = quiet; fa.base = rfy; fa.f = {"name": fname}
			break
		return
	if type == "bomber" and not quiet:
		flash(rx, y, rz, 1.2, PAL["paper"], 0.08, C_CLOUD)   # its own blast (projectiles) does the rest
		return
	var tint: int = int(FxEnv.g(r, "tintHex", -1))
	if type == "soldier" or type == "grenadier" or type == "rocketeer":
		_explode(rx, y, rz, fname, s_mul, fl, tint)
		var hb: Bin = BIN.get("BOT_SOLDIER_Helm" + str(FxEnv.g(r, "helm", "A")))
		var he := debris(hb, rx, ry + 1.6, rz, 1.5, tint, 1.0)
		he.vy = FxRand.rnd(7, 9); he.wx = FxRand.rnd(-20, 20); he.wz = FxRand.rnd(-20, 20)
		if float(FxEnv.g(r, "maxShield", 0.0)) > 0.0:
			var sc := card(C_RING, M_BILL, rx, y + 0.2, rz, 0.3, 0.3, 2.6, 0x5FC2FF); sc.fd = 0.4
			spark_burst(rx, y + 0.2, rz, cnt(10), 6, 0, 0.4, 0, 1, 0x8ED2FF, 0.35)
		return
	if type == "blader":
		_explode(rx, y, rz, fname, s_mul, fl)
		var axe: bool = str(FxEnv.g(r, "weaponId", "")) == "eaxe"
		var we := debris(BIN.get("BOT_BLADER_Axe" if axe else "BOT_BLADER_Katana"), rx, ry + 0.9, rz, 4, 0xFFFFFF, 1.0)
		we.vy = FxRand.rnd(6, 8)
		var wyv := FxRand.rnd(25, 40)
		we.wy = wyv * (-1.0 if FxRand.r() < 0.5 else 1.0)
		if axe:
			zap(rx, y + 0.3, rz, 1.4)
			spark_burst(rx, y, rz, cnt(12), 7, 0, 0.3, 0, 1, 0x8ED2FF, 0.4)
		return
	_explode(rx, y, rz, fname, s_mul, fl)


## B.blast(x, y, z, R, srcType): a blast from the projectiles (Bomber, canister, any splash weapon)
static func blast(x: float, y: float, z: float, R: float, src_type := "") -> void:
	var fname := "canister" if src_type == "canister" else "blast"
	InkLook.flash(Vector3(x, y + 0.6, z), 0xFF9A3C, maxf(6.0, R * 2.2), 0.25, 1.8)   # tactical look: the blast lights the room
	_explode(x, y, z, fname, R / 3.2, F_WORD | F_SCORCH | F_RING)


## B.robotHit(r, x, y, z, dx, dy, dz, zone, killed): a bullet hits a robot. zone: 'core' | 'head' | anything else
static func robot_hit(r: Variant, x: float, y: float, z: float, dx: float, dy: float, dz: float, zone := "body", _killed := false) -> void:
	if not ready:
		return
	var core := zone == "core" or zone == "head"
	var type: String = FxEnv.g(r, "type", "crawler")
	var f: Dictionary = FLAV[type] if FLAV.has(type) else FLAV["crawler"]
	var c: Card
	spark_burst(x, y, z, cnt(8 if core else 4), 8 if core else 6, -dx, -dy, -dz, 0.9, -1, 0.38 if core else 0.28)
	flash(x - dx * 0.05, y - dy * 0.05, z - dz * 0.05, 0.75 if core else 0.4, PAL["amber"] if core else 0xFFF1D6, 0.1 if core else 0.06, C_BURST if core else C_CLOUD)
	var nc := cnt(2 if core else 1)
	for i in nc:
		c = card(C_CHIP, M_BILL, x, y, z, FxRand.rnd(0.4, 0.6), 0.07, 0.05, int(f["color"]))
		c.vx = -dx * 2.0 + FxRand.rnd(-2, 2); c.vy = FxRand.rnd(1.5, 3.5); c.vz = -dz * 2.0 + FxRand.rnd(-2, 2); c.g = 14.0; c.vr = FxRand.rnd(-14, 14); c.ease = E_LIN; c.floor = 0.03
	if core:
		c = card(C_RING, M_BILL, x, y, z, 0.14, 0.15, 0.85, PAL["amber"]); c.fd = 0.3
		c = card(C_SHINE, M_BILL, x, y, z, 0.12, 0.2, 0.7, 0xFFE15A); c.ease = E_POP; c.vr = 6.0


static func _impact_look(x: float, y: float, z: float, nx: float, ny: float, nz: float, cls: int) -> void:
	var px := x + nx * 0.04
	var py := y + ny * 0.04
	var pz := z + nz * 0.04
	var c: Card
	var n := 0
	if cls == 2 or cls == 3 or cls == 15:   # metal: a spark spray and a hot glint, no dust
		spark_burst(px, py, pz, cnt(7), 7.5, nx, ny, nz, 0.6, -1, 0.2)
		flash(px, py, pz, 0.26, 0xFFE15A, 0.04, C_CLOUD)
		c = card(C_SHINE, M_BILL, px, py, pz, 0.07, 0.08, 0.32, 0xFFF3B0); c.ease = E_POP
		return
	if cls == 11:   # glass: a sharp tick and a few bright shards
		flash(px, py, pz, 0.18, 0xE8F6FF, 0.04, C_CLOUD)
		n = cnt(3)
		for i in n:
			var lf := FxRand.rnd(0.3, 0.5)
			var s0 := FxRand.rnd(0.03, 0.05)
			c = card(C_CHIP, M_BILL, px, py, pz, lf, s0, 0.04, 0xDDF2FF)
			c.vx = nx * 2.5 + FxRand.rnd(-1.5, 1.5); c.vy = ny * 2.0 + FxRand.rnd(0.5, 2.5); c.vz = nz * 2.5 + FxRand.rnd(-1.5, 1.5); c.g = 14.0; c.vr = FxRand.rnd(-20, 20); c.ease = E_LIN; c.floor = 0.03
		return
	if cls == 14:   # water: a small splash
		n = cnt(5)
		for i in n:
			c = card(C_DRIP, M_BILL, px, py, pz, FxRand.rnd(0.35, 0.55), 0.06, 0.09, 0xE6F4FF)
			c.vx = FxRand.rnd(-1, 1); c.vy = FxRand.rnd(2.5, 4); c.vz = FxRand.rnd(-1, 1); c.g = 12.0; c.ease = E_LIN; c.floor = 0.02
		return
	var col: int = CLS_COL[cls] if CLS_COL.has(cls) else wall_col
	var wood := cls == 4
	var soft := cls == 5 or cls == 12
	var dirt := cls == 6 or cls == 7 or cls == 13
	if not soft and not dirt and not wood:
		spark_burst(px, py, pz, cnt(2), 4, nx, ny, nz, 0.75, -1, 0.16)   # stone: a couple of sparks
	# chips: splinters on wood (long, thin), grit on stone, clods on soil
	n = cnt(3 if wood else (3 if dirt else (1 if soft else 2)))
	for i in n:
		var lf2 := FxRand.rnd(0.4, 0.65)
		var cs0 := FxRand.rnd(0.08, 0.12) if wood else FxRand.rnd(0.04, 0.07)
		c = card(C_CHIP, M_BILL, px, py, pz, lf2, cs0, 0.025 if wood else 0.05, col)
		c.vx = nx * 2.2 + FxRand.rnd(-1.6, 1.6); c.vy = ny * 2.2 + FxRand.rnd(1, 3); c.vz = nz * 2.2 + FxRand.rnd(-1.6, 1.6); c.g = 14.0; c.vr = FxRand.rnd(-16, 16); c.ease = E_LIN; c.floor = 0.03
	# dust: a soft puff (more for soil and snow, little for wood and fabric)
	var bigk := 1.4 if dirt else (0.6 if (wood or soft) else 1.0)
	var dl := FxRand.rnd(0.5, 0.75)
	var d1 := FxRand.rnd(0.38, 0.55) * bigk
	c = card(C_DUST, M_BILL, x + nx * 0.08, y + ny * 0.08, z + nz * 0.08, dl, 0.1 * bigk, d1, col)
	c.vx = nx * 0.6; c.vy = 0.35 + ny * 0.4; c.vz = nz * 0.6; c.drag = 2.0; c.a0 = 0.8; c.fd = 0.35


## B.impact(x, y, z, nx, ny, nz, box): a bullet hits the world. box: what was hit, or null for the level floor:
##   {"cls": 0..15} (or the int)   the surface class of the hit (surface.js hitClass / pieceClass: the map code knows
##                                 the piece that was hit; the tactical look picks the effect per material)
##   {"kind": "gate"}              a metal gate (class 2; in the classic look: the metal impact)
static func impact(x: float, y: float, z: float, nx: float, ny: float, nz: float, box: Variant = null) -> void:
	if not ready:
		return
	if InkLook.on:
		# surface.js hitClass: no box = the level floor (its class comes with the look), a gate = metal, else concrete
		var cls := 1
		if box == null:
			var fl: Variant = InkLook.cur.get("floor")
			if fl is Dictionary and (fl as Dictionary).has("cls"):
				cls = int(fl["cls"])
		elif box is Dictionary and (box as Dictionary).has("cls"):
			cls = int(box["cls"])
		elif box is int:
			cls = box
		elif box is Dictionary and (box as Dictionary).get("kind", "") == "gate":
			cls = 2
		_impact_look(x, y, z, nx, ny, nz, cls)
		return
	var metal: bool = box is Dictionary and (box as Dictionary).get("kind", "") == "gate"
	var floor := box == null and ny > 0.5
	var col := dust_col if floor else wall_col
	var c: Card
	spark_burst(x + nx * 0.03, y + ny * 0.03, z + nz * 0.03, cnt(6 if metal else 3), 6 if metal else 4, nx, ny, nz, 0.75, -1, 0.24)
	flash(x + nx * 0.04, y + ny * 0.04, z + nz * 0.04, 0.34 if metal else 0.22, 0xFFE15A if metal else 0xFFF1D6, 0.05, C_CLOUD)
	if not metal:
		var nchip := cnt(2)
		for i in nchip:
			var lf := FxRand.rnd(0.4, 0.65)
			var s0 := FxRand.rnd(0.05, 0.08)
			c = card(C_CHIP, M_BILL, x + nx * 0.04, y + ny * 0.04, z + nz * 0.04, lf, s0, 0.05, col)
			c.vx = nx * 2.2 + FxRand.rnd(-1.6, 1.6); c.vy = ny * 2.2 + FxRand.rnd(1, 3); c.vz = nz * 2.2 + FxRand.rnd(-1.6, 1.6); c.g = 14.0; c.vr = FxRand.rnd(-16, 16); c.ease = E_LIN; c.floor = 0.03
		var dl := FxRand.rnd(0.45, 0.65)
		var d1 := FxRand.rnd(0.38, 0.55)
		c = card(C_DUST, M_BILL, x + nx * 0.08, y + ny * 0.08, z + nz * 0.08, dl, 0.1, d1, col)
		c.vx = nx * 0.6; c.vy = 0.35 + ny * 0.4; c.vz = nz * 0.6; c.drag = 2.0; c.a0 = 0.85; c.fd = 0.35
	else:
		c = card(C_SHINE, M_BILL, x + nx * 0.05, y + ny * 0.05, z + nz * 0.05, 0.08, 0.1, 0.4, 0xFFE15A); c.ease = E_POP


## B.tracer(ax, ay, az, bx, by, bz, def): a comic streak that flies down the shot line.
## def: the weapon row ({id, cls}); "tier" (the gun's rarity tier: gray .. orange) tints it (GunSkins.tierOf(def.id)).
static func tracer(ax: float, ay: float, az: float, bx: float, by: float, bz: float, def: Variant = null) -> void:
	if not ready:
		return
	var dx := bx - ax
	var dy := by - ay
	var dz := bz - az
	var L := sqrt(dx * dx + dy * dy + dz * dz)
	if L < 0.5:
		return
	var d: Dictionary = def if def is Dictionary else {}
	var heavy: bool = not d.is_empty() and (d.get("cls", "") == "sniper" or d.get("id", "") == "handcannon")
	var tint: int = 0xFFE15A if heavy else PAL["amber"]
	if not d.is_empty():
		var tr: String = d.get("tier", "gray")
		if tr != "gray" and tr != "":
			tint = String(InkGunSkins.feel(tr)["tracer"]).trim_prefix("#").hex_to_int()   # rarity tracer tint
	var c := card(C_STREAK, M_TRACER, ax, ay, az, 1, 1, 1, tint)
	c.ex = bx; c.ey = by; c.ez = bz; c.sp = 320.0 if heavy else 230.0; c.seg = minf(L * 0.6, 6.0 if heavy else 3.4); c.life = (L + c.seg) / c.sp; c.w = 0.1 if heavy else 0.06; c.a0 = 0.95
	if InkLook.on:
		c.sp *= 1.35; c.w *= 0.6; c.life = (L + c.seg) / c.sp   # tactical look: thinner, faster tracers (Stage 12)


## B.arc(ax, ay, az, bx, by, bz, color, life, width): electric arc between two points
static func arc(ax: float, ay: float, az: float, bx: float, by: float, bz: float, color := -1, life := 0.0, width := 0.0) -> void:
	if not ready:
		return
	var dx := bx - ax
	var dy := by - ay
	var dz := bz - az
	var L := sqrt(dx * dx + dy * dy + dz * dz)
	if L < 0.05:
		return
	var n := 3 if L > 3.0 else (2 if L > 1.2 else 1)
	var px := ax
	var py := ay
	var pz := az
	var j := L * 0.12
	var wv := width if width != 0.0 else 0.6
	for i in range(1, n + 1):
		var f := float(i) / n
		var qx := ax + dx * f + (FxRand.rnd(-j, j) if i < n else 0.0)
		var qy := ay + dy * f + (FxRand.rnd(-j, j) if i < n else 0.0)
		var qz := az + dz * f + (FxRand.rnd(-j, j) if i < n else 0.0)
		var cell := C_ZIG0 if FxRand.r() < 0.5 else C_ZIG1
		var c := card(cell, M_SEG, px, py, pz, life if life != 0.0 else 0.16, wv, wv * 0.8, 0x5FC2FF if color < 0 else color)
		c.ex = qx; c.ey = qy; c.ez = qz; c.flick = 0.09 if _reduce() else 0.035; c.fd = 0.5
		px = qx; py = qy; pz = qz


## B.zap(x, y, z, size, color)
static func zap(x: float, y: float, z: float, size := 0.0, color := -1) -> void:
	if not ready:
		return
	flash(x, y, z, size if size != 0.0 else 0.5, 0x5FC2FF if color < 0 else color, 0.08, C_BURST)
	spark_burst(x, y, z, cnt(4), 5, 0, 0.3, 0, 1, 0x8ED2FF, 0.25)


## B.lightning(ax, ay, az, bx, by, bz): Lightning Rod, a fat bolt from the hit point into another robot
static func lightning(ax: float, ay: float, az: float, bx: float, by: float, bz: float) -> void:
	if not ready:
		return
	arc(ax, ay, az, bx, by, bz, 0x5FC2FF, 0.24, 1.0)
	arc(ax, ay, az, bx, by, bz, 0x8ED2FF, 0.14, 0.55)
	zap(bx, by, bz, 0.8)
	var c := card(C_RING, M_BILL, bx, by, bz, 0.18, 0.2, 1.1, 0x5FC2FF); c.fd = 0.3


## B.chainBurst(x, z, R): Chain Reaction, a burst that shows its reach as a ring on the floor
static func chain_burst(x: float, z: float, R: float) -> void:
	if not ready:
		return
	_explode(x, 0.6, z, "chain", 1.0, F_RING | F_NOCHAIN | F_NOSHAKE | F_SCORCH)
	var c := card(C_RING, M_GROUND, x, 0.06, z, 0.38, R * 0.8, R * 2.6, PAL["amber"]); c.fd = 0.5; c.ease = E_OUT
	c = card(C_DOTS, M_GROUND, x, 0.07, z, 0.3, R * 0.6, R * 2.0, PAL["amber"]); c.a0 = 0.7; c.fd = 0.3


## B.statusFx(kind, r, x, y, z, rad, y0, y1): status effect visuals (status.js), a few per second per robot
static func status_fx(kind: String, r: Variant, x: float, y: float, z: float, rad: float, y0: float, y1: float) -> void:
	if not ready or not roomy():
		return
	var rx: float = FxEnv.g(r, "x"); var rz: float = FxEnv.g(r, "z")
	var c: Card
	if kind == "shock":
		var n := cnt(2)
		var scol := 0x8ED2FF if FxRand.r() < 0.5 else 0xFFFDF7
		spark_burst(x, y, z, n, 3.5, x - rx, 0.3, z - rz, 1, scol, 0.2)
		if FxRand.r() < 0.45:
			var b := FxRand.r() * TAU
			var by := y0 + (y1 - y0) * FxRand.r()
			arc(x, y, z, rx + cos(b) * rad * 0.9, by, rz + sin(b) * rad * 0.9, 0x5FC2FF, 0.1, 0.5)
		if FxRand.r() < 0.08:
			zap(x, y, z, 0.35)
	else:
		# acid: drips fall off, bubbles rise and pop, steam sizzles off the top
		var lf := FxRand.rnd(0.45, 0.7)
		var dcol := 0x7BE34A if FxRand.r() < 0.7 else 0x3FAE2A
		c = card(C_DRIP, M_BILL, x, y, z, lf, 0.1, 0.13, dcol); c.rot = 0.0; c.g = 9.0; c.vy = -0.4; c.ease = E_LIN; c.floor = 0.02; c.fd = 0.75
		if FxRand.r() < 0.4:
			var bx := rx + FxRand.rnd(-rad, rad) * 0.7
			var bz := rz + FxRand.rnd(-rad, rad) * 0.7
			c = card(C_BUBBLE, M_BILL, bx, y1, bz, FxRand.rnd(0.35, 0.55), 0.04, 0.15, 0xC8FF8A); c.vy = 0.6; c.ease = E_POP; c.fd = 0.85
		if FxRand.r() < 0.3:
			var sx := rx + FxRand.rnd(-rad, rad) * 0.5
			var sz := rz + FxRand.rnd(-rad, rad) * 0.5
			var sl := FxRand.rnd(0.6, 0.9)
			var s1 := FxRand.rnd(0.3, 0.45)
			c = card(C_DUST, M_BILL, sx, y1 + 0.1, sz, sl, 0.1, s1, 0xD6F5B8); c.vy = 0.8; c.drag = 1.0; c.a0 = 0.7; c.fd = 0.3


## B.muzzle(x, y, z, size): a robot's muzzle flash (ai.js fireBolt)
static func muzzle(x: float, y: float, z: float, size := 0.0) -> void:
	if not ready:
		return
	InkLook.flash(Vector3(x, y, z), 0xFFB45A, 3, 0.06, 0.8)
	var c := flash(x, y, z, size if size != 0.0 else 0.4, PAL["amber"], 0.06, C_BURST)
	c.a0 = minf(c.a0, 0.95)


## B.boltHit(x, y, z, nx, ny, nz): an enemy bolt lands
static func bolt_hit(x: float, y: float, z: float, nx: float, ny: float, nz: float) -> void:
	if not ready:
		return
	var n := cnt(4)
	var col: int = PAL["red"] if FxRand.r() < 0.5 else PAL["amber"]
	spark_burst(x, y, z, n, 4.5, nx, ny, nz, 0.9, col, 0.24)
	flash(x, y, z, 0.32, PAL["red"], 0.06, C_CLOUD)


## B.gateSlam(gate): a gate shutter slams down. gate: {x, z, w}
static func gate_slam(gate: Variant) -> void:
	if not ready or gate == null:
		return
	var gx: float = FxEnv.g(gate, "x"); var gz: float = FxEnv.g(gate, "z")
	var w: float = FxEnv.g(gate, "w", 3.0)
	if w == 0.0:
		w = 3.0
	var n := cnt(4.0 + w * 1.5)
	var c: Card
	for i in n:
		var x := gx + FxRand.rnd(-w / 2.0, w / 2.0)
		var side := -1.0 if FxRand.r() < 0.5 else 1.0
		var lf := FxRand.rnd(0.6, 0.95)
		var s1 := FxRand.rnd(0.6, 0.95)
		c = card(C_DUST, M_BILL, x, 0.2, gz + side * 0.4, lf, 0.25, s1, dust_col)
		c.vx = FxRand.rnd(-0.6, 0.6); c.vz = side * FxRand.rnd(1.6, 3); c.vy = FxRand.rnd(0.2, 0.7); c.drag = 3.0; c.a0 = 0.95; c.fd = 0.45
	var nc := cnt(5)
	for i in nc:
		var cx := gx + FxRand.rnd(-w / 2.0, w / 2.0)
		c = card(C_CHIP, M_BILL, cx, 0.1, gz, FxRand.rnd(0.5, 0.8), 0.07, 0.05, wall_col)
		c.vx = FxRand.rnd(-1, 1); c.vz = FxRand.rnd(-2.5, 2.5); c.vy = FxRand.rnd(2, 4); c.g = 14.0; c.vr = FxRand.rnd(-12, 12); c.ease = E_LIN; c.floor = 0.03
	spark_burst(gx, 0.1, gz, cnt(6), 4, 0, 0.6, 0, 1.2, -1, 0.3)
	if not FxEnv.player.is_empty() and FxEnv.playing():
		var d := Vector2(FxEnv.pnum("x") - gx, FxEnv.pnum("z") - gz).length()
		if d < 26.0:
			word(8, gx, 1.5, gz, 1.8)
		if d < 12.0:
			FxEnv.add_trauma(0.18 * (1.0 - d / 12.0))


## B.shatter(x, y, z, w, h, ax, az, nx, nz, kind, color, word): a breakable door / panel bursts. w x h opening
## centred at (x, y, z), its face along (ax, az), pushed toward (nx, nz); kind 'metal' | 'glass' | 'mesh' | 'field'
static func shatter(x: float, y: float, z: float, w: float, h: float, ax: float, az: float, nx: float, nz: float, kind := "metal", color := -1, word_id: Variant = null) -> void:
	if not ready:
		return
	var c: Card
	var n := 0
	var col := 0x3A4048 if color < 0 else color
	var glass := kind == "glass"
	var field := kind == "field"
	var mesh := kind == "mesh"
	flash(x, y, z, maxf(w, h) * 0.75, 0x5FF2FF if field else (0xE9FCFF if glass else 0xFFF1D6), 0.12, C_BURST)
	c = card(C_RING, M_BILL, x, y, z, 0.22, 0.3, maxf(w, h) * 1.4, 0x5FF2FF if field else PAL["paper"]); c.fd = 0.35
	n = cnt(26 if glass else (14 if mesh else 12))
	for i in n:   # chips / shards from across the opening, mostly along the push
		var u := FxRand.rnd(-0.5, 0.5) * w
		var v := FxRand.rnd(0.1, 0.95) * h
		var px := x + ax * u
		var py := y - h / 2.0 + v
		var pz := z + az * u
		var sp := FxRand.rnd(2, 6.5)
		var lf := FxRand.rnd(0.7, 1.2)
		var s0 := FxRand.rnd(0.08, 0.16) if glass else FxRand.rnd(0.06, 0.11)
		var ccol: int
		if glass:
			ccol = 0xD2F4FF if FxRand.r() < 0.5 else 0x8FD8F0
		elif field:
			ccol = 0x5FF2FF
		else:
			ccol = col
		c = card(C_SHINE if (glass or field) else C_CHIP, M_BILL, px, py, pz, lf, s0, 0.05, ccol)
		c.vx = nx * sp + FxRand.rnd(-1.6, 1.6); c.vy = FxRand.rnd(0.5, 3.5); c.vz = nz * sp + FxRand.rnd(-1.6, 1.6); c.g = 14.0; c.vr = FxRand.rnd(-14, 14); c.ease = E_LIN; c.floor = 0.03
	if not glass and not field:
		n = cnt(5 if mesh else 8)
		for i in n:
			var uu := FxRand.rnd(-0.45, 0.45) * w
			var dy := y + FxRand.rnd(-0.4, 0.4) * h
			var e := debris(BIN.get("bolt") if mesh else (BIN.get("plate") if i % 3 else BIN.get("bolt")), x + ax * uu, dy, z + az * uu, 3.5, col if i % 3 else 0xC9CFD6, FxRand.rnd(1.1, 2.2))
			e.vx = e.vx * 0.4 + nx * FxRand.rnd(3, 7); e.vz = e.vz * 0.4 + nz * FxRand.rnd(3, 7)
	n = cnt(6.0 + w * 2.0)
	for i in n:   # dust rolling out at the foot of the opening
		var dx := FxRand.rnd(-0.5, 0.5) * w
		var side := 1.0 if FxRand.r() < 0.75 else -1.0
		var lf2 := FxRand.rnd(0.7, 1.1)
		var s1 := FxRand.rnd(0.7, 1.15)
		c = card(C_DUST, M_BILL, x + ax * dx, maxf(0.2, y - h / 2.0 + 0.3), z + az * dx, lf2, 0.3, s1, 0xBFF8FF if field else dust_col)
		c.vx = nx * side * FxRand.rnd(1.2, 3) + FxRand.rnd(-0.5, 0.5); c.vz = nz * side * FxRand.rnd(1.2, 3) + FxRand.rnd(-0.5, 0.5); c.vy = FxRand.rnd(0.2, 0.8); c.drag = 2.5; c.a0 = 0.9; c.fd = 0.45
	spark_burst(x, y, z, cnt(14 if field else (4 if glass else 9)), 6, nx, 0.3, nz, 1, 0x8EF6FF if field else -1, 0.35)
	if field:
		for i in 3:
			var a1x := x + ax * FxRand.rnd(-0.5, 0.5) * w
			var a1y := y - h / 2.0 + FxRand.rnd(0, h)
			var a1z := z + az * FxRand.rnd(-0.5, 0.5) * w
			var a2x := x + ax * FxRand.rnd(-0.5, 0.5) * w
			var a2y := y - h / 2.0 + FxRand.rnd(0, h)
			var a2z := z + az * FxRand.rnd(-0.5, 0.5) * w
			arc(a1x, a1y, a1z, a2x, a2y, a2z, 0x5FF2FF, 0.22, 0.6)
	var wd: Variant = word_id
	if wd == null:
		wd = "KRAK!" if glass else ("ZZAP!" if field else ("KA-CHUNK!" if mesh else "KRUNCH!"))
	word(wd, x, y + h * 0.45, z, 2.0, true)
	_sfx("crunch" if glass else "boom", x, z, 0.9 if glass else 0.55, 1.6 if glass else 1.5)
	if not glass:
		_sfx("crunch", x, z, 0.8, 0.8)
	feel(x, y, z, 1.1)


## B.dustLine(ax, ay, az, bx, by, bz, w): something long slams down along a line: dust rolls out both sides and off
## each end, chips jump
static func dust_line(ax: float, ay: float, az: float, bx: float, by: float, bz: float, w := 0.0) -> void:
	if not ready:
		return
	var L := Vector2(bx - ax, bz - az).length()
	if L == 0.0:
		L = 1.0
	var ux := (bx - ax) / L
	var uz := (bz - az) / L
	var n := cnt(6.0 + L * 1.6)
	var ww := w if w != 0.0 else 1.0
	var c: Card
	for i in n:
		var k := FxRand.r()
		var side := -1.0 if FxRand.r() < 0.5 else 1.0
		var x := ax + (bx - ax) * k
		var y := ay + (by - ay) * k
		var z := az + (bz - az) * k
		var lf := FxRand.rnd(0.55, 0.9)
		var s1 := FxRand.rnd(0.55, 0.9)
		c = card(C_DUST, M_BILL, x - uz * side * ww * 0.5, y, z + ux * side * ww * 0.5, lf, 0.22, s1, dust_col)
		c.vx = -uz * side * FxRand.rnd(1.2, 2.6); c.vz = ux * side * FxRand.rnd(1.2, 2.6); c.vy = FxRand.rnd(0.2, 0.8); c.drag = 3.0; c.a0 = 0.9; c.fd = 0.45
	for E: Array in [[bx, by, bz, 1.0], [ax, ay, az, -1.0]]:
		var i := 0
		while i < cnt(5):
			var lf2 := FxRand.rnd(0.6, 1)
			var s2 := FxRand.rnd(0.8, 1.2)
			c = card(C_DUST, M_BILL, E[0], E[1], E[2], lf2, 0.3, s2, dust_col)
			c.vx = ux * E[3] * FxRand.rnd(0.5, 2) + FxRand.rnd(-1, 1); c.vz = uz * E[3] * FxRand.rnd(0.5, 2) + FxRand.rnd(-1, 1); c.vy = FxRand.rnd(0.4, 1.2); c.drag = 3.0; c.a0 = 0.9; c.fd = 0.45
			i += 1
		i = 0
		while i < cnt(4):
			c = card(C_CHIP, M_BILL, E[0], E[1], E[2], FxRand.rnd(0.5, 0.8), 0.07, 0.05, 0xB98A55)
			c.vx = FxRand.rnd(-1.5, 1.5); c.vz = FxRand.rnd(-1.5, 1.5); c.vy = FxRand.rnd(2, 4); c.g = 14.0; c.vr = FxRand.rnd(-12, 12); c.ease = E_LIN
			i += 1


## B.gemBurst(kind, x, y, z): gems spray out of a wreck
static func gem_burst(kind: String, x: float, y: float, z: float) -> void:
	if not ready:
		return
	var col := 0xC6EEFF if kind == "core" else (0x3D7BFF if kind == "shard" else 0x58C8FF)
	var gx := x + FxRand.rnd(-0.2, 0.2)
	var gz := z + FxRand.rnd(-0.2, 0.2)
	var c := card(C_STAR, M_BILL, gx, y + 0.4, gz, 0.42, 0.08, 0.32, col)
	c.ease = E_POP; c.vy = 1.2; c.vr = FxRand.rnd(-5, 5)
	c = card(C_SHINE, M_BILL, x, y + 0.5, z, 0.3, 0.1, 0.5, col); c.ease = E_POP; c.vr = 4.0


## B.zoneClear(level, i, last): zone clear (confetti at the gate) / level clear (fireworks over the zone).
## gate: the zone's exit gate {x, z, w}; last: the level is cleared; ceiling: env.ceiling.height of the theme (0 = open sky)
static func zone_clear(gate: Variant, last := false, ceiling := 0.0) -> void:
	if not ready or gate == null:
		return
	var gx: float = FxEnv.g(gate, "x"); var gz: float = FxEnv.g(gate, "z")
	var gw: float = FxEnv.g(gate, "w", 3.0)
	if gw == 0.0:
		gw = 3.0
	confetti(gx, 2.8, gz + 0.6, cnt(26), gw / 2.0)
	flash(gx, 3.2, gz + 0.4, 2.2, PAL["teal"], 0.2)
	var c := card(C_RING, M_BILL, gx, 3.2, gz + 0.4, 0.4, 0.5, 4, PAL["amber"]); c.fd = 0.4
	if not last:
		return
	# level clear: fireworks, mostly in front of the player (the rest over the exit gate), kept under the ceiling
	var has_p := not FxEnv.player.is_empty()
	var cam := FxEnv.cam()
	var top := minf(9.5, maxf(2.6, (ceiling if ceiling != 0.0 else 4.0) - 0.9) if ceiling > 0.0 else 9.5)
	var lo := minf(top - 0.8, 3.8)
	var px := FxEnv.pnum("x") if has_p else gx
	var pz := FxEnv.pnum("z") if has_p else gz + 10.0
	var fx := 0.0
	var fz := -1.0
	if cam != null:
		var dir := -cam.global_transform.basis.z
		var fl := Vector2(dir.x, dir.z).length()
		if fl == 0.0:
			fl = 1.0
		fx = dir.x / fl; fz = dir.z / fl
	var n := 6 + roundi(2.0 * I)
	var ey := FxEnv.pnum("y") + 1.5 if has_p else 1.5
	for k in n:
		var over := k % 3 == 2
		var side := FxRand.rnd(-0.7, 0.7)
		var dxs := fx * cos(side) - fz * sin(side)
		var dzs := fz * cos(side) + fx * sin(side)
		var d := FxRand.rnd(7, 13)
		var y := minf(top, ey + FxRand.rnd(1.5, 0.48 * d))
		var up := (y - ey) / d
		var L := sqrt(1.0 + up * up)   # inside the view cone
		# keep it in open air in front of the camera: stop short of the first wall along the line of sight
		var h: Variant = FxEnv.ray(px, ey, pz, dxs / L, up / L, dzs / L, d * L)
		if h != null:
			d = maxf(3.0, float(FxEnv.g(h, "t")) / L - 1.5)
			y = ey + up * d
		var x: float
		var zz: float
		if over:
			x = gx + FxRand.rnd(-5, 5)
			zz = gz + FxRand.rnd(1, 4)
		else:
			x = px + dxs * d
			zz = pz + dzs * d
		var yy := FxRand.rnd(lo, top) if over else y
		var et := 0.1 + k * FxRand.rnd(0.16, 0.28)
		event(2, x, yy, zz, et, 2.0 if k == 0 else 1.0)
	# and a confetti shower over the player's head
	if has_p:
		confetti(px + fx * 3.0, minf(top, 2.9), pz + fz * 3.0, cnt(40), 2.5, 0.6)


## B.onFire(ws, def): player gun: a casing from the EJECT socket + a wisp of muzzle smoke + the flash light.
## def: the weapon row ({id, cls, action, fire}). ws: what the viewmodel knows about this shot:
##   "eject": Vector3 (the EJECT socket in the viewmodel scene's space) or absent (no casing)
##   "vm_visible": bool (the viewmodel is shown)
static func on_fire(ws: Dictionary, def: Dictionary) -> void:
	if not ready or def.is_empty():
		return
	var cam := FxEnv.cam()
	if InkLook.on and cam != null:   # tactical look: the muzzle flash lights the world around the player
		var v := -cam.global_transform.basis.z
		var cp := cam.global_position
		InkLook.flash(Vector3(cp.x + v.x * 0.6, cp.y + v.y * 0.6 - 0.1, cp.z + v.z * 0.6), 0xFFB45A, 6, 0.05, 1.3 if def.get("cls", "") == "shotgun" else 1.0)
	var cls: String = def.get("cls", "")
	if not CASE_SKIP.has(def.get("id", "")) and def.get("action", "") != "revolver" and cls != "rocket":
		if ws.has("eject") and ws["eject"] is Vector3 and ws.get("vm_visible", true) and case_mesh != null:
			var ej: Vector3 = ws["eject"]
			var e: Casing = null
			for cs in casings:
				if not cs.on:
					e = cs
					break
			if e == null:
				e = casings[0]
				for i in range(1, CASE_CAP):
					if casings[i].t > e.t:
						e = casings[i]
			var big := cls == "sniper" or cls == "rifle"
			var shell := cls == "shotgun"
			e.on = true; e.t = 0.0; e.x = ej.x; e.y = ej.y; e.z = ej.z
			e.vx = FxRand.rnd(0.9, 1.5); e.vy = FxRand.rnd(1.1, 1.7); e.vz = FxRand.rnd(-0.15, 0.35)
			e.rx = FxRand.r() * TAU; e.ry = 0.0; e.rz = PI / 2.0; e.wx = FxRand.rnd(-30, 30); e.wy = FxRand.rnd(-10, 10); e.wz = FxRand.rnd(15, 30)
			e.s = 1.5 if shell else (1.05 if big else 0.8)
			var cc := _hex(0xF07060 if shell else 0xFFFFFF)
			case_mesh.set_color(e.idx, cc.x, cc.y, cc.z)
	# muzzle smoke wisp in the world; a revolver (def.action): every shot, and a puff 1.5x the size
	var rev: bool = def.get("action", "") == "revolver"
	if cam != null and roomy() and FxRand.r() < (1.0 if rev else (0.35 if def.get("fire", "") == "auto" else 0.8)):
		var cb := cam.global_transform.basis
		var fwd := -cb.z
		# weapons.js W.muzzleWorld(cam): the world-space muzzle point approximation
		var m := cam.global_position + cb.x * 0.16 + cb.y * -0.13 + fwd * 0.55
		m += fwd * 0.5
		var lf := FxRand.rnd(0.35, 0.55) * (1.5 if rev else 1.0)
		var s1 := FxRand.rnd(0.08, 0.13)
		var c := card(C_DUST, M_BILL, m.x, m.y, m.z, lf, 0.02, s1, 0xE9E4F0)
		c.vx = fwd.x * 0.8; c.vy = 0.45; c.vz = fwd.z * 0.8; c.drag = 2.5; c.a0 = 0.5; c.fd = 0.15


# ---------------- explosive canisters ----------------
# JS ToInt32 of a double
static func _to_int32(x: float) -> int:
	var i := int(fposmod(x, 4294967296.0))
	return i - 4294967296 if i >= 2147483648 else i


# boom.js hash2: plain double multiplications (they lose low bits past 2^53, as in JS), then int32 wraps
static func _hash2(a: int, b: int) -> int:
	var h := _to_int32(float(a) * 374761393.0 + float(b) * 668265263.0)
	var u := (h & 0xFFFFFFFF) ^ ((h & 0xFFFFFFFF) >> 13)
	var sgn := u - 4294967296 if u >= 2147483648 else u
	var t := _to_int32(float(sgn) * 1274126177.0) & 0xFFFFFFFF
	return (t ^ (t >> 16)) & 0xFFFFFFFF


static func _str_hash(s: String) -> int:
	var h := 2166136261
	for i in s.length():
		h ^= s.unicode_at(i)
		h = FxRand._imul(h, 16777619)
	return h & 0xFFFFFFFF


## boom.js placeCans(level, L, planId): where the canisters of a level stand (seeded by the plan id, so a level always
## has the same ones). zones: Array of {nav: {nx, nz, blocked (cells, row-major), h (optional heights)}, ox, oz,
## entry {x, z}, spawns [{x, z}], exitGate, entryGate ({x, z} or null), pickups [{x, z}]}; sunk_floor: world.sunkFloor.
## box_free: func(x0, z0, x1, z1) -> bool (level.world.query finds nothing). Returns [{x, z, zone, cells}]; the caller
## adds a collision box of 0.64 x 0.88 x 0.64 m (kind 'canister') for each and passes the list to level_start.
static func place_cans(zones: Array, L: float, plan_id: String, box_free := Callable(), sunk_floor := false) -> Array:
	var list: Array = []
	var per := canisters_per_zone(L)
	if per == 0:
		return list
	for zi in zones.size():
		var zn: Dictionary = zones[zi]
		if not zn.has("nav") or zn["nav"] == null:
			continue
		var N: Dictionary = zn["nav"]
		var nx: int = N["nx"]
		var nz: int = N["nz"]
		var blocked: Variant = N["blocked"]
		var rng := FxRand.Stream.new(_hash2(_str_hash(plan_id if plan_id != "" else "x"), zi + 1))
		var got: Array = []
		var open := func(i: int, j: int) -> bool: return i >= 0 and j >= 0 and i < nx and j < nz and not blocked[j * nx + i]
		var gates: Array = [zn.get("exitGate"), zn.get("entryGate")]
		var tries := 0
		while tries < 500 and got.size() < per:
			tries += 1
			var i := 4 + int(floor(rng.next() * (nx - 8)))
			var j := 4 + int(floor(rng.next() * (nz - 8)))
			if not clear_patch(open, i, j, 3):
				continue
			if sunk_floor and N.has("h") and N["h"] != null and absf(float(N["h"][j * nx + i])) > 0.05:
				continue   # sunk floors (zones.js theme.sunk): cans stand on the zone floor
			var x: float = float(zn["ox"]) + (i + 0.5) * 0.5
			var z: float = float(zn["oz"]) + (j + 0.5) * 0.5
			var ok := true
			if Vector2(x - float(zn["entry"]["x"]), z - float(zn["entry"]["z"])).length() < CAN["fromEntry"]:
				continue
			for s: Variant in zn.get("spawns", []):
				if ok and Vector2(x - float(s["x"]), z - float(s["z"])).length() < CAN["fromSpawn"]:
					ok = false
			for g: Variant in gates:
				if ok and g != null and Vector2(x - float(g["x"]), z - float(g["z"])).length() < CAN["fromGate"]:
					ok = false
			for pk: Variant in zn.get("pickups", []):
				if ok and Vector2(x - float(pk["x"]), z - float(pk["z"])).length() < 2.0:
					ok = false
			for q: Dictionary in got:
				if ok and Vector2(x - float(q["x"]), z - float(q["z"])).length() < CAN["gap"]:
					ok = false
			if not ok:
				continue
			# nothing overhead or around it (desks, beds, shelves)
			if box_free.is_valid() and not box_free.call(x - 0.6, z - 0.6, x + 0.6, z + 0.6):
				continue
			var cells: Array = []
			for dj in range(-1, 2):
				for di in range(-1, 2):
					cells.append((j + dj) * nx + (i + di))
			got.append({"x": x, "z": z, "zone": zi, "cells": cells})
		list.append_array(got)
	return list


## B.levelStart(level, L). level: {"theme": {"floor": {"color": "#RRGGBB"}, "wall": {"roof": "#RRGGBB"}},
## "cans": [{x, z, zone, cells, box}] (place_cans; box = the collision box object: its "on" and "can" are written),
## "zones": the level's zones (objects with a "visible" flag: zone_visible)} ; L: campaign level
static func level_start(level: Variant, L := 1.0) -> void:
	lvl = L if L != 0.0 else 1.0
	I = intensity(lvl)
	var th: Variant = FxEnv.g(level, "theme", null) if level != null else null
	var fc := "#D9C9A8"
	var wc := "#E9DFC8"
	if th != null:
		var fl: Variant = FxEnv.g(th, "floor", null)
		if fl != null and str(FxEnv.g(fl, "color", "")) != "":
			fc = str(FxEnv.g(fl, "color", fc))
		var wl: Variant = FxEnv.g(th, "wall", null)
		if wl != null and str(FxEnv.g(wl, "roof", "")) != "":
			wc = str(FxEnv.g(wl, "roof", wc))
	dust_col = _lerp_hex(fc, PAL["paper"], 0.35)
	wall_col = _lerp_hex(wc, PAL["cream"], 0.3)
	if level == null or not ready:
		return
	var list: Array = FxEnv.g(level, "cans", [])
	level_zones = FxEnv.g(level, "zones", null)
	for i in CAN_CAP:
		var c: Can = cans[i]
		var g: Variant = list[i] if i < list.size() else null
		c.on = g != null
		c.def = g
		c.node.visible = false
		if g == null:
			continue
		c.x = float(g["x"]); c.z = float(g["z"]); c.zone = int(g.get("zone", 0)); c.box = g.get("box"); c.hp = CAN["hp"]; c.state = 0; c.fuse = 0.0; c.fuse0 = 1.0; c.flash = 0.0; c.t = FxRand.r() * 10.0; c.hiss = 0.0
		if c.box != null:
			FxEnv.s(c.box, "on", true)
			FxEnv.s(c.box, "can", c)
		_set_cells(c, 1)


# three.js: new Color(a).lerp(new Color(b), t).getHex() (channels truncated)
static func _lerp_hex(a: String, b: int, t: float) -> int:
	var ca := InkLook.rgb(a)
	var cb := InkLook.rgb(b)
	var c := ca.lerp(cb, t)
	return (int(c.x * 255.0) << 16) | (int(c.y * 255.0) << 8) | int(c.z * 255.0)


## hook: nav cells under a canister are blocked while it stands. Set by the map code: func(zone: int, cells: Array, v: int)
static var set_cells_hook := Callable()
## hook: the blast of a canister. Set by the projectile code (IB.Projectiles.explode):
## func(x, y, z, radius, dmg_player, dmg_robots, src: Dictionary). Without it only the effect plays.
static var explode_hook := Callable()


static func _set_cells(c: Can, v: int) -> void:
	if set_cells_hook.is_valid() and c.def != null:
		set_cells_hook.call(c.zone, c.def.get("cells", []), v)


static func _light_can(c: Can, fuse: float) -> void:
	if c.state == 2:
		return
	if c.state == 1:
		c.fuse = minf(c.fuse, fuse)
		return
	c.state = 1; c.fuse = fuse; c.fuse0 = fuse
	_sfx("fuse", c.x, c.z, 0.8, 1.25)
	# fair warning: a red ring on the floor marks the blast reach (ring art radius = 0.383 x card size)
	if fuse >= 0.3:
		var rc := card(C_RING, M_GROUND, c.x, 0.05, c.z, fuse + 0.05, CAN["radius"] * 2.2, CAN["radius"] * 2.6, PAL["red"])
		rc.a0 = 0.75; rc.fd = 0.85; rc.ease = E_LIN; rc.rot = 0.0; rc.vr = 1.2


static func _blow_can(c: Can) -> void:
	c.state = 2
	if c.box != null:
		FxEnv.s(c.box, "on", false)
	_set_cells(c, 0)
	_can_src["x"] = c.x; _can_src["z"] = c.z
	if explode_hook.is_valid():
		explode_hook.call(c.x, 0.5, c.z, CAN["radius"], CAN["dmgPlayer"], CAN["dmgRobots"], _can_src)
	else:
		_pending.append([0.06, c.x, 0.5, c.z])   # projectiles.js queues a blast for 0.06 s
	for i in 3:
		debris(BIN.get("plate"), c.x, 0.5, c.z, 6, PAL["red"], 1.4)


## B.hitCan(box, dmg): a bullet / bolt hit a canister's box (box.can, or the Can itself). true when it was a canister.
static func hit_can(box: Variant, dmg: float) -> bool:
	var c: Can = box if box is Can else (FxEnv.g(box, "can", null) as Can)
	if c == null or not c.on or c.state == 2:
		return false
	c.flash = 0.06
	spark_burst(c.x, 0.5, c.z, cnt(3), 4, 0, 0.5, 0, 1, -1, 0.25)
	if c.state == 0:
		c.hp -= dmg
		if c.hp <= 0.0:
			_light_can(c, CAN["fuse"])
	return true


## B.onBlast(x, y, z, R): a blast went off: canisters in reach light with a short fuse (chains ripple)
static func on_blast(x: float, _y: float, z: float, R: float) -> void:
	for c in cans:
		if not c.on or c.state == 2:
			continue
		if Vector2(c.x - x, c.z - z).length() < R + 0.35:
			_light_can(c, CAN["chainFuse"] * FxRand.rnd(0.8, 1.3))


## B.canisters(): [{x, z, zone, state: 'intact' | 'lit' | 'gone', hp}]
static func canisters() -> Array:
	var out: Array = []
	for c in cans:
		if c.on:
			out.append({"x": c.x, "z": c.z, "zone": c.zone, "state": ["intact", "lit", "gone"][c.state], "hp": c.hp, "can": c})
	return out


static var _pending: Array = []


# without a projectile system the canister blast is played here, after the same 0.06 s Projectiles.explode waits
static func _upd_pending(dt: float) -> void:
	if _pending.is_empty():
		return
	var i := 0
	while i < _pending.size():
		var q: Array = _pending[i]
		q[0] = float(q[0]) - dt
		if float(q[0]) <= 0.0:
			_pending.remove_at(i)
			Sfx.at("boom", Vector3(q[1], 0, q[3]), 1.0)
			blast(q[1], q[2], q[3], CAN["radius"], "canister")
			on_blast(q[1], q[2], q[3], CAN["radius"])
		else:
			i += 1


## hook: is the zone a canister stands in drawn? (level.zones[zone].group.visible). Default: yes.
static var zone_visible_hook := Callable()


# ---------------- update ----------------
static func _upd_events(dE: float) -> void:
	for ev in events:
		if not ev.on:
			continue
		ev.t -= dE
		if ev.t > 0.0:
			continue
		ev.on = false
		if ev.kind == 1:
			_explode(ev.x, ev.y, ev.z, "pop", ev.s, F_NOCHAIN | F_NOSHAKE | F_SCORCH | (F_RING if FxRand.r() < 0.3 else 0))
		elif ev.kind == 2:
			firework(ev.x, ev.y, ev.z, 1.3 if ev.s > 1.5 else 1.0, ev.s > 1.5)


static func _upd_fallers(dE: float) -> void:
	for fa in fallers:
		if not fa.on:
			continue
		fa.t += dE; fa.vy -= 16.0 * dE; fa.y += fa.vy * dE; fa.smoke -= dE
		if fa.smoke <= 0.0:
			fa.smoke = 0.045
			var sx := fa.x + FxRand.rnd(-0.1, 0.1)
			var sz := fa.z + FxRand.rnd(-0.1, 0.1)
			var p := puff(P_SMOKE, sx, fa.y + 0.15, sz, FxRand.rnd(0.16, 0.26), 0.7, 0); p.vy = 0.4
			if FxRand.r() < 0.5:
				var c := card(C_STREAK, M_STREAK, fa.x, fa.y, fa.z, 0.25, 0.05, 0.02, PAL["amber"])
				c.vx = FxRand.rnd(-3, 3); c.vy = FxRand.rnd(0, 3); c.vz = FxRand.rnd(-3, 3); c.g = 12.0; c.w = 0.05; c.st = 0.04; c.ease = E_LIN
		if fa.y <= fa.base + 0.3 or fa.t > 3.0:   # base: the floor it falls onto (a deck, or the ground)
			fa.on = false
			_explode(fa.x, fa.base + 0.35, fa.z, str(fa.f.get("name", "drone")), 1.0, F_WORD | F_SCORCH | F_RING | (F_QUIET if fa.quiet else 0))


static func _upd_cans(dt: float, dE: float) -> void:
	var red := _reduce()
	for c in cans:
		var vis := true
		if zone_visible_hook.is_valid():
			vis = bool(zone_visible_hook.call(c.zone))
		if not c.on or c.state == 2 or not vis:
			c.node.visible = false
			continue
		c.t += dt; c.flash = maxf(0.0, c.flash - dE)
		var jit := 0.0
		var sc := 1.0
		var fl := 1.0 if c.flash > 0.0 else 0.0
		if c.state == 1:
			c.fuse -= dE; c.hiss -= dE
			var ph := 1.0 - c.fuse / c.fuse0
			fl = 1.0 if sin(c.t * (9.0 if red else 30.0 + 40.0 * ph)) > 0.0 else 0.0   # Reduce flashing: a slow blink
			sc = 1.0 + 0.07 * ph + 0.03 * sin(c.t * 70.0); jit = 0.04 * ph
			if c.hiss <= 0.0:
				c.hiss = 0.03
				var hc := card(C_STREAK, M_STREAK, c.x + 0.11, 0.95, c.z, 0.22, 0.05, 0.02, PAL["amber"] if FxRand.r() < 0.5 else 0xFFFDF7)
				hc.vx = FxRand.rnd(-1.5, 1.5); hc.vy = FxRand.rnd(3, 5); hc.vz = FxRand.rnd(-1.5, 1.5); hc.g = 10.0; hc.w = 0.045; hc.st = 0.04; hc.ease = E_LIN
			if c.fuse <= 0.0:
				_blow_can(c)
				c.node.visible = false
				continue
		var th := c.idx * 1.7 + (sin(c.t * 80.0) * jit if jit != 0.0 else 0.0)
		var co := cos(th) * sc
		var si := sin(th) * sc
		var sy := sc * (1.0 + (sc - 1.0) * 0.5)
		c.node.transform = Transform3D(Vector3(co, 0, -si), Vector3(0, sy, 0), Vector3(si, 0, co), Vector3(c.x + (sin(c.t * 97.0) * jit * 0.5 if jit != 0.0 else 0.0), 0, c.z))
		c.node.set_instance_shader_parameter("u_fx", Vector4(fl, 0, 0, 1))
		c.node.visible = true


static func _upd_puffs(dE: float) -> void:
	var ex := _cam.x
	var ey := _cam.y
	var ez := _cam.z
	var hi := -1
	var s := 0.0
	var dis := 0.0
	var col := 0
	var pm := puff_mesh
	for i in range(0, puff_hi + 1):
		var p: Puff = puffs[i]
		if not p.on:
			continue
		hi = i; p.t += dE
		if p.t < 0.0:
			pm.zero(i)
			continue
		var k := p.t / p.life
		if k >= 1.0:
			_free_puff(p)
			pm.zero(i)
			continue
		var dr := maxf(0.0, 1.0 - p.drag * dE)
		p.vx *= dr; p.vz *= dr; p.vy = p.vy * dr + p.buoy * dE
		p.x += p.vx * dE; p.y += p.vy * dE; p.z += p.vz * dE
		if p.kind == P_FIRE:
			if k < 0.14:
				var e1 := k / 0.14 - 1.0
				s = p.s1 * (0.3 + 0.8 * (1.0 + 2.7 * e1 * e1 * e1 + 1.7 * e1 * e1))
			else:
				s = p.s1 * (1.08 - 0.3 * (k - 0.14) / 0.86)
			dis = 0.0 if k < 0.5 else (k - 0.5) / 0.5 * 1.02
			col = 0 if k < 0.07 else (1 if k < 0.2 else (2 if k < 0.38 else (3 if k < 0.56 else (4 if k < 0.74 else 5))))
		else:
			s = p.s1 * (0.45 + 0.55 * (1.0 - (1.0 - k) * (1.0 - k)))
			dis = 0.0 if k < 0.4 else (k - 0.4) / 0.6 * 1.02
			col = 6 if k < 0.12 else 7
		var ddx := p.x - ex
		var ddy := p.y - ey
		var ddz := p.z - ez
		if ddx * ddx + ddy * ddy + ddz * ddz < (s + 0.35) * (s + 0.35):   # never paint the whole screen
			pm.zero(i)
			continue
		pm.set_axes(i, s, 0, 0, 0, s * p.sq, 0, 0, 0, s, p.x, p.y, p.z)
		pm.set_color(i, _ramp[col * 3], _ramp[col * 3 + 1], _ramp[col * 3 + 2])
		pm.set_custom(i, p.hl, dis, p.seed)
	puff_hi = hi
	if hi >= 0:
		puff_mat.set_shader_parameter("u_dot", 5.5 * InkLook.px_scale)
	pm.flush(hi + 1)


static func _upd_cards(dE: float, cam: Camera3D) -> void:
	var mm := card_mesh
	var M := mm.buf
	var hi := -1
	var cb := cam.global_transform.basis
	var rx := cb.x.x; var ry := cb.x.y; var rz := cb.x.z
	var ux := cb.y.x; var uy := cb.y.y; var uz := cb.y.z
	var fx := cb.z.x; var fy := cb.z.y; var fz := cb.z.z
	var ex := _cam.x; var ey := _cam.y; var ez := _cam.z
	for i in range(0, card_hi + 1):
		var c: Card = cards[i]
		if not c.on:
			continue
		var o := i * 20
		hi = i; c.t += dE
		if c.t < 0.0:
			mm.zero(i)
			continue
		var k := c.t / c.life
		if k >= 1.0:
			_free_card(c)
			mm.zero(i)
			continue
		var mode := c.mode
		if mode != M_SEG and mode != M_TRACER:
			var dg := maxf(0.0, 1.0 - c.drag * dE)
			c.vx *= dg; c.vz *= dg; c.vy = c.vy * dg - c.g * dE
			c.x += c.vx * dE; c.y += c.vy * dE; c.z += c.vz * dE
			if c.y < c.floor:
				c.y = c.floor; c.vy = absf(c.vy) * 0.3; c.vx *= 0.5; c.vz *= 0.5; c.vr *= 0.5
		c.rot += c.vr * dE
		var s: float
		if c.ease == E_POP:
			s = c.s0 + (c.s1 * 1.12 - c.s0) * (k / 0.28) if k < 0.28 else c.s1 * (1.12 - 0.5 * (k - 0.28) / 0.72)
		elif c.ease == E_LIN:
			s = c.s0 + (c.s1 - c.s0) * k
		else:
			s = c.s0 + (c.s1 - c.s0) * (1.0 - (1.0 - k) * (1.0 - k) * (1.0 - k))
		var a := c.a0 * (1.0 if k < c.fd else 1.0 - (k - c.fd) / (1.0 - c.fd))
		# basis: X (ax..), Y (bx..), Z (nx..), centre (px..)
		var ax: float; var ay: float; var az: float
		var bx: float; var by: float; var bz: float
		var nx: float; var ny: float; var nz: float
		var px: float; var py: float; var pz: float
		if mode == M_BILL:
			var cr := cos(c.rot) * s
			var sr := sin(c.rot) * s
			ax = rx * cr + ux * sr; ay = ry * cr + uy * sr; az = rz * cr + uz * sr
			bx = ux * cr - rx * sr; by = uy * cr - ry * sr; bz = uz * cr - rz * sr
			nx = fx; ny = fy; nz = fz; px = c.x; py = c.y; pz = c.z
		elif mode == M_GROUND:
			var cr2 := cos(c.rot) * s
			var sr2 := sin(c.rot) * s
			ax = cr2; ay = 0.0; az = -sr2; bx = -sr2; by = 0.0; bz = -cr2; nx = 0.0; ny = 1.0; nz = 0.0; px = c.x; py = c.y; pz = c.z
		else:
			var length: float
			var wid: float
			if mode == M_STREAK:
				var sp2 := sqrt(c.vx * c.vx + c.vy * c.vy + c.vz * c.vz)
				if sp2 > 1e-3:
					c.dx = c.vx / sp2; c.dy = c.vy / sp2; c.dz = c.vz / sp2
				ax = c.dx; ay = c.dy; az = c.dz
				length = maxf(s * 2.0, s + sp2 * c.st); wid = c.w * (1.0 - k * 0.5)
				px = c.x - ax * length * 0.4; py = c.y - ay * length * 0.4; pz = c.z - az * length * 0.4
			elif mode == M_SEG:
				if c.flick > 0.0:
					c.ft -= dE
					if c.ft <= 0.0:
						c.ft = c.flick
						c.cell = C_ZIG1 if c.cell == C_ZIG0 else C_ZIG0
						c.w = -c.w
				ax = c.ex - c.x; ay = c.ey - c.y; az = c.ez - c.z; length = sqrt(ax * ax + ay * ay + az * az)
				if length < 1e-4:
					mm.zero(i)
					continue
				ax /= length; ay /= length; az /= length; wid = -s if c.w < 0.0 else s
				px = (c.x + c.ex) * 0.5; py = (c.y + c.ey) * 0.5; pz = (c.z + c.ez) * 0.5
			else:   # tracer: a streak that flies down the shot line
				ax = c.ex - c.x; ay = c.ey - c.y; az = c.ez - c.z
				var Lt := sqrt(ax * ax + ay * ay + az * az)
				if Lt == 0.0:
					Lt = 1.0
				ax /= Lt; ay /= Lt; az /= Lt
				var f1 := minf(Lt, c.t * c.sp)
				var f0 := maxf(0.0, f1 - c.seg)
				if f0 >= Lt - 0.05:
					mm.zero(i)
					continue
				var mid := (f0 + f1) * 0.5
				length = f1 - f0; wid = c.w
				px = c.x + ax * mid; py = c.y + ay * mid; pz = c.z + az * mid
			# face the camera around the axis: b = normalize(toCam x a), n = a x b
			var tx := ex - px
			var ty := ey - py
			var tz := ez - pz
			bx = ty * az - tz * ay; by = tz * ax - tx * az; bz = tx * ay - ty * ax
			var bl := sqrt(bx * bx + by * by + bz * bz)
			if bl < 1e-6:
				bx = 0.0; by = 1.0; bz = 0.0
			else:
				bx /= bl; by /= bl; bz /= bl
			nx = ay * bz - az * by; ny = az * bx - ax * bz; nz = ax * by - ay * bx
			if length < 0.01:
				length = 0.01
			ax *= length; ay *= length; az *= length; bx *= wid; by *= wid; bz *= wid
		M[o] = ax; M[o + 1] = bx; M[o + 2] = nx; M[o + 3] = px
		M[o + 4] = ay; M[o + 5] = by; M[o + 6] = ny; M[o + 7] = py
		M[o + 8] = az; M[o + 9] = bz; M[o + 10] = nz; M[o + 11] = pz
		M[o + 12] = c.r; M[o + 13] = c.gg; M[o + 14] = c.b; M[o + 15] = 1.0
		M[o + 16] = c.cell; M[o + 17] = a
	card_hi = hi
	mm.flush(hi + 1)


# words: pop 0.3 -> 1.2 -> 1.0, wobble, hold, shrink away
static func _upd_words(dE: float, cam: Camera3D) -> void:
	var wm := word_mesh
	var hi := -1
	var cb := cam.global_transform.basis
	var rx := cb.x.x; var ry := cb.x.y; var rz := cb.x.z
	var ux := cb.y.x; var uy := cb.y.y; var uz := cb.y.z
	for i in WORD_CAP:
		var w: Word = words[i]
		if not w.on:
			wm.zero(i)
			continue
		w.t += dE
		var tt := w.t
		if tt >= 0.82:
			w.on = false
			wm.zero(i)
			continue
		hi = i
		var kk: float
		if tt < 0.09:
			kk = 0.3 + tt / 0.09 * 0.92
		elif tt < 0.17:
			kk = 1.22 - (tt - 0.09) / 0.08 * 0.22
		elif tt < 0.62:
			kk = 1.0
		else:
			kk = 1.0 - (tt - 0.62) / 0.2 * 0.85
		w.y += dE * 0.35
		var dxw := w.x - _cam.x
		var dyw := w.y - _cam.y
		var dzw := w.z - _cam.z
		var dw := sqrt(dxw * dxw + dyw * dyw + dzw * dzw)
		var dk := minf(1.0, dw / 4.5) * maxf(1.0, dw / 18.0)
		var ww := w.size * 1.65 * kk * dk
		var wh := ww * (166.0 / 507.0)
		var rot := w.tilt + (sin(tt * 60.0) * 0.05 if tt < 0.2 else 0.0)
		var co := cos(rot)
		var si := sin(rot)
		wm.set_axes(i, (rx * co + ux * si) * ww, (ry * co + uy * si) * ww, (rz * co + uz * si) * ww,
			(ux * co - rx * si) * wh, (uy * co - ry * si) * wh, (uz * co - rz * si) * wh,
			cb.z.x, cb.z.y, cb.z.z, w.x, w.y, w.z)
		wm.set_custom(i, w.id, 1.0 if tt < 0.62 else 1.0 - (tt - 0.62) / 0.2)
	wm.flush(hi + 1)
	if _word_view != null and is_instance_valid(_word_view):
		if hi >= 0:
			var vp := cam.get_viewport()
			var sz := Vector2i(1280, 720)
			if vp != null:
				var pix: Variant = vp.get("size")    # device pixels (Window or SubViewport)
				sz = Vector2i(pix) if (pix is Vector2i or pix is Vector2) else Vector2i(vp.get_visible_rect().size)
			if _word_view.size != sz:
				_word_view.size = sz
			_word_cam.global_transform = cam.global_transform
			_word_cam.fov = cam.fov
			_word_cam.keep_aspect = cam.keep_aspect
			_word_cam.near = cam.near
			_word_cam.far = cam.far
			_word_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
			_word_rect.visible = true
		elif _word_rect.visible:
			_word_view.render_target_update_mode = SubViewport.UPDATE_DISABLED
			_word_rect.visible = false


static func _upd_bin(bin: Bin, dE: float) -> void:
	var bm := bin.mesh
	var hi := -1
	if bin.n == 0:
		if bm.node.visible:
			bm.flush(0)
		return
	for i in range(0, bin.hi + 1):
		var e: Deb = bin.pool[i]
		if not e.on:
			continue
		e.t += dE
		if e.t >= e.life:
			e.on = false; bin.n -= 1
			bm.zero(i)
			continue
		hi = i
		e.vy -= 20.0 * dE; e.x += e.vx * dE; e.y += e.vy * dE; e.z += e.vz * dE
		if e.y < e.rest:
			e.y = e.rest
			if e.vy < -1.5:
				e.vy = -e.vy * 0.36; e.wx *= 0.6; e.wy *= 0.6; e.wz *= 0.6; e.vx *= 0.65; e.vz *= 0.65
			else:
				e.vy = 0.0; e.vx *= maxf(0.0, 1.0 - 6.0 * dE); e.vz *= maxf(0.0, 1.0 - 6.0 * dE); e.wx *= 0.85; e.wz *= 0.85; e.wy *= 0.9; e.smoke = -1.0
		e.rx += e.wx * dE; e.ry += e.wy * dE; e.rz += e.wz * dE
		if e.smoke >= 0.0:
			e.smoke -= dE
			if e.smoke <= 0.0 and e.t < 1.0 and roomy():
				e.smoke = 0.05
				var c := card(C_DUST, M_BILL, e.x, e.y, e.z, 0.5, 0.06, 0.2, 0x3A3346); c.vy = 0.3; c.a0 = 0.85; c.fd = 0.3
		var shr := (e.life - e.t) / 0.3 if e.t > e.life - 0.3 else 1.0
		var ca := cos(e.rx); var sa := sin(e.rx); var cb := cos(e.ry); var sb := sin(e.ry); var cc := cos(e.rz); var sc2 := sin(e.rz)
		var sk := e.s * shr
		var ae := ca * cc; var af := ca * sc2; var be := sa * cc; var bf := sa * sc2   # Euler XYZ (three.js makeRotationFromEuler) x scale
		bm.set_axes(i, cb * cc * sk, (af + be * sb) * sk, (bf - ae * sb) * sk,
			-cb * sc2 * sk, (ae - bf * sb) * sk, (be + af * sb) * sk,
			sb * sk, -sa * cb * sk, ca * cb * sk, e.x, e.y, e.z)
	bin.hi = hi
	bm.flush(hi + 1)


static func _upd_casings(dt: float) -> void:
	if case_mesh == null or not is_instance_valid(case_mesh.node):
		return
	var csm := case_mesh
	var hi := -1
	for i in CASE_CAP:
		var cs: Casing = casings[i]
		if not cs.on:
			csm.zero(i)
			continue
		cs.t += dt
		if cs.t > 0.6:
			cs.on = false
			csm.zero(i)
			continue
		hi = i
		cs.vy -= 7.0 * dt; cs.x += cs.vx * dt; cs.y += cs.vy * dt; cs.z += cs.vz * dt
		cs.rx += cs.wx * dt; cs.ry += cs.wy * dt; cs.rz += cs.wz * dt
		var ca := cos(cs.rx); var sa := sin(cs.rx); var cb := cos(cs.ry); var sb := sin(cs.ry); var cc := cos(cs.rz); var sc2 := sin(cs.rz)
		var sk := cs.s
		var ae := ca * cc; var af := ca * sc2; var be := sa * cc; var bf := sa * sc2
		csm.set_axes(i, cb * cc * sk, (af + be * sb) * sk, (bf - ae * sb) * sk,
			-cb * sc2 * sk, (ae - bf * sb) * sk, (be + af * sb) * sk,
			sb * sk, -sa * cb * sk, ca * cb * sk, cs.x, cs.y, cs.z)
	csm.flush(hi + 1)


## B.update(dt, cam, player): called by InkFX.update
static func update(dt: float, cam: Camera3D, player: Dictionary = {}) -> void:
	if not ready or not (dt >= 0.0) or not is_instance_valid(root):
		return
	var dE := dt
	if FxEnv.mode == "play" and FxEnv.hitstop > 0.0:
		dE = dt * 0.2   # effects crawl during a hit-stop
	if FxEnv.mode != "play" and FxEnv.mode != "title":
		dE = dt if (FxEnv.mode == "loading" or FxEnv.mode == "results") else 0.0   # paused / menus: frozen
	word_t += dt
	_cam = cam.global_position
	# look.js updateViewmodel: the smoke takes the sun direction and the light level around the player
	if InkLook.on and not InkLook.cur.is_empty():
		var vm: Dictionary = InkLook._vm
		var pk := minf(1.1, 0.25 + float(vm["k"]) * 0.85)
		puff_mat.set_shader_parameter("u_light", InkLook.U["u_sun_dir_w"])
		puff_mat.set_shader_parameter("u_puff_k", Vector3(pk * float(vm["r"]), pk * float(vm["g"]), pk * float(vm["b"])))
	if puff_k_override is Vector3:
		puff_mat.set_shader_parameter("u_puff_k", puff_k_override)
	_upd_pending(0.0 if FxEnv.hitstop > 0.0 else dt)
	_upd_events(dE); _upd_fallers(dE); _upd_cans(dt, dE); _upd_puffs(dE); _upd_cards(dE, cam); _upd_words(dE, cam)
	for b in bins:
		_upd_bin(b, dE)
	_upd_casings(dt)
	if screen != null:
		screen.update(dt, player)
