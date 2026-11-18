class_name FarmPieces
extends RefCounted
## Pieces the kits do not have, built in code with the kits' finish: low-poly faceted geometry on an 8 x 8 palette
## (the "farm" family: palette cells with their surface class, as surfaces.json gives every kit family), the kit
## vertex colour contract (R AO, G ground-contact AO, B edge wear) and an inverted ink shell (UV2.x > 0, NORMAL =
## shell direction, 0.02 m baked into the positions) so the look shaders treat them exactly as kit pieces.
##   Hedge_A/B/C     a 4 m hedgerow stretch, 1.9 m high (cover: blocks sight, stops shots)
##   WheatRow        an 8 m row of ripe wheat; CornRow an 8 m row of maize, 2.2 m; Cabbage one head (instanced)
##   Chimney         the factory's brick stack, 38 m (the landmark ahead of the drop)
##   HayRoll         a round bale

const BAKED := 0.02
## palette cells: [display colour, surface class] (classes: data/surfaces.json)
const CELLS := [
	["#3F6B2E", 7], ["#557F36", 7], ["#6E9442", 7], ["#DDB956", 7], ["#F0DA86", 7], ["#C4A24E", 7], ["#5E8E35", 7], ["#86A947", 7],
	["#CDB86A", 7], ["#86AE5E", 7], ["#B3CF86", 7], ["#4F7A3E", 7], ["#9A4F3A", 9], ["#7A3F2F", 9], ["#B8B2A2", 8], ["#8A8474", 8],
	["#A7A398", 1], ["#7E7A70", 1], ["#4A4E55", 2], ["#8C939A", 2], ["#8E5634", 3], ["#8A6440", 4], ["#5E4330", 4], ["#E8E6DF", 0],
	["#B8443A", 0], ["#D9C27A", 7], ["#7D9A4A", 7], ["#A08A55", 7], ["#6E5038", 6], ["#5B412D", 6], ["#E39A2C", 0], ["#2A2A30", 2],
	["#2FB3A3", 0], ["#3A4A5A", 11], ["#FF4A3A", 15], ["#FFD27A", 15], ["#82A24D", 7], ["#5F7A39", 7], ["#C9B98A", 7], ["#94A35A", 7],
]
const HEDGE := [0, 1, 2, 11]
const WHEAT := [3, 4, 5, 3]

static var _pieces := {}
static var _cols := {}
static var _mat: ShaderMaterial
static var _pal: ImageTexture
static var _surf: ImageTexture


static func palette() -> ImageTexture:
	if _pal != null:
		return _pal
	var img := Image.create(64, 64, false, Image.FORMAT_RGBA8)
	img.fill(Color(1, 0, 1))
	for i in CELLS.size():
		var c := Color.html(String(CELLS[i][0]))
		var cx := (i & 7) * 8
		var cy := (7 - (i >> 3)) * 8
		img.fill_rect(Rect2i(cx, cy, 8, 8), c)
	_pal = ImageTexture.create_from_image(img)
	InkLook.register_palette("farm", _pal)
	return _pal


static func surf() -> ImageTexture:
	if _surf != null:
		return _surf
	var classes: Array = InkLook.surfaces()["classes"]
	var px := PackedByteArray()
	px.resize(256)
	for i in 64:
		var c: int = int(CELLS[i][1]) if i < CELLS.size() else 0
		var k: Dictionary = classes[c]
		var o := ((7 - (i >> 3)) * 8 + (i & 7)) * 4
		px[o] = roundi(float(k["gloss"]) * 255.0)
		px[o + 1] = roundi(float(k["metal"]) * 255.0)
		px[o + 2] = roundi(c / 15.0 * 255.0)
		px[o + 3] = 255 if c == 15 else 0
	_surf = ImageTexture.create_from_image(Image.create_from_data(8, 8, false, Image.FORMAT_RGBA8, px))
	return _surf


## the farm family's material: a kit material on the farm palette (ZoneMesher's "kit" recipe)
static func material() -> ShaderMaterial:
	if _mat != null and is_instance_valid(_mat):
		return _mat
	_mat = ZoneLook.with_shadow(InkLook.toon_material({"map": palette(), "baked": BAKED, "look": "world", "surf": surf()}))
	return _mat


static var _crop_mats := {}

