class_name FarmDress
extends RefCounted
## The Farmlands dressing (dress.js on an open map): decals laid on the ground (the look's decal atlas and material:
## lit, alpha-blended, the sun shadow, one merged mesh per 80 m block) and clutter pieces of the dress kit (stones,
## grass tufts, leaf piles). On a level Inkbolt picks decal cells from the zone grid; here they follow what the
## ground is: puddles in the ruts and wheel marks on the tracks, oil, cracks, wheel marks and grime on the factory
## yard, grime, leaves and footprints on the village square, moss and leaves under trees.

const BLOCK := 80.0
## dress.js TYPES (size range m, tint, strength) for the decals used here
const TYPES := {
	"oil": [[0.8, 2.0], [0.30, 0.28, 0.26], 0.85], "oil2": [[0.6, 1.4], [0.28, 0.26, 0.25], 0.85],
	"water": [[0.9, 2.4], [0.55, 0.55, 0.52], 0.55], "crack": [[0.8, 1.8], [0.30, 0.30, 0.30], 0.9],
	"crack2": [[0.7, 1.4], [0.30, 0.30, 0.30], 0.9], "tyre": [[2.0, 3.0], [0.30, 0.30, 0.30], 0.6],
	"scuff": [[1.2, 2.6], [0.45, 0.43, 0.40], 0.5], "puddle": [[1.0, 2.6], [0.30, 0.32, 0.34], 0.7],
	"patch": [[0.8, 1.6], [1.0, 0.98, 0.95], 0.7], "chevrons": [[1.4, 1.8], [0.95, 0.80, 0.22], 0.85],
	"leaves": [[0.7, 1.3], [0.62, 0.48, 0.24], 0.9], "prints": [[0.8, 1.2], [0.32, 0.27, 0.22], 0.6],
	"grime": [[1.0, 2.6], [0.42, 0.39, 0.35], 0.42], "grime2": [[1.0, 2.6], [0.42, 0.39, 0.35], 0.42],
	"moss": [[0.8, 1.8], [0.36, 0.48, 0.22], 0.7], "manhole": [[1.0, 1.0], [0.6, 0.58, 0.55], 1.0],
	"drain": [[0.6, 0.6], [0.55, 0.55, 0.55], 1.0], "soot": [[1.0, 2.2], [0.22, 0.22, 0.23], 0.7],
}
## data/decals.gen.js: atlas cells (8 x 8, rows top-down)
const CELL := {"oil": 0, "oil2": 1, "water": 2, "water2": 3, "rust": 4, "leak": 5, "sootStreak": 6, "soot": 7, "crack": 8, "crack2": 9,
	"crack3": 10, "tyre": 11, "scuff": 12, "puddle": 13, "patch": 14, "drain": 15, "manhole": 16, "grate": 17, "arrow": 18, "chevrons": 19,
	"paper": 36, "leaves": 37, "prints": 38, "grime": 41, "grime2": 42, "grimeBase": 43, "moss": 44}

var T: FarmTerrain
var world: ZoneBoxWorld
var rng := RandomNumberGenerator.new()
var _blocks := {}       # "bx|bz" -> arrays
var count := 0
var clutter := 0


func _init(t: FarmTerrain, w: ZoneBoxWorld) -> void:
	T = t
	world = w
	rng.seed = 4


static func _pick(list: Array, r: float) -> String:
	var tot := 0.0
	for e: Array in list:
		tot += float(e[1])
	var x := r * tot
	for e: Array in list:
		x -= float(e[1])
		if x <= 0.0:
			return e[0]
	return list[list.size() - 1][0]


