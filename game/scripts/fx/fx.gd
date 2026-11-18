class_name InkFX
extends RefCounted
## Port of Inkbolt src/game/fx.js (IB.FX): decal atlas + instanced decals (ring buffer), ink puff particles, scrap
## chunks, tracers, blob shadows, gems. All pooled at init; nothing is allocated in the hot loop.
## Static API with the snake_case names of the JS functions and the same argument order:
##   InkFX.init(scene)                      IB.FX.init (also Boom.init, as boom.js wraps it)
##   InkFX.update(dt, cam, player, magnet, on_collect)   every frame after the camera is placed (also Boom, numbers)
##   InkFX.decal / impact / puff / chunk / tracer / blob / drop_gem / vacuum_gems / count_gems / word / clear
##   InkFX.damage_number(x, y, z, amount, kind)          dmgnum.js
## Colours are 0xRRGGBB display values as in Inkbolt.

const PAL := InkLook.PAL
const DECAL_CAP := 256
const P_CAP := 320
const C_CAP := 96
const T_CAP := 64
const B_CAP := 96
const GEM_CAP := 240
## decal atlas cells (column, row), 4 x 4 cells of 128 px
const CELL_SPLAT := [Vector2(0, 0), Vector2(1, 0), Vector2(2, 0), Vector2(3, 0)]
const CELL_HOLE := [Vector2(0, 1), Vector2(1, 1)]
const CELL_PUFF := Vector2(2, 1)
const CELL_DISC := Vector2(3, 1)
const CELL_SCORCH := [Vector2(0, 2), Vector2(1, 2)]
## diamond blues: chips sky blue, shards a deeper sapphire, cores an icy near-white blue (bigger)
const GEMCOL := {"chip": 0x58C8FF, "shard": 0x3D7BFF, "core": 0xC6EEFF}
const GEMSCALE := {"chip": 1.0, "shard": 1.35, "core": 1.7}

class Part:
	var on := false
	var idx := 0
	var x := 0.0; var y := 0.0; var z := 0.0
	var vx := 0.0; var vy := 0.0; var vz := 0.0
	var t := 0.0; var life := 1.0; var s0 := 0.2; var s1 := 0.5; var rot := 0.0; var g := 0.0

class Chunk:
	var on := false
	var x := 0.0; var y := 0.0; var z := 0.0
	var vx := 0.0; var vy := 0.0; var vz := 0.0
	var rx := 0.0; var ry := 0.0; var rvx := 0.0; var rvy := 0.0
	var t := 0.0; var sx := 0.1; var sy := 0.1; var sz := 0.1

class Tracer:
	var on := false
	var t := 0.0
	var ax := 0.0; var ay := 0.0; var az := 0.0
	var bx := 0.0; var by := 0.0; var bz := 0.0

class Gem:
	var on := false
	var kind := "chip"
	var x := 0.0; var y := 0.0; var z := 0.0
	var vx := 0.0; var vy := 0.0; var vz := 0.0
	var bounced := false
	var t := 0.0
	var fly := false
	var zone := -1

static var ready := false
static var scene: Node
static var root: Node3D
static var particle_scale := 1.0        ## FX.particleScale: the quality tier scales every count
static var decal_limit := 0             ## FX.decalLimit (0 = the cap)
static var decals: FxAssets.Batch
static var parts: FxAssets.Batch
static var chunks: FxAssets.Batch
static var tracers: FxAssets.Batch
static var blobs: FxAssets.Batch
static var gem_mesh: FxAssets.Batch
static var decal_next := 0
static var decal_count := 0
static var pool: Array[Part] = []
static var c_pool: Array[Chunk] = []
static var t_pool: Array[Tracer] = []
static var gems: Array[Gem] = []
static var p_next := 0
static var c_next := 0
static var t_next := 0
static var blob_n := 0
static var prev_blob_n := 0
static var _decal_hi := -1
static var _zq := Vector3(0, 0, 1)