## crops: the farm palette under the kit surface model, bending in the wind, dither-fading between fade.x and fade.y m;
## cards: blades drawn from both sides with inked edges (farm_crop_card.gdshader)
static func crop_material(fade: Vector2, cards := false) -> ShaderMaterial:
	var key := str(fade) + str(cards)
	if _crop_mats.has(key) and is_instance_valid(_crop_mats[key]):
		return _crop_mats[key]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/farmlands/farm_crop_card.gdshader" if cards else "res://shaders/farmlands/farm_crop.gdshader")
	m.set_shader_parameter("u_map", palette())
	m.set_shader_parameter("u_has_map", true)
	m.set_shader_parameter("u_vertex_colors", true)
	m.set_shader_parameter("u_surf", surf())
	m.set_shader_parameter("u_color", Vector3.ONE)
	m.set_shader_parameter("u_baked", 0.0)
	m.set_shader_parameter("u_out_max", 1.0e6)
	m.set_shader_parameter("u_fade", fade)
	InkLook._register(m, "surface", "world")
	_crop_mats[key] = m
	return m


static func cell_uv(i: int) -> Vector2:
	return Vector2(((i % 8) + 0.5) / 8.0, 1.0 - (floorf(i / 8.0) + 0.5) / 8.0)


static func piece(name: String) -> Dictionary:
	if _pieces.has(name):
		return _pieces[name]
	var B := Mesher.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = hash(name)
	match name:
		"Hedge_A", "Hedge_B", "Hedge_C":
			_hedge(B, rng, 4.0, 1)
			_cols[name] = [[0.0, 0.95, 0.0, 2.0, 0.95, 0.7, 0]]
		"Hedge_A_far", "Hedge_B_far", "Hedge_C_far":
			rng.seed = hash(name.substr(0, 7))
			_hedge(B, rng, 4.0, 0)
			_cols[name] = [[0.0, 0.95, 0.0, 2.0, 0.95, 0.7, 0]]
		"WheatRow":
			_row(B, rng, 8.0, 0.8, 0.22, 0.98, WHEAT, 0.035, 0.5)
		"WheatRow_far":
			_row(B, rng, 8.0, 0.8, 0.22, 0.98, WHEAT, 0.0, 2.0)
		"CornRow":
			_corn(B, rng, 8.0)
		"WheatClump":
			_wheat_clump(B, rng)
		"CornPlant":
			_corn_plant(B, rng)
		"CabbageHead":
			_cabbage_head(B, rng)
		"CornRow_far":
			_corn(B, rng, 8.0, false)
		"Cabbage":
			_lump(B, rng, Vector3(0, 0.12, 0), Vector3(0.34, 0.26, 0.34), [9, 10, 9, 11], 0.3, 0)
		"HayRoll":
			_cyl(B, Vector3(0, 0.75, 0), 0.75, 1.3, 10, 25, 38, true)
			_cols[name] = [[0.0, 0.75, 0.0, 0.65, 0.75, 0.75, 0]]
		"Bridge":
			_bridge(B)
			_cols[name] = [[0.0, -0.225, 0.0, 6.0, 0.225, 3.4, 1], [0.0, 0.45, 3.6, 6.0, 0.45, 0.2, 0], [0.0, 0.45, -3.6, 6.0, 0.45, 0.2, 0],
				[-5.0, -2.0, 0.0, 1.5, 1.55, 3.8, 0], [5.0, -2.0, 0.0, 1.5, 1.55, 3.8, 0]]
		"RelayTower":
			_relay_tower(B)
			_cols[name] = [[0.0, 0.3, 0.0, 1.6, 0.3, 1.6, 1], [0.0, 17.0, 0.0, 0.9, 16.5, 0.9, 0]]
		"Chimney":
			_chimney(B)
			_cols[name] = [[0.0, 19.0, 0.0, 2.4, 19.0, 2.4, 0]]
		_:
			push_warning("FarmPieces: no piece " + name)
			return {}
	var P := B.finish()
	_pieces[name] = P
	return P


## surface class a bullet meets on a code-built piece (data/surfaces: 7 foliage, 9 brick, 4 wood, 2 metal)
static func hit_class(name: String) -> int:
	if name.begins_with("Hedge") or name.begins_with("Wheat") or name.begins_with("Corn") or name == "Cabbage" or name == "HayRoll":
		return 7
	match name:
		"Chimney": return 9
		"Bridge": return 4
		"RelayTower": return 2
	return 1


static func cols(name: String) -> Array:
	piece(name)
	return _cols.get(name, [])


# ------------------------------------------------------------------------------------------------ shapes

