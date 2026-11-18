class_name InkProjectiles
extends Node3D
## Port of Inkbolt Source/src/game/projectiles.js (IB.Projectiles): the robots' bolts and the queued blasts
## (Gunner bolts, Drone bursts, Bomber blasts, the player's frag cans and Boom cans go through explode()).
##   fire(x, y, z, dx, dy, dz, speed, dmg, src, vs)   one bolt (dir normalised here); returns it (set .kind after)
##   explode(x, y, z, R, D, Dr, src)                  queued blast (60 ms later, so chains ripple)
##   update(dt, ctx)                                  ctx = {player: {x, y, z, alive}, hurt: Callable(src, dmg),
##                                                    shake: Callable(trauma), onKill: Callable(robot)}
## Pools: 96 bolts, 8 blasts (5 lobes each), 16 queued blasts, drawn by ONE MultiMesh: an unlit sphere with an
## inverted-hull ink outline (a bolt = amber head + a stretched red trail; the lobe cloud only when Boom is absent).
## Collision: bolt segment vs player capsule (r 0.35, h 1.7), ray + sphere vs world boxes.
## Blast damage: D * (1 - d/R)^0.7 within R of the target's surface, x0.5 behind cover, knockback.

const BOLT_CAP := 96
const BLAST_CAP := 8
const LOBES := 5
const QUEUE_CAP := 16
const HIT_R := 0.08
const VIS_R := 0.12
const PLAYER_R := 0.35
const PLAYER_H := 1.7
const LIFE := 3.0
const TRAIL := 0.95
const BLAST_T := 0.42
const KIND := {   # head, trail colours per round kind
	"bullet": [0xFFF1B8, 0xFFD86A], "boom": [0xFFB04A, 0xFF5A1E], "shock": [0xC8F6FF, 0x3FC8FF], "acid": [0xD6FF8A, 0x5BE03A]}
const C_HEAD := 0xFFC83A

var bolts: Array = []
var blasts: Array = []
var queue: Array = []
var next := 0
var bolt_count := 0
var ctx := {}
var ranged_mul := 1.0     ## IB.AI.rangedMul (early levels: x0.75)
var rand: Callable = func() -> float: return randf()
var mm: MultiMesh
var mesh_inst: MultiMeshInstance3D


# ---------------- pure helpers ----------------
## squared distance between segments P0P1 and Q0Q1 (closest points, clamped; Ericson 5.1.9)
static func seg_seg_dist2(p0x: float, p0y: float, p0z: float, p1x: float, p1y: float, p1z: float, q0x: float, q0y: float, q0z: float, q1x: float, q1y: float, q1z: float) -> float:
	var d1x := p1x - p0x; var d1y := p1y - p0y; var d1z := p1z - p0z
	var d2x := q1x - q0x; var d2y := q1y - q0y; var d2z := q1z - q0z
	var rx := p0x - q0x; var ry := p0y - q0y; var rz := p0z - q0z
	var a := d1x * d1x + d1y * d1y + d1z * d1z
	var e := d2x * d2x + d2y * d2y + d2z * d2z
	var f := d2x * rx + d2y * ry + d2z * rz
	var s := 0.0
	var t := 0.0
	if a <= 1e-12 and e <= 1e-12:
		s = 0.0; t = 0.0
	elif a <= 1e-12:
		s = 0.0; t = clampf(f / e, 0.0, 1.0)
	else:
		var c := d1x * rx + d1y * ry + d1z * rz
		if e <= 1e-12:
			t = 0.0; s = clampf(-c / a, 0.0, 1.0)
		else:
			var b := d1x * d2x + d1y * d2y + d1z * d2z
			var den := a * e - b * b
			s = clampf((b * f - c * e) / den, 0.0, 1.0) if den > 1e-12 else 0.0
			t = (b * s + f) / e
			if t < 0.0:
				t = 0.0; s = clampf(-c / a, 0.0, 1.0)
			elif t > 1.0:
				t = 1.0; s = clampf((b - c) / a, 0.0, 1.0)
	var dx := (p0x + d1x * s) - (q0x + d2x * t)
	var dy := (p0y + d1y * s) - (q0y + d2y * t)
	var dz := (p0z + d1z * s) - (q0z + d2z * t)
	return dx * dx + dy * dy + dz * dz