static func _c(hex: int) -> Vector3:
	return Vector3(((hex >> 16) & 255) / 255.0, ((hex >> 8) & 255) / 255.0, (hex & 255) / 255.0)


## FX.init(scene): build every pool under `scene_root` (the 3D scene of the level). Safe to call again after a
## scene change: the old nodes are dropped and rebuilt.
static func init(scene_root: Node) -> void:
	if ready and is_instance_valid(root) and root.get_parent() == scene_root:
		return
	shutdown()
	scene = scene_root
	root = Node3D.new()
	root.name = "InkFX"
	scene_root.add_child(root)
	var atlas := FxAssets.tex("fx_atlas")
	# decals
	decals = FxAssets.Batch.new(FxAssets.plane(1, 1), FxAssets.material("fx_atlas", {"u_map": atlas, "u_pull": 0.0003}), DECAL_CAP, root, "Decals")
	decal_next = 0
	decal_count = 0
	_decal_hi = -1
	# particles (billboards)
	parts = FxAssets.Batch.new(FxAssets.plane(1, 1), FxAssets.material("fx_atlas", {"u_map": atlas}), P_CAP, root, "Puffs")
	pool.clear()
	for i in P_CAP:
		pool.append(Part.new())
		parts.set_custom(i, CELL_PUFF.x, CELL_PUFF.y)
	if not (particle_scale > 0.0):
		particle_scale = 1.0
	# scrap chunks: the fps-common ink chunk (a crushed can), unlit ink
	chunks = FxAssets.Batch.new(FxAssets.glb_mesh("common", "InkChunk_1"), FxAssets.material("fx_flat", {"u_color": _c(PAL["ink"])}), C_CAP, root, "Chunks")
	c_pool.clear()
	for i in C_CAP:
		c_pool.append(Chunk.new())
	# tracers
	tracers = FxAssets.Batch.new(FxAssets.unit_box(), FxAssets.material("fx_flat", {"u_color": _c(0xFFF6D8)}), T_CAP, root, "Tracers")
	t_pool.clear()
	for i in T_CAP:
		t_pool.append(Tracer.new())
	t_next = 0
	# blob shadows
	blobs = FxAssets.Batch.new(FxAssets.plane(1, 1, Vector3.ZERO, true), FxAssets.material("fx_atlas_blend", {"u_map": atlas, "u_color": _c(PAL["ink"]), "u_opacity": 0.3, "u_pull": 0.0003}), B_CAP, root, "Blobs")
	for i in B_CAP:
		blobs.set_custom(i, CELL_DISC.x, CELL_DISC.y)
	blob_n = 0
	prev_blob_n = 0
	init_gems()
	ready = true
	Boom.init(scene_root)
	DmgNum.init(scene_root)


static func shutdown() -> void:
	if is_instance_valid(root):
		root.queue_free()
	root = null
	ready = false
	Boom.shutdown()
	DmgNum.shutdown()


## FX.clear()
static func clear() -> void:
	if not ready:
		return
	for i in DECAL_CAP:
		decals.zero(i)
	decals.flush(0)
	decal_next = 0
	decal_count = 0
	_decal_hi = -1
	for p in pool:
		p.on = false
	for c in c_pool:
		c.on = false
	for t in t_pool:
		t.on = false
	for g in gems:
		g.on = false
	for i in P_CAP:
		parts.zero(i)
	for i in C_CAP:
		chunks.zero(i)
	for i in T_CAP:
		tracers.zero(i)
	for i in GEM_CAP:
		gem_mesh.zero(i)
	Boom.clear()
	DmgNum.clear_numbers()