# an irregular low-poly lump (an icosahedron, jittered), faceted, with its own ink shell
static func _lump(B: Mesher, rng: RandomNumberGenerator, c: Vector3, r: Vector3, cells: Array, jit := 0.18, sub := 0) -> void:
	var t := (1.0 + sqrt(5.0)) / 2.0
	var P: Array[Vector3] = [Vector3(-1, t, 0), Vector3(1, t, 0), Vector3(-1, -t, 0), Vector3(1, -t, 0), Vector3(0, -1, t), Vector3(0, 1, t),
		Vector3(0, -1, -t), Vector3(0, 1, -t), Vector3(t, 0, -1), Vector3(t, 0, 1), Vector3(-t, 0, -1), Vector3(-t, 0, 1)]
	var F := [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8],
		[3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]
	for k in P.size():
		P[k] = P[k].normalized()
	for s in sub:
		var mids := {}
		var F2 := []
		for f: Array in F:
			var m := []
			for e in 3:
				var a: int = f[e]
				var b: int = f[(e + 1) % 3]
				var key := "%d_%d" % [mini(a, b), maxi(a, b)]
				if not mids.has(key):
					P.append(((P[a] + P[b]) * 0.5).normalized())
					mids[key] = P.size() - 1
				m.append(mids[key])
			F2.append([f[0], m[0], m[2]]); F2.append([f[1], m[1], m[0]]); F2.append([f[2], m[2], m[1]]); F2.append([m[0], m[1], m[2]])
		F = F2
	var Q: Array[Vector3] = []
	for p in P:
		var j := 1.0 + rng.randf_range(-jit, jit)
		var q := Vector3(p.x * r.x, p.y * r.y, p.z * r.z) * j
		q.y = maxf(q.y, -r.y * 0.35)    # flat-ish bottom sitting on the ground
		Q.append(c + q)
	B.part_begin(c)
	for f: Array in F:
		# icosahedron faces as listed are counter-clockwise from outside (three.js): Godot wants clockwise
		B.tri(Q[f[0]], Q[f[2]], Q[f[1]], cells[rng.randi() % cells.size()])
	B.part_end()


static func _hedge(B: Mesher, rng: RandomNumberGenerator, L: float, sub: int) -> void:
	var n := 4
	for k in n:
		var x := -L * 0.5 + (k + 0.5) * L / n + rng.randf_range(-0.2, 0.2)
		var h := rng.randf_range(0.82, 1.08)
		_lump(B, rng, Vector3(x, 0.95 * h, rng.randf_range(-0.12, 0.12)), Vector3(0.82, 0.98 * h, 0.76), HEDGE, 0.12, sub)
	# a lower fill between the lumps so the stretch reads as one hedge
	_lump(B, rng, Vector3(0, 0.55, 0), Vector3(L * 0.52, 0.62, 0.66), HEDGE, 0.06, 0)


# a crop row: a ridge along x (a broad foot, a narrow crest), the crest cut into ears every third of a metre so the
# row's top edge reads ragged, as standing wheat does
static func _row(B: Mesher, rng: RandomNumberGenerator, L: float, wb: float, wt: float, h: float, cells: Array, jag: float, step := 0.34) -> void:
	var steps := int(L / step)
	B.part_begin(Vector3(0, h * 0.35, 0), 2)
	var prev := []
	for s in steps + 1:
		var x := -L * 0.5 + s * L / steps
		var hh := h * (1.0 + (jag if s % 2 == 0 else -jag) + rng.randf_range(-0.03, 0.03))
		var w2 := wt * 0.5 * (1.0 + rng.randf_range(-0.2, 0.2))
		var mid := wb * 0.36
		var ring := [Vector3(x, 0.0, -wb * 0.5), Vector3(x, hh * 0.62, -mid), Vector3(x, hh, -w2), Vector3(x, hh, w2), Vector3(x, hh * 0.62, mid), Vector3(x, 0.0, wb * 0.5)]
		if not prev.is_empty():
			var c_side: int = cells[2] if s % 3 else cells[0]
			B.quad(prev[0], prev[1], ring[1], ring[0], cells[2])
			B.quad(prev[1], prev[2], ring[2], ring[1], c_side)
			B.quad(prev[2], prev[3], ring[3], ring[2], cells[1] if s % 2 else cells[0])
			B.quad(prev[3], prev[4], ring[4], ring[3], c_side)
			B.quad(prev[4], prev[5], ring[5], ring[4], cells[2])
		prev = ring
	_cap(B, prev, 1.0, cells[2])
	var first := []
	var x0 := -L * 0.5
	for q: Vector3 in [Vector3(x0, 0, -wb * 0.5), Vector3(x0, h * 0.62, -wb * 0.36), Vector3(x0, h, -wt * 0.5), Vector3(x0, h, wt * 0.5), Vector3(x0, h * 0.62, wb * 0.36), Vector3(x0, 0, wb * 0.5)]:
		first.append(q)
	_cap(B, first, -1.0, cells[2])
	B.part_end(false, false)   # no shell: dozens of parallel ridges would draw a lattice of ink lines