## does the moving sphere (segment A->B, radius br) touch a vertical capsule (axis x,z from y0 to y1, radius cr)?
static func seg_hits_capsule(ax: float, ay: float, az: float, bx: float, by: float, bz: float, cx: float, y0: float, y1: float, cz: float, cr: float, br: float) -> bool:
	var R := cr + br
	return seg_seg_dist2(ax, ay, az, bx, by, bz, cx, y0, cz, cx, y1, cz) <= R * R


## sphere vs AABB {x0,y0,z0,x1,y1,z1}
static func sphere_box(x: float, y: float, z: float, r: float, b: Variant) -> bool:
	var cx := clampf(x, float(WeaponsEnv.bf(b, "x0", 0.0)), float(WeaponsEnv.bf(b, "x1", 0.0)))
	var cy := clampf(y, float(WeaponsEnv.bf(b, "y0", 0.0)), float(WeaponsEnv.bf(b, "y1", 0.0)))
	var cz := clampf(z, float(WeaponsEnv.bf(b, "z0", 0.0)), float(WeaponsEnv.bf(b, "z1", 0.0)))
	var dx := x - cx; var dy := y - cy; var dz := z - cz
	return dx * dx + dy * dy + dz * dz <= r * r


## blast falloff: D * (1 - d/R)^0.7 for d < R, halved behind cover
static func blast_damage(d: float, R: float, D: float, covered: bool) -> float:
	if d >= R:
		return 0.0
	return D * pow(1.0 - maxf(0.0, d) / R, 0.7) * (0.5 if covered else 1.0)


# ---------------- pools ----------------
func _init() -> void:
	for i in BOLT_CAP:
		bolts.append({"on": false, "x": 0.0, "y": 0.0, "z": 0.0, "vx": 0.0, "vy": 0.0, "vz": 0.0, "sp": 0.0, "t": 0.0, "dmg": 0.0, "vs": 0, "kind": "", "src": {"x": 0.0, "z": 0.0, "type": "gunner", "proj": true}})
	for i in BLAST_CAP:
		blasts.append({"on": false, "x": 0.0, "y": 0.0, "z": 0.0, "R": 3.0, "t": 0.0, "lobe": PackedFloat32Array()})
		(blasts[i]["lobe"] as PackedFloat32Array).resize(LOBES * 4)
	for i in QUEUE_CAP:
		queue.append({"on": false, "t": 0.0, "x": 0.0, "y": 0.0, "z": 0.0, "R": 3.0, "D": 0.0, "Dr": 0.0, "src": {"x": 0.0, "z": 0.0, "type": "bomber", "proj": true}})
	# unlit sphere + inverted hull (the hull is a second, flipped sphere pushed out along its normal in the shader)
	mm = MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = _ink_sphere()
	mm.instance_count = BLAST_CAP * LOBES + BOLT_CAP * 2
	mm.visible_instance_count = 0
	mesh_inst = MultiMeshInstance3D.new()
	mesh_inst.multimesh = mm
	mesh_inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mesh_inst.custom_aabb = AABB(Vector3(-2000, -500, -2000), Vector3(4000, 1000, 4000))
	add_child(mesh_inst)


static func _ink_sphere() -> ArrayMesh:
	# THREE.SphereGeometry(1, 10, 7) twice: the solid, and the hull (UV2.x = 1, wound the other way)
	var sm := SphereMesh.new()
	sm.radius = 1.0
	sm.height = 2.0
	sm.radial_segments = 10
	sm.rings = 6
	var src := sm.get_mesh_arrays()
	var pos: PackedVector3Array = src[Mesh.ARRAY_VERTEX]
	var idx: PackedInt32Array = src[Mesh.ARRAY_INDEX]
	var n := pos.size()
	var P := PackedVector3Array()
	var N := PackedVector3Array()
	var U2 := PackedVector2Array()
	var I := PackedInt32Array()
	for k in 2:
		for i in n:
			P.append(pos[i])
			N.append(pos[i].normalized())
			U2.append(Vector2(float(k), 0.0))
	for i in range(0, idx.size(), 3):
		I.append(idx[i]); I.append(idx[i + 1]); I.append(idx[i + 2])
	for i in range(0, idx.size(), 3):
		I.append(idx[i] + n); I.append(idx[i + 2] + n); I.append(idx[i + 1] + n)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = P
	arr[Mesh.ARRAY_NORMAL] = N
	arr[Mesh.ARRAY_TEX_UV2] = U2
	arr[Mesh.ARRAY_INDEX] = I
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/weapons/ink_sphere.gdshader")
	mat.set_shader_parameter("u_display_out", InkLook.display_buffer)
	m.surface_set_material(0, mat)
	return m