# ---------- decals ----------
## FX.decal(x, y, z, nx, ny, nz, kind, size)   kind: 'hole' | 'scorch' | anything else = splat
static func decal(x: float, y: float, z: float, nx: float, ny: float, nz: float, kind: String, size: float) -> void:
	if not ready:
		return
	var cap := decal_limit if decal_limit > 0 else DECAL_CAP
	var i := decal_next
	decal_next = (decal_next + 1) % cap
	var q := FxAssets.quat_unit_vectors(_zq, Vector3(nx, ny, nz))
	var q2 := Quaternion(_zq, FxRand.r() * PI * 2.0)
	q = q * q2
	decals.set_xform(i, (Basis(q) * Basis.from_scale(Vector3(size, size, size))), Vector3(x + nx * 0.01, y + ny * 0.01, z + nz * 0.01))
	var cell: Vector2
	if kind == "hole":
		cell = CELL_HOLE[int(FxRand.r() * 2.0)]
	elif kind == "scorch":
		cell = CELL_SCORCH[int(FxRand.r() * 2.0)]
	else:
		cell = CELL_SPLAT[int(FxRand.r() * 4.0)]
	decals.set_custom(i, cell.x, cell.y)
	# tactical look: the mark takes the light where it lands (an unlit splat would glow in a dark room)
	var lt: Variant = FxEnv.light_at(x + nx * 0.3, y + ny * 0.3, z + nz * 0.3) if InkLook.on else null
	if lt is Vector3:
		decals.set_color(i, (lt as Vector3).x, (lt as Vector3).y, (lt as Vector3).z)
	else:
		decals.set_color(i, 1.0, 1.0, 1.0)
	decal_count = mini(cap, decal_count + 1)
	if i > _decal_hi:
		_decal_hi = i
	decals.flush(_decal_hi + 1)


## FX.impact(x, y, z, nx, ny, nz, splat)
static func impact(x: float, y: float, z: float, nx: float, ny: float, nz: float, splat := false) -> void:
	decal(x, y, z, nx, ny, nz, "hole", 0.16 + FxRand.r() * 0.05)
	if splat:
		var sz: float = [0.45, 0.75, 1.1][int(FxRand.r() * 3.0)]
		decal(x, y, z, nx, ny, nz, "splat", sz)
	puff(x + nx * 0.05, y + ny * 0.05, z + nz * 0.05, 3, PAL["ink"], 0.12, 0.35, 1.5)


# ---------- particles ----------
## FX.puff(x, y, z, n, color, s0, s1, spd, grav). color < 0 = undefined (ink); 0 for s0 / s1 / spd takes the default.
static func puff(x: float, y: float, z: float, n: float, color := -1, s0 := 0.0, s1 := 0.0, spd := 0.0, grav := 0.0) -> void:
	if not ready:
		return
	var count := maxi(1, roundi(n * particle_scale))
	var col := _c(PAL["ink"] if color < 0 else color)
	for k in count:
		var p: Part = null
		for i in P_CAP:
			p_next = (p_next + 1) % P_CAP
			var c: Part = pool[p_next]
			if not c.on:
				p = c
				p.idx = p_next
				break
		if p == null:
			return
		p.on = true; p.x = x; p.y = y; p.z = z; p.t = 0.0; p.life = 0.3 + FxRand.r() * 0.25
		var a := FxRand.r() * PI * 2.0
		var e := (FxRand.r() - 0.3) * 1.6
		var sp := (spd if spd != 0.0 else 2.0) * (0.4 + FxRand.r() * 0.8)
		p.vx = cos(a) * sp; p.vz = sin(a) * sp; p.vy = e * sp; p.g = grav
		p.s0 = s0 if s0 != 0.0 else 0.15
		p.s1 = s1 if s1 != 0.0 else 0.4
		p.rot = FxRand.r() * 6.28
		parts.set_color(p.idx, col.x, col.y, col.z)