static func _corn(B: Mesher, rng: RandomNumberGenerator, L: float, shell := true) -> void:
	# maize: a leafy wall with a ragged crown and tassels, 2.0 - 2.4 m
	var steps := int(L / 0.6)
	B.part_begin(Vector3(0, 1.0, 0), 2)
	var prev := []
	for s in steps + 1:
		var x := -L * 0.5 + s * L / steps
		var hh := rng.randf_range(2.0, 2.4)
		var bulge := rng.randf_range(0.30, 0.42)
		var ring := [Vector3(x, 0.0, -0.18), Vector3(x, hh * 0.45, -bulge), Vector3(x, hh, -0.08), Vector3(x, hh, 0.08), Vector3(x, hh * 0.45, bulge), Vector3(x, 0.0, 0.18)]
		if prev.is_empty():
			_cap(B, ring, -1.0, 6)
		else:
			for q in 5:
				var cl: int = [6, 7, 6, 11, 7][(q + s) % 5]
				if q == 2:
					cl = 8
				B.quad(prev[q], prev[q + 1], ring[q + 1], ring[q], cl)
		prev = ring
	_cap(B, prev, 1.0, 6)
	B.part_end(false, shell)


# ---- crops built as Inkbolt builds its grass (windfarm Sward, dress GrassTuft): every blade / stalk a thin closed
# three-sided spike, faceted, no ink shell; colour from the palette cell

## a thin three-sided spike from a (foot) to b (tip), radius r at the foot
static func _spike(B: Mesher, a: Vector3, b: Vector3, r: float, cell: int, rot := 0.0) -> void:
	var ax := (b - a).normalized()
	var s1 := ax.cross(Vector3(0.31, 0.0, 0.95)).normalized()
	var s2 := ax.cross(s1).normalized()
	var p: Array[Vector3] = []
	for k in 3:
		var t := rot + TAU * k / 3.0
		p.append(a + (s1 * cos(t) + s2 * sin(t)) * r)
	B.part_begin((a + b) * 0.5 + (a - b) * 0.2, 1)
	for k in 3:
		B.tri(p[k], p[(k + 1) % 3], b, cell)
	B.part_end(false, false)


## a grain head: a three-sided double spike centred on c along ax, length L, radius r
static func _grain(B: Mesher, c: Vector3, ax: Vector3, L: float, r: float, cell_a: int, cell_b: int, rot := 0.0) -> void:
	ax = ax.normalized()
	var s1 := ax.cross(Vector3(0.31, 0.0, 0.95)).normalized()
	var s2 := ax.cross(s1).normalized()
	var p: Array[Vector3] = []
	for k in 3:
		var t := rot + TAU * k / 3.0
		p.append(c + (s1 * cos(t) + s2 * sin(t)) * r)
	var top := c + ax * L * 0.62
	var bot := c - ax * L * 0.38
	B.part_begin(c, 1)
	for k in 3:
		B.tri(p[k], p[(k + 1) % 3], top, cell_a if k != 1 else cell_b)
		B.tri(p[(k + 1) % 3], p[k], bot, cell_b)
	B.part_end(false, false)


## a leaf blade both ways round: foot (two points w apart along the stalk), bend point, tip
static func _leaf(B: Mesher, f0: Vector3, f1: Vector3, mid: Vector3, tip: Vector3, cell: int) -> void:
	B.part_begin(Vector3.ZERO, 0)
	B.tri(f0, f1, mid, cell, false)
	B.tri(f0, mid, f1, cell, false)
	B.tri(f1, tip, mid, cell, false)
	B.tri(f1, mid, tip, cell, false)
	B.part_end(false, false)


## a leaf ribbon along the points, half widths w (across: side), seen from both sides
static func _ribbon(B: Mesher, pts: Array, side: Vector3, w: Array, cell: int) -> void:
	B.part_begin(Vector3.ZERO, 0)
	for k in pts.size() - 1:
		var a0: Vector3 = pts[k] - side * float(w[k])
		var a1: Vector3 = pts[k] + side * float(w[k])
		var b0: Vector3 = pts[k + 1] - side * float(w[k + 1])
		var b1: Vector3 = pts[k + 1] + side * float(w[k + 1])
		B.tri(a0, a1, b1, cell, false)
		B.tri(a0, b1, b0, cell, false)
		B.tri(a0, b1, a1, cell, false)
		B.tri(a0, b0, b1, cell, false)
	B.part_end(false, false)