func clear() -> void:
	for b: Dictionary in bolts:
		b["on"] = false
	for b: Dictionary in blasts:
		b["on"] = false
	for q: Dictionary in queue:
		q["on"] = false
	mm.visible_instance_count = 0
	bolt_count = 0


## vs: 0 a bolt at the player; 1 a rogue's bolt: hits robots that are not rogue, never the player; 2 a bolt at a
## rogue: hits rogue robots, and the player if he is in the way
func fire(x: float, y: float, z: float, dx: float, dy: float, dz: float, speed: float, dmg: float, src: Variant = null, vs: int = 0) -> Dictionary:
	var b: Dictionary = {}
	var found := false
	for i in BOLT_CAP:
		var c: Dictionary = bolts[(next + i) % BOLT_CAP]
		if not c["on"]:
			b = c
			next = (next + i + 1) % BOLT_CAP
			found = true
			break
	if not found:
		var oldest := 0
		for i in range(1, BOLT_CAP):
			if float(bolts[i]["t"]) > float(bolts[oldest]["t"]):
				oldest = i
		b = bolts[oldest]
	var L := sqrt(dx * dx + dy * dy + dz * dz)
	if L == 0.0:
		L = 1.0
	b["on"] = true; b["t"] = 0.0; b["x"] = x; b["y"] = y; b["z"] = z; b["sp"] = speed
	b["vx"] = dx / L * speed; b["vy"] = dy / L * speed; b["vz"] = dz / L * speed; b["dmg"] = dmg
	b["src"]["x"] = float(WeaponsEnv.g(src, "x", x)) if src != null else x
	b["src"]["z"] = float(WeaponsEnv.g(src, "z", z)) if src != null else z
	b["src"]["type"] = str(WeaponsEnv.g(src, "type", "gunner")) if src != null else "gunner"
	b["vs"] = vs
	b["kind"] = ""
	return b


func explode(x: float, y: float, z: float, R: float, D: float, Dr: float, src: Variant = null) -> Dictionary:
	var q: Dictionary = queue[0]
	for i in QUEUE_CAP:
		if not queue[i]["on"]:
			q = queue[i]
			break
	q["on"] = true; q["t"] = 0.06; q["x"] = x; q["y"] = y; q["z"] = z; q["R"] = R; q["D"] = D; q["Dr"] = Dr
	q["src"]["x"] = x; q["src"]["z"] = z
	q["src"]["type"] = str(WeaponsEnv.g(src, "type", "bomber")) if src != null else "bomber"
	q["src"]["player"] = bool(WeaponsEnv.g(src, "player", false)) if src != null else false
	return q


static func _sfx(name: String, x: float, z: float, gain: float) -> void:
	Sfx.at(name, Vector2(x, z), gain)


static func covered(ax: float, ay: float, az: float, bx: float, by: float, bz: float) -> bool:
	var d := Vector3(bx - ax, by - ay, bz - az)
	var L := d.length()
	if L < 0.2:
		return false
	var h: Variant = WeaponsEnv.ray(Vector3(ax, ay, az), d / L, L - 0.15)
	return h != null and WeaponsEnv.bf(h, "box") != null


# special rounds: explosive = a small blast where it lands; shock / acid = a burst of colour, and on the player a
# short damage-over-time (IB.Troops.dot)
func _special(b: Dictionary, x: float, y: float, z: float, on_player: bool) -> void:
	var k: String = b["kind"]
	if k == "" or k == "bullet":
		return
	if k == "boom":
		var LB := 1.0
		explode(x, y, z, 1.7, float(b["dmg"]) * 0.8 * (1.0 if int(b["vs"]) == 1 else LB), 0.0, null)
		return
	var c: int = KIND[k][1]
	if k == "shock":
		WeaponsEnv.boom("zap", [x, y, z, 0.6, c])
	else:
		WeaponsEnv.boom("sparks", [x, y, z, 0.0, 0.6, 0.0, 8, c])
	WeaponsEnv.fx("puff", [x, y, z, 5, c, 0.12, 0.4, 2.2])
	if on_player:
		var dot: Callable = ctx.get("dot", Callable())   # IB.Troops.dot(kind, src, dps, dur)
		if dot.is_valid():
			dot.call(k, b["src"], 3.0 if k == "shock" else 2.5, 2.0 if k == "shock" else 3.5)