## a decal of the named type centred at (x, z), turned by yaw, conforming to the ground (4 x 4 cells)
func decal(name: String, x: float, z: float, yaw: float, size := -1.0) -> void:
	var D: Array = TYPES[name]
	var s: float = size if size > 0.0 else rng.randf_range(D[0][0], D[0][1])
	var key := "%d|%d" % [floori(x / BLOCK), floori(z / BLOCK)]
	if not _blocks.has(key):
		_blocks[key] = Block.new()
	var B: Block = _blocks[key]
	var cell: int = CELL[name]
	var u0 := (cell % 8) / 8.0 + 0.5 / 512.0
	var v0 := floorf(cell / 8.0) / 8.0 + 0.5 / 512.0
	var du := 1.0 / 8.0 - 1.0 / 512.0
	var tint: Array = D[1]
	var col := Color(tint[0], tint[1], tint[2], float(D[2]))
	var cs := cos(yaw)
	var sn := sin(yaw)
	var n := 4
	var base := B.v.size()
	for j in n + 1:
		for i in n + 1:
			var lx := (float(i) / n - 0.5) * s
			var lz := (float(j) / n - 0.5) * s
			var wx := x + lx * cs + lz * sn
			var wz := z - lx * sn + lz * cs
			B.v.append(Vector3(wx, T.height_at(wx, wz) + 0.025, wz))
			B.n.append(T.normal_at(wx, wz))
			B.c.append(col)
			B.uv.append(Vector2(u0 + du * float(i) / n, v0 + du * float(j) / n))
	for j in n:
		for i in n:
			var a := base + j * (n + 1) + i
			B.i.append_array(PackedInt32Array([a, a + 1, a + n + 2, a, a + n + 2, a + n + 1]))
	count += 1