## a blade card: a tapered ribbon from foot through bend to tip, w wide at the foot (3 triangles)
static func _blade(B: Mesher, foot: Vector3, bend: Vector3, tip: Vector3, side: Vector3, w: float, cell: int) -> void:
	var s := side.normalized() * w * 0.5
	var s2 := s * 0.7
	B.card(foot - s, foot + s, bend + s2, cell, -1.0, 1.0, 1.0)
	B.card(foot - s, bend + s2, bend - s2, cell, -1.0, 1.0, -1.0)
	B.card(bend - s2, bend + s2, tip, cell, -1.0, 1.0, 0.0)


## an ear of grain: two crossed slim spindle cards along ax from c (4 triangles)
static func _ear(B: Mesher, c: Vector3, ax: Vector3, L: float, w: float, side: Vector3, cell: int) -> void:
	ax = ax.normalized()
	var s1 := side.normalized() * w * 0.5
	var s2 := ax.cross(s1).normalized() * w * 0.5
	var top := c + ax * L
	var mid := c + ax * L * 0.45
	for s in [s1, s2]:
		B.card(c, mid + s, top, cell, 0.0, 1.0, 0.0)
		B.card(c, top, mid - s, cell, 0.0, 0.0, -1.0)


# ripe wheat: a few flat stalks, slightly bent, each topped by a slim drooping ear (7 triangles a plant)
static func _wheat_clump(B: Mesher, rng: RandomNumberGenerator) -> void:
	B.part_begin(Vector3.ZERO, 0)
	for k in 6:
		var a := Vector3(rng.randf_range(-0.13, 0.13), -0.02, rng.randf_range(-0.13, 0.13))
		var h := rng.randf_range(0.8, 1.1)
		var lean := Vector2.from_angle(rng.randf() * TAU) * rng.randf_range(0.04, 0.12)
		var side := Vector3(-lean.y, 0.0, lean.x) if lean.length() > 0.001 else Vector3.RIGHT
		side = side.rotated(Vector3.UP, rng.randf_range(-0.6, 0.6))
		var bend := a + Vector3(lean.x * 0.4, h * 0.55, lean.y * 0.4)
		var tip := a + Vector3(lean.x, h, lean.y)
		_blade(B, a, bend, tip, side, rng.randf_range(0.03, 0.045), [3, 4, 3][k % 3])
		var droop := (tip - bend).normalized() + Vector3(lean.x, -0.25, lean.y) * 2.0
		_ear(B, tip - (tip - bend).normalized() * 0.03, droop, 0.15, 0.05, side, [5, 25, 5, 3][k % 4])
	B.part_end(false, false)


# maize: a tall flat stalk, three or four long arching leaves, a tassel (17 triangles a plant)
static func _corn_plant(B: Mesher, rng: RandomNumberGenerator) -> void:
	B.part_begin(Vector3.ZERO, 0)
	var h := rng.randf_range(1.9, 2.4)
	var top := Vector3(rng.randf_range(-0.06, 0.06), h, rng.randf_range(-0.06, 0.06))
	var face := Vector3.RIGHT.rotated(Vector3.UP, rng.randf() * TAU)
	_blade(B, Vector3(0, -0.02, 0), Vector3(top.x * 0.5, h * 0.5, top.z * 0.5), top, face, 0.05, 6)
	var nl := 3 + (rng.randi() % 2)
	for k in nl:
		var y := 0.45 + k * (h - 0.9) / nl
		var d := Vector2.from_angle(k * 2.4 + rng.randf_range(-0.4, 0.4))
		var L := rng.randf_range(0.6, 0.85)
		var f := Vector3(top.x * y / h, y, top.z * y / h)
		var dir := Vector3(d.x, 0.0, d.y)
		_blade(B, f, f + dir * L * 0.45 + Vector3(0, 0.3, 0), f + dir * L + Vector3(0, -0.05, 0), Vector3(-d.y, 0.0, d.x), 0.085, [6, 7, 11][k % 3])
	for k in 2:
		var d2 := Vector2.from_angle(k * PI * 0.5 + 0.3) * 0.13
		B.card(top - Vector3(0.015, 0.02, 0), top + Vector3(0.015, -0.02, 0), top + Vector3(d2.x, 0.3, d2.y), 8, -1.0, 1.0, 0.0)
	B.part_end(false, false)