# ---------- chunks ----------
## FX.chunk(x, y, z, n, power)
static func chunk(x: float, y: float, z: float, n: int, power := 0.0) -> void:
	if not ready:
		return
	# fx.js declares the chunk's size as `var k` inside `for (var k = 0; k < n; k++)`: the size (0.6 .. 1.3) overwrites
	# the loop counter every pass, so for n >= 3 the loop only ends when the pool is full. Kept as it is: that is how
	# many chunks Inkbolt throws.
	var k := 0.0
	while k < n:
		var p: Chunk = null
		for i in C_CAP:
			c_next = (c_next + 1) % C_CAP
			var c: Chunk = c_pool[c_next]
			if not c.on:
				p = c
				break
		if p == null:
			return
		p.on = true; p.t = 0.0; p.x = x; p.y = y; p.z = z
		var a := FxRand.r() * PI * 2.0
		var sp := (power if power != 0.0 else 3.0) * (0.5 + FxRand.r())
		p.vx = cos(a) * sp; p.vz = sin(a) * sp; p.vy = 2.5 + FxRand.r() * 3.0
		p.rvx = (FxRand.r() - 0.5) * 14.0; p.rvy = (FxRand.r() - 0.5) * 14.0; p.rx = 0.0; p.ry = 0.0
		k = 0.6 + FxRand.r() * 0.7
		p.sx = k; p.sy = k * (0.7 + FxRand.r() * 0.6); p.sz = k
		k += 1.0


# ---------- tracers ----------
## FX.tracer(ax, ay, az, bx, by, bz): the plain two-frame tracer (the comic streak is Boom.tracer)
static func tracer(ax: float, ay: float, az: float, bx: float, by: float, bz: float) -> void:
	if not ready:
		return
	var p: Tracer = t_pool[t_next]
	t_next = (t_next + 1) % T_CAP
	p.on = true; p.t = 0.0; p.ax = ax; p.ay = ay; p.az = az; p.bx = bx; p.by = by; p.bz = bz


# ---------- blob shadows (rebuilt each frame) ----------
## FX.blob(x, y, z, r): call every frame, before InkFX.update
static func blob(x: float, y: float, z: float, r: float) -> void:
	if not ready or blob_n >= B_CAP:
		return
	blobs.set_axes(blob_n, r * 2.0, 0, 0, 0, 1, 0, 0, 0, r * 2.0, x, y + 0.015, z)
	blob_n += 1


# ---------- gems ----------
static func init_gems() -> void:
	# one gem mesh (fps-weapons PICKUP_Gem), three gem types by instance colour and scale (brief 4.6)
	# gems shine: their own toon material with a cool blue self-light, so the facets read bright diamond blue in any light
	var mat := InkLook.toon_material({"map": InkLook.palette("weapons"), "baked": InkLook.BAKED["weapons"], "look": "actor",
		"surf": InkLook.surf_texture("weapons"), "emissive": 0x1E4E7A})
	gem_mesh = FxAssets.Batch.new(FxAssets.glb_mesh("weapons", "PICKUP_Gem"), mat, GEM_CAP, root, "Gems")
	gems.clear()
	var c := _c(PAL["chip"])
	for i in GEM_CAP:
		gems.append(Gem.new())
		gem_mesh.set_color(i, c.x, c.y, c.z)


## FX.dropGem(kind, x, y, z, zone) (with Boom.gemBurst, as boom.js wraps it). Returns the gem or null.
static func drop_gem(kind: String, x: float, y: float, z: float, zone := -1) -> Gem:
	if not ready:
		return null
	for i in GEM_CAP:
		var g: Gem = gems[i]
		if g.on:
			continue
		g.on = true; g.kind = kind; g.x = x; g.y = y + 0.3; g.z = z; g.t = 0.0; g.fly = false; g.bounced = false; g.zone = zone
		var a := FxRand.r() * PI * 2.0
		var s := 1.0 + FxRand.r() * 1.5
		g.vx = cos(a) * s; g.vz = sin(a) * s; g.vy = 3.0 + FxRand.r() * 2.0
		var c := _c(GEMCOL[kind])
		gem_mesh.set_color(i, c.x, c.y, c.z)
		Boom.gem_burst(kind, x, y, z)
		return g
	return null