func _detonate(q: Dictionary) -> void:
	var x: float = q["x"]; var y: float = q["y"]; var z: float = q["z"]; var R: float = q["R"]
	var p: Dictionary = ctx.get("player", {})
	_sfx("boom", x, z, 1.0)
	var has_boom := WeaponsEnv.boom_ready()
	if has_boom:
		WeaponsEnv.boom("blast", [x, y, z, R, q["src"]["type"]])   # comic fireball, smoke, debris, ring, scorch, word, shake
	else:
		_blast_ball(x, y, z, R)
	# player: distance to the capsule surface, cover halves it
	if not p.is_empty() and bool(p.get("alive", true)):
		var px: float = p["x"]; var py: float = p["y"]; var pz: float = p["z"]
		var cy := maxf(py + PLAYER_R, minf(py + PLAYER_H - PLAYER_R, y))
		var dp := sqrt((px - x) * (px - x) + (cy - y) * (cy - y) + (pz - z) * (pz - z))
		var shake: Callable = ctx.get("shake", Callable())
		if shake.is_valid() and not has_boom:
			shake.call(0.6 if dp < 6.0 else 0.6 * maxf(0.0, 1.0 - (dp - 6.0) / 8.0))
		var dmg := blast_damage(dp - PLAYER_R, R, q["D"], covered(x, y, z, px, py + 1.0, pz))
		var hurt: Callable = ctx.get("hurt", Callable())
		if dmg > 0.5 and hurt.is_valid():
			hurt.call(q["src"], dmg * ranged_mul)
	# robots (Bombers caught in it go off next: AI.kill queues their own blast)
	var on_kill: Callable = ctx.get("onKill", Callable())
	for r in WeaponsEnv.robots():
		if not WeaponsEnv.fightable(r):
			continue
		var v := WeaponsEnv.vis(r)
		var rp := WeaponsEnv.pos(r)
		var ry := maxf(rp.y + float(v["y0"]), minf(rp.y + float(v["y1"]), y))
		var hx := rp.x - x; var hz := rp.z - z
		var hd := sqrt(hx * hx + hz * hz)
		var d := sqrt(hd * hd + (ry - y) * (ry - y)) - float(v["radius"])
		if d >= R:
			continue
		var rd := blast_damage(d, R, q["Dr"], covered(x, y, z, rp.x, ry, rp.z))
		if rd <= 0.0:
			continue
		var kb := 7.0 * (1.0 - maxf(0.0, d) / R) / (hd if hd != 0.0 else 1.0)
		WeaponsEnv.damage(r, rd, {"kx": hx * kb, "kz": hz * kb, "stagger": d < R * 0.6}, on_kill,
			{"splash": true, "element": "blast", "cls": "grenade" if q["src"]["type"] == "frag" else "", "weapon": q["src"]["type"], "kind": "hit", "point": Vector3(rp.x, ry, rp.z), "source": ctx.get("source") if q["src"].get("player", false) else null})
	# explosive canisters in reach light up and go off next (chains ripple); breakable doors in reach
	WeaponsEnv.boom("on_blast", [x, y, z, R])
	WeaponsEnv.call_cls("Doors", "blast", [x, y, z, R, maxf(float(q["Dr"]), float(q["D"]) * 3.0)])