# cabbage: a pale round heart wrapped in a few spreading outer leaves
static func _cabbage_head(B: Mesher, rng: RandomNumberGenerator) -> void:
	_lump(B, rng, Vector3(0, 0.15, 0), Vector3(0.17, 0.15, 0.17), [10, 9, 10], 0.15, 0)
	for k in 4:
		var d := Vector2.from_angle(k * TAU / 4.0 + rng.randf_range(-0.3, 0.3))
		var side := Vector3(-d.y, 0, d.x) * 0.12
		var f := Vector3(d.x * 0.08, 0.04, d.y * 0.08)
		_leaf(B, f - side, f + side, Vector3(d.x * 0.26, 0.16, d.y * 0.26), Vector3(d.x * 0.36, 0.05, d.y * 0.36), [9, 11, 9][k % 3])


# an end cap facing +x (sx 1) or -x (sx -1): a fan over the ring's points, wound by hand
static func _cap(B: Mesher, ring: Array, sx: float, cell: int) -> void:
	for q in range(1, ring.size() - 1):
		_cap_tri(B, ring[0], ring[q], ring[q + 1], sx, cell)


static func _cap_tri(B: Mesher, a: Vector3, b: Vector3, c: Vector3, sx: float, cell: int) -> void:
	if (c - a).cross(b - a).x * sx >= 0.0:
		B.tri(a, b, c, cell, false)
	else:
		B.tri(a, c, b, cell, false)


# a cylinder along y (or lying along x when lying), n sides, faceted, ink shell
static func _cyl(B: Mesher, c: Vector3, r: float, L: float, n: int, cell_side: int, cell_end: int, lying := false) -> void:
	B.part_begin(c)
	var a := []
	var b := []
	for k in n:
		var th := TAU * k / n
		var p := Vector3(cos(th) * r, sin(th) * r, 0.0)
		if lying:
			a.append(c + Vector3(-L * 0.5, p.y, p.x))
			b.append(c + Vector3(L * 0.5, p.y, p.x))
		else:
			a.append(c + Vector3(p.x, -L * 0.5, p.y))
			b.append(c + Vector3(p.x, L * 0.5, p.y))
	for k in n:
		var k1 := (k + 1) % n
		B.quad(a[k], a[k1], b[k1], b[k], cell_side)
	for k in range(1, n - 1):
		B.tri(a[0], a[k + 1], a[k], cell_end)
		B.tri(b[0], b[k], b[k + 1], cell_end)
	B.part_end(true)


## an axis-aligned box part (faceted, own shell); top: the cell of the top face (-1: the side cell)
static func _box(B: Mesher, c: Vector3, sz: Vector3, cell: int, top := -1) -> void:
	var h := sz * 0.5
	var p := []
	for i in 8:
		p.append(c + Vector3(h.x if (i & 1) else -h.x, h.y if (i & 2) else -h.y, h.z if (i & 4) else -h.z))
	B.part_begin(c)
	B.quad(p[2], p[3], p[7], p[6], top if top >= 0 else cell)   # top
	B.quad(p[0], p[1], p[5], p[4], cell)                          # bottom
	B.quad(p[0], p[2], p[6], p[4], cell)
	B.quad(p[1], p[3], p[7], p[5], cell)
	B.quad(p[0], p[1], p[3], p[2], cell)
	B.quad(p[4], p[5], p[7], p[6], cell)
	B.part_end()


## a square frustum along y (w0 wide at y0, w1 at y1), sides only unless capped
static func _frustum(B: Mesher, y0: float, y1: float, w0: float, w1: float, cell: int, cap := false) -> void:
	var a := w0 * 0.5
	var b := w1 * 0.5
	var lo := [Vector3(-a, y0, -a), Vector3(a, y0, -a), Vector3(a, y0, a), Vector3(-a, y0, a)]
	var hi := [Vector3(-b, y1, -b), Vector3(b, y1, -b), Vector3(b, y1, b), Vector3(-b, y1, b)]
	B.part_begin(Vector3(0, (y0 + y1) * 0.5, 0), 3)
	for k in 4:
		B.quad(lo[k], lo[(k + 1) % 4], hi[(k + 1) % 4], hi[k], cell)
	if cap:
		B.quad(hi[0], hi[1], hi[2], hi[3], cell)
	B.part_end()