## FX.vacuumGems(zone): zone < -1 = every gem
static func vacuum_gems(zone := -2) -> void:
	for g in gems:
		if g.on and (zone == -2 or g.zone == zone):
			g.fly = true


static func count_gems() -> int:
	var n := 0
	for g in gems:
		if g.on:
			n += 1
	return n


## FX.word(text, x, y, z, size): comic words come from Boom's atlas
static func word(text: Variant, x: float, y: float, z: float, size := 0.0) -> void:
	Boom.word(text, x, y, z, size, true)


## dmgnum.js FX.damageNumber(x, y, z, amount, kind)   kind: 'hit' | 'core' | 'crit' | 'shock' | 'acid'
static func damage_number(x: float, y: float, z: float, amount: float, kind := "hit") -> void:
	DmgNum.damage_number(x, y, z, amount, kind)


## FX.update(dt, cam, player, magnet, onCollect). player: {x, y, z, alive} (FxEnv.player when empty);
## magnet: gem magnet radius; on_collect: func(kind: String). Also runs Boom.update and the damage numbers, as the
## wrapped FX.update of Inkbolt does.
static func update(dt: float, cam: Camera3D = null, player: Dictionary = {}, magnet := 0.0, on_collect := Callable()) -> void:
	if not ready or not is_instance_valid(root):
		return
	if cam == null:
		cam = FxEnv.cam()
	if cam == null:
		return
	if player.is_empty():
		player = FxEnv.player
	var cb := cam.global_transform.basis
	var i := 0
	# particles
	var hi := -1
	for p in pool:
		if p.on:
			p.t += dt
			if p.t >= p.life:
				p.on = false
				parts.zero(i)
			else:
				hi = i
				p.vy -= p.g * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt
				p.vx *= 0.92; p.vy *= 0.92; p.vz *= 0.92
				var k := p.t / p.life
				var s := p.s0 + (p.s1 - p.s0) * sqrt(k)
				if k > 0.7:
					s *= 1.0 - (k - 0.7) / 0.3
				var cr := cos(p.rot) * s
				var sr := sin(p.rot) * s
				# cam.quaternion * rotZ(rot), scaled
				parts.set_axes(i, cb.x.x * cr + cb.y.x * sr, cb.x.y * cr + cb.y.y * sr, cb.x.z * cr + cb.y.z * sr,
					cb.y.x * cr - cb.x.x * sr, cb.y.y * cr - cb.x.y * sr, cb.y.z * cr - cb.x.z * sr,
					cb.z.x * s, cb.z.y * s, cb.z.z * s, p.x, p.y, p.z)
		i += 1
	parts.flush(hi + 1)
	# chunks
	hi = -1
	i = 0
	for p in c_pool:
		if p.on:
			p.t += dt
			if p.t > 1.4:
				p.on = false
				chunks.zero(i)
			else:
				hi = i
				p.vy -= 18.0 * dt; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt
				if p.y < 0.08:
					p.y = 0.08; p.vy = -p.vy * 0.3; p.vx *= 0.6; p.vz *= 0.6; p.rvx *= 0.5; p.rvy *= 0.5
				p.rx += p.rvx * dt; p.ry += p.rvy * dt
				var sc := 1.0 - (p.t - 1.0) / 0.4 if p.t > 1.0 else 1.0
				var b := Basis(Vector3(1, 0, 0), p.rx) * Basis(Vector3(0, 1, 0), p.ry)
				b = (b * Basis.from_scale(Vector3(p.sx * sc, p.sy * sc, p.sz * sc)))
				chunks.set_xform(i, b, Vector3(p.x, p.y - ((p.t - 1.0) * 0.3 if p.t > 1.0 else 0.0), p.z))
		i += 1
	chunks.flush(hi + 1)
	# tracers (2 frames long)
	hi = -1
	i = 0
	for p in t_pool:
		if p.on:
			p.t += dt
			if p.t > 0.05:
				p.on = false
				tracers.zero(i)
			else:
				var dx := p.bx - p.ax
				var dy := p.by - p.ay
				var dz := p.bz - p.az
				var L := sqrt(dx * dx + dy * dy + dz * dz)
				if L > 1.0e-6:
					hi = i
					var seg := minf(L, 6.0)
					var f0 := minf(1.0, (p.t / 0.05) * 0.85)
					var cx := p.ax + dx * f0 + dx / L * seg / 2.0
					var cy := p.ay + dy * f0 + dy / L * seg / 2.0
					var cz := p.az + dz * f0 + dz / L * seg / 2.0
					var q := FxAssets.quat_unit_vectors(_zq, Vector3(dx / L, dy / L, dz / L))
					tracers.set_xform(i, Basis(q) * Basis.from_scale(Vector3(0.025, 0.025, minf(seg, L * (1.0 - f0)))), Vector3(cx, cy, cz))
				else:
					tracers.zero(i)
		i += 1
	tracers.flush(hi + 1)
	# gems
	var t0 := FxEnv.now()
	var g_hi := -1
	var alive: bool = not player.is_empty() and bool(player.get("alive", true))
	var px: float = player.get("x", 0.0)
	var py: float = player.get("y", 0.0)
	var pz: float = player.get("z", 0.0)
	for gi in GEM_CAP:
		var g: Gem = gems[gi]
		if not g.on:
			continue
		g_hi = gi
		g.t += dt
		var dxp := px - g.x
		var dyp := (py + 0.9) - g.y
		var dzp := pz - g.z
		var d := sqrt(dxp * dxp + dyp * dyp + dzp * dzp)
		if alive and (g.fly or (d < magnet and g.t > 0.35)):
			g.fly = true
			var sp := 14.0 * dt
			if d <= sp + 0.35:
				g.on = false
				gem_mesh.zero(gi)
				if on_collect.is_valid():
					on_collect.call(g.kind)
				continue
			g.x += dxp / d * sp; g.y += dyp / d * sp; g.z += dzp / d * sp
		else:
			g.vy -= 18.0 * dt; g.x += g.vx * dt; g.y += g.vy * dt; g.z += g.vz * dt
			var rest := 0.3 + FxEnv.floor_y(g.x, g.z, g.y)   # rest on a deck / stair top
			if g.y < rest:
				g.y = rest
				if not g.bounced:
					g.vy = absf(g.vy) * 0.35; g.bounced = true; g.vx *= 0.5; g.vz *= 0.5
				else:
					g.vy = 0.0; g.vx = 0.0; g.vz = 0.0
		var gs: float = GEMSCALE[g.kind]
		var sc2 := gs * minf(1.0, g.t * 6.0)
		var gb: Basis = (Basis(Vector3(0, 1, 0), t0 * 2.4 + gi) * Basis.from_scale(Vector3(sc2, sc2, sc2)))
		gem_mesh.set_xform(gi, gb, Vector3(g.x, g.y + (sin(t0 * 3.0 + gi) * 0.06 if g.vy == 0.0 and not g.fly else 0.0), g.z))
		if not g.fly:
			blob(g.x, 0.0, g.z, 0.18 * gs)
		# a twinkle now and then: a tiny white glint off a facet
		if not g.fly and FxRand.r() < dt * 0.9:
			var tx := g.x + (FxRand.r() - 0.5) * 0.2
			var tz := g.z + (FxRand.r() - 0.5) * 0.2
			puff(tx, g.y + 0.12 * gs, tz, 1, 0xFFFFFF, 0.05, 0.13, 0.2)
	gem_mesh.flush(g_hi + 1)
	# finish blob batch
	for bi in range(blob_n, prev_blob_n):
		blobs.zero(bi)
	blobs.flush(maxi(blob_n, prev_blob_n))
	prev_blob_n = blob_n
	blob_n = 0
	Boom.update(dt, cam, player)
	DmgNum.update_numbers(dt, cam)