# the original lobe cloud (used only when boom.gd is not loaded)
func _blast_ball(x: float, y: float, z: float, R: float) -> void:
	var bl: Dictionary = blasts[0]
	for i in BLAST_CAP:
		if not blasts[i]["on"]:
			bl = blasts[i]
			break
	bl["on"] = true; bl["t"] = 0.0; bl["x"] = x; bl["y"] = y; bl["z"] = z; bl["R"] = R
	var lobe: PackedFloat32Array = bl["lobe"]
	for i in LOBES:   # lobe 0 = core; the rest ring it, biased upward (offset xyz, size)
		var a: float = i * 2.4 + rand.call() * 0.8
		var e: float = 0.15 + rand.call() * 0.6
		var o: float = (0.3 + rand.call() * 0.12) if i > 0 else 0.0
		lobe[i * 4] = cos(a) * cos(e) * o
		lobe[i * 4 + 1] = sin(e) * o + (0.0 if i > 0 else 0.08)
		lobe[i * 4 + 2] = sin(a) * cos(e) * o
		lobe[i * 4 + 3] = (0.26 + rand.call() * 0.08) if i > 0 else 0.42
	bl["lobe"] = lobe
	var P := InkLook.PAL
	WeaponsEnv.fx("decal", [x, 0.01, z, 0.0, 1.0, 0.0, "splat", R * 1.05])
	WeaponsEnv.fx("puff", [x, y, z, 14, P["ink"], 0.35, 1.2, 6.5, -2.0])
	WeaponsEnv.fx("puff", [x, y + 0.2, z, 8, P["amber"], 0.3, 0.85, 5.0])
	WeaponsEnv.fx("puff", [x, y + 0.2, z, 4, P["paper"], 0.25, 0.6, 4.0])
	WeaponsEnv.fx("puff", [x, y, z, 4, P["red"], 0.25, 0.7, 4.5])
	WeaponsEnv.fx("chunk", [x, y, z, 6, 5.0])
	WeaponsEnv.fx("word", [["BLAM", "KRUNCH", "FWOOM"][int(rand.call() * 3.0) % 3], x, y + 0.9, z, 1.7])


func _hit_robot(b: Dictionary, nx: float, ny: float, nz: float) -> bool:
	for r in WeaponsEnv.robots():
		if not WeaponsEnv.fightable(r):
			continue
		if WeaponsEnv.rogue(r) if int(b["vs"]) == 1 else not WeaponsEnv.rogue(r):
			continue
		var v := WeaponsEnv.vis(r)
		var rp := WeaponsEnv.pos(r)
		var rad: float = v["radius"]
		if not seg_hits_capsule(b["x"], b["y"], b["z"], nx, ny, nz, rp.x, rp.y + float(v["y0"]) + rad * 0.5, rp.y + float(v["y1"]) - rad * 0.5, rp.z, rad, HIT_R):
			continue
		b["on"] = false
		var sp: float = b["sp"]
		WeaponsEnv.damage(r, b["dmg"], {"kx": float(b["vx"]) / sp * 2.0, "kz": float(b["vz"]) / sp * 2.0}, ctx.get("onKill", Callable()) if int(b["vs"]) == 1 else Callable(), {"kind": "hit", "point": Vector3(nx, ny, nz)})
		WeaponsEnv.boom("bolt_hit", [nx, ny, nz, -float(b["vx"]) / sp, -float(b["vy"]) / sp, -float(b["vz"]) / sp])
		_sfx("boltHit", nx, nz, 0.5)
		return true
	return false