# a road bridge over the stream: timber deck on two stone abutments, low stone parapets (12 m along x, 7.6 m wide;
# the deck's top at y = 0)
static func _bridge(B: Mesher) -> void:
	for sx in [-1.0, 1.0]:
		_box(B, Vector3(sx * 5.0, -2.0, 0.0), Vector3(3.0, 3.1, 7.6), 15, 14)
		_box(B, Vector3(sx * 3.7, -1.2, 0.0), Vector3(0.5, 1.5, 7.2), 14)
	_box(B, Vector3(0, -0.225, 0), Vector3(12.0, 0.45, 6.8), 22, 21)
	for k in 7:
		_box(B, Vector3(-3.0 + k * 1.0, -0.62, 0), Vector3(0.28, 0.34, 6.6), 22)
	for sz in [-1.0, 1.0]:
		_box(B, Vector3(0, 0.45, sz * 3.6), Vector3(12.0, 0.9, 0.4), 14, 15)
		for k in 3:
			_box(B, Vector3(-4.5 + k * 4.5, 0.55, sz * 3.6), Vector3(0.6, 1.1, 0.6), 15, 14)


# the relay tower: a banded steel mast on its plinth, a platform, two dish antennas, the whip and its warning light
static func _relay_tower(B: Mesher) -> void:
	_box(B, Vector3(0, 0.3, 0), Vector3(3.2, 0.6, 3.2), 16, 17)
	var bands := 8
	for k in bands:
		var y0 := 0.6 + k * 4.2
		var y1 := y0 + 4.2
		var w0 := lerpf(2.0, 0.9, float(k) / bands)
		var w1 := lerpf(2.0, 0.9, float(k + 1) / bands)
		_frustum(B, y0, y1, w0, w1, 24 if k % 2 == 0 else 23, k == bands - 1)
	_box(B, Vector3(0, 26.0, 0), Vector3(3.4, 0.3, 3.4), 18, 19)
	for c in [Vector3(-1.6, 26.7, -1.6), Vector3(1.6, 26.7, -1.6), Vector3(1.6, 26.7, 1.6), Vector3(-1.6, 26.7, 1.6)]:
		_box(B, c, Vector3(0.12, 1.1, 0.12), 31)
	_cyl(B, Vector3(-1.4, 22.0, 0), 1.2, 0.45, 12, 23, 19, true)
	_cyl(B, Vector3(0, 29.0, -1.0), 0.8, 0.35, 10, 23, 19, false)
	_box(B, Vector3(0, 37.0, 0), Vector3(0.16, 6.0, 0.16), 31)
	_box(B, Vector3(0, 40.2, 0), Vector3(0.4, 0.4, 0.4), 34)
	_box(B, Vector3(0, 18.0, 0.0), Vector3(0.5, 0.5, 2.6), 18)


static func _chimney(B: Mesher) -> void:
	var n := 8
	var rows := [[0.0, 2.6, 12], [1.0, 2.55, 13], [30.0, 1.9, 12], [33.0, 1.85, 12], [33.2, 2.15, 17], [34.4, 2.15, 17], [34.6, 1.9, 13], [37.2, 1.85, 13], [37.4, 2.05, 31], [38.0, 2.05, 31]]
	B.part_begin(Vector3(0, 19, 0), 3)
	for k in rows.size() - 1:
		var y0: float = rows[k][0]
		var y1: float = rows[k + 1][0]
		var r0: float = rows[k][1]
		var r1: float = rows[k + 1][1]
		var cl: int = rows[k][2]
		for s in n:
			var t0 := TAU * s / n + 0.3927
			var t1 := TAU * (s + 1) / n + 0.3927
			var p00 := Vector3(cos(t0) * r0, y0, sin(t0) * r0)
			var p10 := Vector3(cos(t1) * r0, y0, sin(t1) * r0)
			var p01 := Vector3(cos(t0) * r1, y1, sin(t0) * r1)
			var p11 := Vector3(cos(t1) * r1, y1, sin(t1) * r1)
			if absf(y1 - y0) < 0.5 and absf(r1 - r0) > 0.1:
				B.quad(p00, p10, p11, p01, cl)
			else:
				B.quad(p00, p10, p11, p01, cl if (s + k) % 3 != 0 else 13)
	# the top (dark inside of the flue)
	var top: float = rows[rows.size() - 1][0]
	var rt: float = rows[rows.size() - 1][1]
	for s in n:
		var t0 := TAU * s / n + 0.3927
		var t1 := TAU * (s + 1) / n + 0.3927
		var fa := Vector3(0, top - 0.6, 0)
		var fb := Vector3(cos(t0) * rt, top, sin(t0) * rt)
		var fc := Vector3(cos(t1) * rt, top, sin(t1) * rt)
		if (fc - fa).cross(fb - fa).y < 0.0:
			B.tri(fa, fc, fb, 31, false)
		else:
			B.tri(fa, fb, fc, 31, false)
	B.part_end(true)


# ------------------------------------------------------------------------------------------------ mesh builder