## lay the decals and the clutter (clutter through the kit placer: MultiMeshes of the dress kit)
func decals_and_clutter(kit: FarmKit) -> void:
	# tracks: puddles in the ruts, wheel marks, footprints
	for R: Array in FarmPlan.ROADS:
		var w: float = R[0]
		var pts: Array = R[1]
		for k in pts.size() - 1:
			var a: Vector2 = pts[k]
			var b: Vector2 = pts[k + 1]
			var L := a.distance_to(b)
			var dir := (b - a) / L
			var side := Vector2(-dir.y, dir.x)
			var s := rng.randf() * 6.0
			while s < L:
				var c := a + dir * s
				var r := rng.randf()
				var yaw := FarmLayout.along(a, b)
				# no wheel-mark arcs where the drop looks out (the first thing the player sees)
				var near_drop := Vector2(c.x - FarmPlan.DROP.x, c.y - FarmPlan.DROP.z).length() < 45.0
				if T.stream_dist(c.x, c.y) > 6.0 and T.height_at(c.x, c.y) > 0.5 and not near_drop:
					if r < 0.22:
						var off := w * 0.24 * (1.0 if rng.randf() < 0.5 else -1.0)
						var p := c + side * off
						decal("puddle", p.x, p.y, yaw + rng.randf_range(-0.3, 0.3), rng.randf_range(1.0, 2.0))
					elif r < 0.5:
						decal("tyre", c.x, c.y, yaw + R90() + rng.randf_range(-0.15, 0.15))
					elif r < 0.7:
						var p2 := c + side * rng.randf_range(-w * 0.3, w * 0.3)
						decal(["prints", "grime", "scuff"][rng.randi() % 3], p2.x, p2.y, rng.randf() * TAU)
				s += rng.randf_range(4.0, 9.0)
	# the factory yard
	var F := FarmPlan.FACTORY
	for k in 260:
		var x := F.x + rng.randf_range(-46.0, 46.0)
		var z := F.z + 2.0 + rng.randf_range(-40.0, 40.0)
		var name := _pick([["oil", 3], ["oil2", 2], ["grime", 4], ["crack", 2], ["crack2", 1], ["tyre", 3], ["patch", 1], ["scuff", 2], ["water", 1], ["soot", 0.5]], rng.randf())
		decal(name, x, z, rng.randf() * TAU)
	for k in 6:
		decal("manhole", F.x + rng.randf_range(-35.0, 35.0), F.z + rng.randf_range(-30.0, 30.0), rng.randf() * TAU)
	# the village square
	var S := FarmPlan.VILLAGE
	for k in 60:
		var a2 := rng.randf() * TAU
		var d := sqrt(rng.randf()) * 20.0
		var name2 := _pick([["grime", 3], ["leaves", 2], ["prints", 2], ["patch", 0.6], ["grime2", 2], ["water", 0.6]], rng.randf())
		decal(name2, S.x + cos(a2) * d, S.z + sin(a2) * d, rng.randf() * TAU)
	# the relay camp and the evac field: trampled ground
	for C: Vector3 in [FarmPlan.RELAY, FarmPlan.EVAC]:
		for k in 24:
			var a3 := rng.randf() * TAU
			var d3 := sqrt(rng.randf()) * 17.0
			decal(_pick([["prints", 3], ["tyre", 2], ["grime", 2], ["scuff", 1]], rng.randf()), C.x + cos(a3) * d3, C.z + sin(a3) * d3, rng.randf() * TAU)
	# clutter: stones along the track verges, grass tufts and leaf piles at the feet of walls, houses and trees
	var out := PackedInt32Array()
	var x0 := FarmPlan.PLAY.position.x
	var z0 := FarmPlan.PLAY.position.y
	var x := x0
	while x < FarmPlan.PLAY.end.x:
		var z := z0
		while z < FarmPlan.PLAY.end.y:
			var jx := x + rng.randf_range(-1.5, 1.5)
			var jz := z + rng.randf_range(-1.5, 1.5)
			var rd := T.road_dist(jx, jz)
			var half := T.road_w[T._corner(jx, jz)] * 0.5
			var pick := ""
			if rd > half - 0.2 and rd < half + 1.4 and rng.randf() < 0.35:
				pick = ["dress:StonesA", "dress:GrassTuft", "dress:GrassTuft2", "dress:GrassTuft"][rng.randi() % 4]
			elif rd > half + 1.0:
				world.query(jx - 1.2, jz - 1.2, jx + 1.2, jz + 1.2, out)
				var hit := false
				for id in out:
					if world.no_ray[id] == 0 and jx > world.bx0[id] - 1.2 and jx < world.bx1[id] + 1.2 and jz > world.bz0[id] - 1.2 and jz < world.bz1[id] + 1.2 \
							and not (jx > world.bx0[id] and jx < world.bx1[id] and jz > world.bz0[id] and jz < world.bz1[id]):
						hit = true
						break
				if hit and rng.randf() < 0.6:
					pick = ["dress:GrassTuft", "dress:GrassTuft2", "dress:GrassTuft", "dress:StonesA", "dress:GrassTuft2", "dress:GrassTuft", "dress:StonesB"][rng.randi() % 7]
			if pick != "":
				kit.put(pick, jx, jz, rng.randf() * TAU, {"kind": "none", "multi": true, "fit": "centre", "shade": 0.0, "no_shadow": true, "s": rng.randf_range(1.0, 1.6), "block": 40.0, "fade": Vector2(50.0, 66.0)})
				clutter += 1
			z += 1.6
		x += 1.6


static func R90() -> float:
	return PI / 2.0


func build(root: Node3D) -> void:
	for key: String in _blocks:
		var B: Block = _blocks[key]
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = B.v
		arr[Mesh.ARRAY_NORMAL] = B.n
		arr[Mesh.ARRAY_COLOR] = B.c
		arr[Mesh.ARRAY_TEX_UV] = B.uv
		var uv2 := PackedVector2Array()
		uv2.resize(B.v.size())
		arr[Mesh.ARRAY_TEX_UV2] = uv2
		arr[Mesh.ARRAY_INDEX] = B.i
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		var mi := MeshInstance3D.new()
		mi.name = "Decals_" + key.replace("|", "_")
		mi.mesh = am
		mi.material_override = ZoneLook.decal_material()
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.set_meta("dress", true)
		mi.set_meta("noShadow", true)
		root.add_child(mi)


class Block:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var uv := PackedVector2Array()
	var i := PackedInt32Array()