func update(dt: float, c: Dictionary) -> void:
	ctx = c
	var p: Dictionary = c.get("player", {})
	var P := InkLook.PAL
	for q: Dictionary in queue:
		if q["on"]:
			q["t"] = float(q["t"]) - dt
			if float(q["t"]) <= 0.0:
				q["on"] = false
				_detonate(q)
	var hi := -1
	var p_alive: bool = not p.is_empty() and bool(p.get("alive", true))
	for i in BOLT_CAP:
		var b: Dictionary = bolts[i]
		if not b["on"]:
			continue
		b["t"] = float(b["t"]) + dt
		if float(b["t"]) > LIFE:
			b["on"] = false
			continue
		var bx: float = b["x"]; var by: float = b["y"]; var bz: float = b["z"]; var sp: float = b["sp"]
		var nx: float = bx + float(b["vx"]) * dt
		var ny: float = by + float(b["vy"]) * dt
		var nz: float = bz + float(b["vz"]) * dt
		# robot fights (rogues): robot capsules on the bolt's side
		if int(b["vs"]) != 0 and _hit_robot(b, nx, ny, nz):
			continue
		# player capsule
		if int(b["vs"]) != 1 and p_alive and seg_hits_capsule(bx, by, bz, nx, ny, nz, p["x"], float(p["y"]) + PLAYER_R, float(p["y"]) + PLAYER_H - PLAYER_R, p["z"], PLAYER_R, HIT_R):
			b["on"] = false
			var hurt: Callable = c.get("hurt", Callable())
			if hurt.is_valid():
				hurt.call(b["src"], float(b["dmg"]) * ranged_mul)
			_special(b, nx, ny, nz, true)
			WeaponsEnv.fx("puff", [nx, ny, nz, 3, P["amber"], 0.1, 0.3, 2.5])
			WeaponsEnv.fx("puff", [nx, ny, nz, 2, P["ink"], 0.12, 0.35, 2.0])
			WeaponsEnv.boom("bolt_hit", [nx, ny, nz, -float(b["vx"]) / sp, -float(b["vy"]) / sp, -float(b["vz"]) / sp])
			_sfx("boltHit", nx, nz, 0.9)
			continue
		# world: ray along the step (no tunnelling), then a sphere test at the new spot (grazes)
		var ux: float = float(b["vx"]) / sp; var uy: float = float(b["vy"]) / sp; var uz: float = float(b["vz"]) / sp
		var step := sp * dt
		var h: Variant = WeaponsEnv.ray(Vector3(bx, by, bz), Vector3(ux, uy, uz), step + HIT_R)
		var hit := false
		var hx := 0.0; var hy := 0.0; var hz := 0.0; var nnx := 0.0; var nny := 1.0; var nnz := 0.0
		var hbox: Variant = null
		if h != null:
			var ht: float = WeaponsEnv.bf(h, "t", 0.0)
			hit = true; hx = bx + ux * ht; hy = by + uy * ht; hz = bz + uz * ht
			nnx = WeaponsEnv.bf(h, "nx", 0.0); nny = WeaponsEnv.bf(h, "ny", 1.0); nnz = WeaponsEnv.bf(h, "nz", 0.0)
			hbox = WeaponsEnv.bf(h, "box")
		else:
			for box in WeaponsEnv.query(nx - HIT_R, nz - HIT_R, nx + HIT_R, nz + HIT_R):
				if WeaponsEnv.bf(box, "noRay", false):   # movement-only zone bounds
					continue
				if sphere_box(nx, ny, nz, HIT_R, box):
					hit = true; hx = nx; hy = ny; hz = nz; nnx = -ux; nny = -uy; nnz = -uz; hbox = box
					break
		if hit:
			b["on"] = false
			WeaponsEnv.fx("impact", [hx, hy, hz, nnx, nny, nnz, false])
			WeaponsEnv.fx("puff", [hx + nnx * 0.05, hy + nny * 0.05, hz + nnz * 0.05, 2, P["amber"], 0.08, 0.22, 2.0])
			WeaponsEnv.boom("bolt_hit", [hx, hy, hz, nnx, nny, nnz])
			if hbox != null and str(WeaponsEnv.bf(hbox, "kind", "")) == "canister":
				WeaponsEnv.boom("hit_can", [hbox, float(b["dmg"]) * 2.0])   # robot fire sets canisters off too
			if hbox != null and WeaponsEnv.bf(hbox, "door") != null:
				WeaponsEnv.call_cls("Doors", "hit", [hbox, b["dmg"], hx, hy, hz, nnx, nny, nnz, "robot"])
			_special(b, hx + nnx * 0.1, hy + nny * 0.1, hz + nnz * 0.1, false)
			_sfx("boltHit", hx, hz, 0.45)
			continue
		b["x"] = nx; b["y"] = ny; b["z"] = nz
		hi = i
	_sync(dt, p, hi)