## A small builder with the kit mesh contract. Parts are closed shells; part_end() adds the part's inverted ink
## shell: every vertex moved out by BAKED along the averaged normal of its position, winding reversed, UV2.x = the
## shell direction's length, NORMAL = its unit direction.
class Mesher:
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var UV := PackedVector2Array()
	var UV2 := PackedVector2Array()
	var C := PackedColorArray()
	var I := PackedInt32Array()
	var _p0 := 0
	var _i0 := 0
	var _c := Vector3.ZERO
	var _mode := 1

	## mode: how faces are turned outward: 0 as given, 1 away from the centre point, 2 away from the line along x
	## through it, 3 away from the line along y through it
	func part_begin(centre: Vector3, mode := 1) -> void:
		_p0 = V.size()
		_i0 = I.size()
		_c = centre
		_mode = mode

	func _col(p: Vector3) -> Color:
		# R classic AO 1, G ground-contact AO (dark at the foot, as the kits), B wear
		return Color(1.0, clampf(0.35 + p.y * 0.9, 0.35, 1.0), 0.5, 1.0)

	## a triangle, clockwise seen from outside (Godot front face)
	func tri(a: Vector3, b: Vector3, c: Vector3, cell: int, auto := true) -> void:
		var n := (c - a).cross(b - a).normalized()
		var m := (a + b + c) / 3.0
		var ref := _c
		if _mode == 2:
			ref = Vector3(m.x, _c.y, _c.z)
		elif _mode == 3:
			ref = Vector3(_c.x, m.y, _c.z)
		if auto and _mode > 0 and n.dot(m - ref) < 0.0:   # parts are convex round their centre: face away from it
			var t := b
			b = c
			c = t
			n = -n
		var uv := FarmPieces.cell_uv(cell)
		var base := V.size()
		for p in [a, b, c]:
			V.append(p); N.append(n); UV.append(uv); UV2.append(Vector2.ZERO); C.append(_col(p))
		I.append_array(PackedInt32Array([base, base + 1, base + 2]))

	## a card triangle (drawn from both sides by the card material): e* = across-blade coordinate (-1 edge .. 0 spine)
	func card(a: Vector3, b: Vector3, c: Vector3, cell: int, ea: float, eb: float, ec: float) -> void:
		var n := (c - a).cross(b - a).normalized()
		var uv := FarmPieces.cell_uv(cell)
		var base := V.size()
		var e := [ea, eb, ec]
		var k := 0
		for p in [a, b, c]:
			V.append(p); N.append(n); UV.append(uv); UV2.append(Vector2(0.0, e[k])); C.append(_col(p))
			k += 1
		I.append_array(PackedInt32Array([base, base + 1, base + 2]))

	## a quad a b c d going round clockwise seen from outside
	func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, cell: int) -> void:
		tri(a, b, c, cell)
		tri(a, c, d, cell)

	func part_end(radial := false, shell := true) -> void:
		if not shell:
			return
		# averaged normals per position (welded by rounding)
		var acc := {}
		for k in range(_p0, V.size()):
			var key := V[k].snapped(Vector3(0.001, 0.001, 0.001))
			acc[key] = (acc.get(key, Vector3.ZERO) as Vector3) + N[k]
		var base := V.size()
		var n0 := base - _p0
		for k in range(_p0, base):
			var key := V[k].snapped(Vector3(0.001, 0.001, 0.001))
			var d: Vector3 = (acc[key] as Vector3).normalized()
			if radial:
				var rd := V[k] - _c
				rd.y *= 0.05
				d = (d + rd.normalized() * 0.3).normalized()
			# keep the shell's offset even across faces: 1 / cos of the widest angle to a face normal, capped
			var L := 1.0 / maxf(0.35, d.dot(N[k]))
			V.append(V[k] + d * L * FarmPieces.BAKED)
			N.append(d)
			UV.append(UV[k])
			UV2.append(Vector2(L, 0.0))
			C.append(C[k])
		for t in range(_i0, I.size(), 3):
			I.append(I[t] - _p0 + base)
			I.append(I[t + 2] - _p0 + base)
			I.append(I[t + 1] - _p0 + base)

	func finish() -> Dictionary:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = V
		arr[Mesh.ARRAY_NORMAL] = N
		arr[Mesh.ARRAY_TEX_UV] = UV
		arr[Mesh.ARRAY_TEX_UV2] = UV2
		arr[Mesh.ARRAY_COLOR] = C
		arr[Mesh.ARRAY_INDEX] = I
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		return {"fam": "farm", "v": V, "n": N, "uv": UV, "uv2": UV2, "col": C, "idx": I, "mesh": am, "aabb": am.get_aabb()}