# instances: blast b lobe l -> b * LOBES + l; bolt i -> head BASE + 2i, trail +1
func _sync(dt: float, p: Dictionary, hi: int) -> void:
	var ZERO := Transform3D(Basis.from_scale(Vector3.ZERO), Vector3.ZERO)
	var any_blast := false
	var BASE := BLAST_CAP * LOBES
	var ex: float = p.get("x", 0.0); var ey: float = float(p.get("y", -100.55)) + 1.55; var ez: float = p.get("z", 0.0)
	var hot := InkLook.rgb(InkLook.PAL["paper"]); var amber := InkLook.rgb(InkLook.PAL["amber"]); var red := InkLook.rgb(InkLook.PAL["red"])
	for i in BLAST_CAP:
		var bl: Dictionary = blasts[i]
		var j0 := i * LOBES
		if bl["on"]:
			bl["t"] = float(bl["t"]) + dt
			if float(bl["t"]) >= BLAST_T:
				bl["on"] = false
		if not bl["on"]:
			for l in LOBES:
				mm.set_instance_transform(j0 + l, ZERO)
			continue
		any_blast = true
		var f: float = float(bl["t"]) / BLAST_T
		var g: float = 0.3 + 0.7 * sin(f / 0.22 * PI / 2.0) if f < 0.22 else 1.0 - (f - 0.22) / 0.78 * 0.9
		var lobe: PackedFloat32Array = bl["lobe"]
		var R: float = bl["R"]
		for l in LOBES:
			var L4 := l * 4
			var sc: float = R * lobe[L4 + 3] * g * ((1.0 - f * 0.35) if l > 0 else 1.0)
			var rise := R * 0.25 * f
			var lp := Vector3(float(bl["x"]) + lobe[L4] * R, float(bl["y"]) + lobe[L4 + 1] * R + rise + sc * 0.2, float(bl["z"]) + lobe[L4 + 2] * R)
			# a lobe around the eye would paint the whole screen flat: leave it out
			if lp.distance_squared_to(Vector3(ex, ey, ez)) < (sc + 0.35) * (sc + 0.35):
				mm.set_instance_transform(j0 + l, ZERO)
				continue
			mm.set_instance_transform(j0 + l, Transform3D(Basis.from_scale(Vector3(sc, sc * 0.9, sc)), lp))
			var fc := f * 1.4 if l > 0 else f   # outer lobes cool faster
			var col := hot if fc < 0.14 else (amber if fc < 0.55 else red)
			mm.set_instance_color(j0 + l, Color(col.x, col.y, col.z))
	for i in BOLT_CAP:
		var o := BASE + i * 2
		var bb: Dictionary = bolts[i]
		if not bb["on"]:
			if i <= bolt_count:
				mm.set_instance_transform(o, ZERO)
				mm.set_instance_transform(o + 1, ZERO)
			continue
		var sp: float = bb["sp"]
		var d := Vector3(bb["vx"], bb["vy"], bb["vz"]) / sp
		var q := Quaternion(Vector3(0, 0, 1), d) if absf(d.dot(Vector3(0, 0, 1))) < 0.999999 else (Quaternion.IDENTITY if d.z > 0.0 else Quaternion(Vector3(1, 0, 0), PI))
		var bas := Basis(q)
		# head: a hot ball, a touch long along its flight; bullets: a small slug and a long thin tracer; special rounds a
		# little fatter and in their colour
		var kind: String = bb["kind"]
		var KC: Variant = KIND.get(kind) if kind != "" else null
		var hr: float = (0.38 if kind == "bullet" else 0.6) * VIS_R if KC != null else VIS_R
		var pos := Vector3(bb["x"], bb["y"], bb["z"])
		mm.set_instance_transform(o, Transform3D(bas * Basis.from_scale(Vector3(hr, hr, hr * (2.2 if KC != null else 1.35))), pos))
		var hc := InkLook.rgb(KC[0] if KC != null else C_HEAD)
		mm.set_instance_color(o, Color(hc.x, hc.y, hc.z))
		# trail: stretched red streak behind it, grows out of the muzzle
		var L: float = minf(TRAIL * 1.6 if KC != null else TRAIL, float(bb["t"]) * sp) * 0.5
		var tr: float = hr * 0.45 if KC != null else VIS_R * 0.55
		mm.set_instance_transform(o + 1, Transform3D(bas * Basis.from_scale(Vector3(tr, tr, maxf(0.01, L))), pos - d * (L + 0.04)))
		var tc := InkLook.rgb(KC[1] if KC != null else InkLook.PAL["red"])
		mm.set_instance_color(o + 1, Color(tc.x, tc.y, tc.z))
	bolt_count = hi + 1
	mm.visible_instance_count = BASE + 2 * (hi + 1)
	mesh_inst.visible = any_blast or hi >= 0
