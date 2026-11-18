class_name Drops
extends RefCounted
## Port of the visuals of Inkbolt src/game/drops.js (IB.Drops): world loot drops. A drop pod (fps-gear LOOT_Capsule)
## with a rarity-coloured light ring, ground rings and a beam of light, the item model turning above it. The beam is a
## soft column of light with wisps flowing up it, a glowing floor disc and motes drifting up; it grows taller, wider
## and brighter with the rarity (Legendary: orange, tallest).
##   Drops.init(scene)             build the pool (LOOT.maxWorld slots; more are added when the floor is full)
##   Drops.spawn(item, x, z, y)    place a drop. item: the loot item ({type, rarity, name, ...}, InkLoot.make_item)
##   Drops.update(dt, t, player)   animation + the pickup test; t = the game clock
##   Drops.peek_target(player)     the drop whose card shows: {item, uid, wx, wy, wz} or null
##   Drops.on_kill(r, ctx)         roll the drop of a player kill (InkLoot.roll_drop) and spawn it
## LOGIC HOOKS (the bag / HUD side belongs to the game loop):
##   Drops.collect_hook = func(drop: Drops.Drop) -> bool    put drop.it in the bag; true = taken (the drop goes, with
##                                                          the pickup puff and the 'loot' sound)
##   Drops.free_spot_hook = func(x, z) -> Vector2           nudge a drop out of a box (drops.js freeSpot)

const ITEM_MESH := {"shield": "GEAR_ShieldCell", "grip": "GEAR_Grip", "scope": "GEAR_Scope", "acid": "GEAR_Acid", "shock": "GEAR_Shock", "blast": "GEAR_Blast", "void": "GEAR_Void", "mag": "GEAR_Mag", "armor": "GEAR_Vest"}
## beam per rarity: [brightness, height, width, motes]: the rarer, the taller, fuller and brighter
const BEAM := {"common": [0.55, 0.78, 0.9, 4], "rare": [0.72, 1.0, 1.0, 6], "epic": [0.86, 1.2, 1.1, 8], "legendary": [1.0, 1.45, 1.25, 10]}
const BEAM_H := 3.1
const MOTES := 10
const PEEK_R := 6.0
const CLOSE_R := 1.6
const NO_ARMOUR := {"crawler": 1, "bomber": 1}

class Drop:
	var on := false
	var dropped := false
	var grp: Node3D
	var fx: Node3D
	var glow: ShaderMaterial
	var halo: MeshInstance3D
	var halo_mat: ShaderMaterial
	var beam: MeshInstance3D
	var beam_mat: ShaderMaterial
	var disc: MeshInstance3D
	var disc_mat: ShaderMaterial
	var ring: MeshInstance3D
	var ring_mat: ShaderMaterial
	var wave: MeshInstance3D
	var wave_mat: ShaderMaterial
	var motes: MultiMeshInstance3D
	var motes_mat: ShaderMaterial
	var seed: Array = []
	var spin: Node3D
	var item: MeshInstance3D
	var glass: MeshInstance3D
	var it: Variant = null
	var x := 0.0; var y := 0.0; var z := 0.0
	var t := 0.0; var born := 0.0; var full_t := 0.0
	var uid := 0
	var bright := 1.0
	var nm := MOTES

static var pool: Array[Drop] = []
static var ready := false
static var uid := 0
static var scene: Node
static var root: Node3D
static var collect_hook := Callable()
static var free_spot_hook := Callable()
static var _geo := {}
static var _tex := {}


static func _loot(key: String, def: Variant) -> Variant:
	var t: Dictionary = InkLoot.T()
	return t.get(key, def)


static func _rarity_color(rarity: String) -> String:
	var r: Variant = (InkLoot.T()["rarityById"] as Dictionary).get(rarity)
	return str(r["color"]) if r != null else "#E4DFD3"


## D.init(scene)
static func init(scene_root: Node) -> void:
	if ready and is_instance_valid(root) and root.get_parent() == scene_root:
		return
	if is_instance_valid(root):
		root.queue_free()
	pool.clear()
	scene = scene_root
	root = Node3D.new()
	root.name = "Drops"
	scene_root.add_child(root)
	# gear models are drawn enlarged on a pod (and on armory shelves): cap their ink outline, so a drop across the
	# zone keeps its real size instead of swelling into a black blob
	InkLook.family_material("gear").set_shader_parameter("u_out_max", 0.0225)
	_tex = {"wisp": FxAssets.tex("drop_wisp"), "fade": FxAssets.tex("drop_fade"), "disc": FxAssets.tex("drop_disc"), "shaft": FxAssets.tex("wd_shaft"), "spark": FxAssets.tex("wd_spark")}
	_geo = {
		"halo": FxAssets.plane(0.8, BEAM_H, Vector3(0, BEAM_H / 2.0 + 0.2, 0)),
		"core": FxAssets.cylinder_open(0.1, 0.19, BEAM_H * 0.86, 14, Vector3(0, BEAM_H * 0.43 + 0.2, 0)),
		"ring": FxAssets.ring(0.42, 0.56, 6, PI / 6.0),
		"wave": FxAssets.ring(0.6, 0.66, 32),
		"disc": FxAssets.plane(2.1, 2.1, Vector3.ZERO, true),
		"quad": FxAssets.plane(1, 1),
	}
	for i in int(_loot("maxWorld", 40)):
		add_slot()
	ready = true


static func _glow(params: Dictionary, order: int) -> ShaderMaterial:
	return FxAssets.material("fx_glow", params, false, order)


static func _mi(mesh: Mesh, mat: Material, parent: Node) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(m)
	return m


static func add_slot() -> Drop:
	var d := Drop.new()
	d.grp = Node3D.new()
	d.grp.visible = false
	root.add_child(d.grp)
	var gear_mat := InkLook.family_material("gear")
	_mi(FxAssets.glb_mesh("gear", "LOOT_Capsule"), gear_mat, d.grp)
	d.glow = FxAssets.material("fx_flat", {"u_color": Vector3.ONE})
	_mi(FxAssets.glb_mesh("gear", "LOOT_Glow"), d.glow, d.grp)
	d.fx = Node3D.new()
	d.grp.add_child(d.fx)
	d.halo_mat = _glow({"u_map": _tex["shaft"], "u_has_map": true, "u_opacity": 0.5}, 3)
	d.halo = _mi(_geo["halo"], d.halo_mat, d.fx)
	d.beam_mat = _glow({"u_map": _tex["wisp"], "u_has_map": true, "u_alpha_map": _tex["fade"], "u_has_alpha_map": true, "u_opacity": 0.8, "u_uv_xform": Vector4(2, 1.6, 0, 0)}, 4)
	d.beam = _mi(_geo["core"], d.beam_mat, d.fx)
	d.disc_mat = _glow({"u_map": _tex["disc"], "u_has_map": true, "u_opacity": 0.5}, 2)
	d.disc = _mi(_geo["disc"], d.disc_mat, d.fx)
	d.disc.position.y = 0.03
	# the pod's light ring: a plain transparent MeshBasicMaterial (takes the scene fog)
	d.ring_mat = FxAssets.material("fx_glow", {"u_opacity": 0.9}, true, 2)
	d.ring = _mi(_geo["ring"], d.ring_mat, d.grp)
	d.ring.position.y = 0.025
	d.wave_mat = _glow({"u_opacity": 0.5}, 2)
	d.wave = _mi(_geo["wave"], d.wave_mat, d.fx)
	d.wave.position.y = 0.03
	for k in MOTES:
		d.seed.append([randf() * PI * 2.0, 0.12 + randf() * 0.3, randf(), 0.6 + randf() * 0.7])
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = _geo["quad"]
	mm.instance_count = MOTES
	mm.custom_aabb = FxAssets.HUGE
	d.motes_mat = FxAssets.material("fx_points", {"u_map": _tex["spark"], "u_size": 0.13, "u_opacity": 0.9}, false, 5)
	d.motes = MultiMeshInstance3D.new()
	d.motes.multimesh = mm
	d.motes.material_override = d.motes_mat
	d.motes.custom_aabb = FxAssets.HUGE
	d.motes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	d.fx.add_child(d.motes)
	d.spin = Node3D.new()
	d.spin.position.y = 0.62
	d.grp.add_child(d.spin)
	d.item = _mi(FxAssets.glb_mesh("gear", "GEAR_Grip"), gear_mat, d.spin)
	var gg: Variant = FxAssets.tables().get("gearGlow")
	var glass_col: int = int(gg["color"]) if gg != null else 0x7BE34A
	d.glass = _mi(FxAssets.glb_mesh("gear", "GEAR_Acid_Glow"), FxAssets.material("fx_flat", {"u_color": InkLook.rgb(glass_col)}), d.item)
	d.glass.visible = false
	pool.append(d)
	return d


static func clear() -> void:
	for d in pool:
		d.on = false
		d.grp.visible = false
		d.it = null


static func list() -> Array:
	var out: Array = []
	for d in pool:
		if d.on:
			out.append({"x": d.x, "z": d.z, "type": d.it["type"], "rarity": d.it["rarity"], "name": d.it.get("name", "")})
	return out


static func radar() -> Array:
	var out: Array = []
	for d in pool:
		if d.on:
			out.append({"x": d.x, "z": d.z, "kind": "loot", "color": _rarity_color(str(d.it["rarity"]))})
	return out


## D.spawn(item, x, z, y). y (optional, NAN = none): a height hint (the robot that dropped it, the player): the pod
## lands on the floor or deck under it
static func spawn(item: Variant, x: float, z: float, y := NAN) -> Drop:
	if not ready or item == null:
		return null
	var d: Drop = null
	for q in pool:
		if not q.on:
			d = q
			break
	# pool full: one more slot. Loot on the ground is never removed; it stays until the player takes it or leaves
	if d == null:
		d = add_slot()
	var pos := Vector2(x, z)
	if free_spot_hook.is_valid():
		pos = free_spot_hook.call(x, z)
	uid += 1
	d.on = true; d.dropped = false; d.it = item; d.x = pos.x; d.z = pos.y; d.t = 0.0; d.born = FxEnv.now() * 1000.0; d.full_t = 0.0; d.uid = uid
	d.y = maxf(0.0, FxEnv.floor_y(d.x, d.z, y + 0.6)) if not is_nan(y) else 0.0
	var rarity: String = str(item["rarity"])
	var rc := _rarity_color(rarity)
	var col := InkLook.rgb(rc)
	var hot := col.lerp(Vector3.ONE, 0.4)
	d.glow.set_shader_parameter("u_color", col)
	for m: ShaderMaterial in [d.ring_mat, d.halo_mat, d.disc_mat, d.wave_mat]:
		m.set_shader_parameter("u_color", col)
	d.beam_mat.set_shader_parameter("u_color", hot)
	d.motes_mat.set_shader_parameter("u_color", hot)
	var bs: Array = BEAM.get(rarity, BEAM["common"])
	d.bright = bs[0]; d.nm = int(bs[3])
	d.fx.scale = Vector3(bs[2], bs[1], bs[2])
	var type: String = str(item["type"])
	var node := InkLoot.model_of(item)
	var mesh: Mesh = FxAssets.glb_mesh("gear", node) if node != "" and FxAssets.has_mesh("gear", node) else FxAssets.glb_mesh("gear", ITEM_MESH[type])
	d.item.mesh = mesh
	var bb := mesh.get_aabb()
	var c := bb.get_center()
	var k := 2.6 if (type == "shield" or type == "armor") else (2.8 if type == "mag" else 2.4)
	d.item.scale = Vector3(k, k, k)
	d.item.position = Vector3(-c.x * k, -c.y * k, -c.z * k)
	d.item.rotation = Vector3.ZERO
	# long attachments lie along the turn axis a bit tilted so their side profile reads
	var tilt := type == "scope" or type == "acid"
	d.spin.rotation = Vector3(0.35 if tilt else 0.0, 0.0, 0.25 if tilt else 0.0)
	d.glass.visible = type == "acid"
	d.grp.position = Vector3(d.x, d.y, d.z)
	d.grp.scale = Vector3(0.01, 0.01, 0.01)
	d.grp.visible = true
	InkFX.puff(d.x, d.y + 0.4, d.z, 8, InkLook.PAL["paper"] if rc == "#E4DFD3" else rc.trim_prefix("#").hex_to_int(), 0.15, 0.5, 3.0)
	InkFX.puff(d.x, d.y + 0.2, d.z, 4, InkLook.PAL["ink"], 0.2, 0.5, 2.0)
	Sfx.at("lootDrop", Vector3(d.x, 0, d.z))
	return d


## D.onKill(r): roll the 5 % drop of a player kill. ctx: {level, cleared} (G.plan.level, G.slot.highest).
## Grey crawlers and exploding bombers never drop armour; every other robot can, at double the armour rate.
static func on_kill(r: Variant, ctx: Dictionary) -> Drop:
	if not ready:
		return null
	var rng := InkRng.mulberry32(randi())
	var c := {"level": ctx.get("level", 1), "cleared": ctx.get("cleared", 0)}
	var type := str(FxEnv.g(r, "type", ""))
	var armour := not NO_ARMOUR.has(type)
	if not armour:
		c["exclude"] = ["armor"]
	var rx: float = FxEnv.g(r, "x"); var ry: float = FxEnv.g(r, "y"); var rz: float = FxEnv.g(r, "z")
	var item: Variant = InkLoot.roll_drop(rng, c)
	var out: Drop = spawn(item, rx, rz, ry) if item != null else null
	if armour:   # the armour vest's share of the drop table, rolled once more: double the armour rate
		var tot := 0.0
		var w := 0.0
		for t: Variant in InkLoot.allowed_types(c):
			tot += float(t.get("weight", 0.0))
			if str(t.get("id", "")) == "armor":
				w = float(t.get("weight", 0.0))
		if tot > 0.0 and randf() < float(_loot("dropChance", 0.05)) * (w / tot):
			var lv: float = float(c["level"])
			spawn(InkLoot.make_item("armor", InkLoot.roll_rarity(rng, lv), lv, rng), rx, rz, ry)
	return out


## drops.js collect(d, G): the bag side is collect_hook; the drop's own exit is here
static func collect(d: Drop) -> bool:
	if not collect_hook.is_valid():
		return false
	if not bool(collect_hook.call(d)):
		return false
	Sfx.play("loot")
	var col := _rarity_color(str(d.it["rarity"])).trim_prefix("#").hex_to_int()
	InkFX.puff(d.x, d.y + 0.7, d.z, 10, col, 0.12, 0.4, 3.5)
	d.on = false
	d.grp.visible = false
	return true


## D.update(dt, t, G). player: {x, y, z, alive} (FxEnv.player when empty)
static func update(dt: float, t: float, player: Dictionary = {}) -> void:
	if not ready or not is_instance_valid(root):
		return
	if player.is_empty():
		player = FxEnv.player
	var R: float = float(_loot("pickupRadius", 1.25))
	var arm: float = float(_loot("armTime", 0.6))
	var cam := FxEnv.cam()
	var i := 0
	for d in pool:
		if not d.on:
			i += 1
			continue
		d.t += dt; d.full_t -= dt
		var k := d.t / 0.18 * 1.15 if d.t < 0.18 else (1.15 - (d.t - 0.18) / 0.12 * 0.15 if d.t < 0.3 else 1.0)
		var gs := maxf(0.01, k)
		d.grp.scale = Vector3(gs, gs, gs)
		d.spin.rotation.y = t * 1.6 + i
		d.spin.position.y = 0.66 + sin(t * 2.6 + i) * 0.05
		var pulse := 0.5 + 0.5 * sin(t * 4.0 + i)
		var br := 0.5 + 0.5 * sin(t * 2.2 + i * 1.3)
		var B := d.bright
		var rs := 1.0 + pulse * 0.08
		d.ring.scale = Vector3(rs, rs, rs)
		d.ring_mat.set_shader_parameter("u_opacity", 0.55 + pulse * 0.4)
		# the light flows: wisps climb the beam and drift round it, the halo and the floor glow breathe slowly
		d.beam_mat.set_shader_parameter("u_uv_xform", Vector4(2.0, 1.6, fmod(t * 0.07 + i * 0.4, 1.0), fmod(-(t * 0.34 + i * 0.21), 1.0)))
		d.beam.rotation.y = -t * 0.3 + i
		if cam != null:
			var cp := cam.global_position
			d.halo.rotation.y = atan2(cp.x - d.x, cp.z - d.z)
		d.beam_mat.set_shader_parameter("u_opacity", B * (0.6 + 0.25 * br))
		d.halo_mat.set_shader_parameter("u_opacity", B * (0.42 + 0.14 * br))
		d.disc_mat.set_shader_parameter("u_opacity", B * (0.4 + 0.18 * br))
		var dsc := 0.92 + 0.1 * br
		d.disc.scale = Vector3(dsc, dsc, dsc)
		var wv := fmod(t * 0.5 + i * 0.29, 1.0)
		var ws := 0.85 + wv * 1.2
		d.wave.scale = Vector3(ws, ws, ws)
		d.wave_mat.set_shader_parameter("u_opacity", B * 0.55 * (1.0 - wv) * (1.0 - wv))
		var mm := d.motes.multimesh
		var top := BEAM_H * 0.85
		for n in MOTES:
			if n >= d.nm:   # fewer motes on the plainer rarities
				mm.set_instance_transform(n, Transform3D(Basis.IDENTITY, Vector3(0, -50, 0)))
				continue
			var sd: Array = d.seed[n]
			var ph := fmod(float(sd[2]) + t * 0.2 * float(sd[3]), 1.0)
			var ang := float(sd[0]) + t * (0.6 + float(sd[3]) * 0.6)
			var rr := float(sd[1]) * (1.0 - ph * 0.5)
			mm.set_instance_transform(n, Transform3D(Basis.IDENTITY, Vector3(cos(ang) * rr, 0.25 + ph * top, sin(ang) * rr)))
		InkFX.blob(d.x, d.y, d.z, 0.42)
		if player.is_empty():
			i += 1
			continue
		var near := Vector2(float(player.get("x", 0.0)) - d.x, float(player.get("z", 0.0)) - d.z).length() < R
		if d.dropped:
			if not near:
				d.dropped = false   # dropped by the player: taken again only after stepping away
		elif bool(player.get("alive", true)) and d.t > arm and absf(float(player.get("y", 0.0)) - d.y) < 1.2 and near:
			collect(d)
		i += 1


## D.peekTarget(G): the drop whose item card shows: the nearest one you look at within PEEK_R (or stand next to)
static func peek_target(player: Dictionary = {}) -> Variant:
	if not ready:
		return null
	if player.is_empty():
		player = FxEnv.player
	if player.is_empty() or not player.get("alive", true):
		return null
	var best: Drop = null
	var bs := 0.0
	var px: float = player.get("x", 0.0); var py: float = player.get("y", 0.0); var pz: float = player.get("z", 0.0)
	var yaw: float = player.get("yaw", 0.0)
	for d in pool:
		if not d.on or d.t < 0.3:
			continue
		var dx := d.x - px
		var dz := d.z - pz
		var dist := Vector2(dx, dz).length()
		if dist > PEEK_R or absf(py - d.y) > 2.5:
			continue
		var face := (-sin(yaw) * dx - cos(yaw) * dz) / dist if dist > 0.01 else 1.0
		if dist > CLOSE_R and face < 0.86:
			continue
		var sc := (2.0 if dist <= CLOSE_R else face) - dist * 0.05
		if sc > bs:
			bs = sc; best = d
	if best == null:
		return null
	return {"item": best.it, "uid": "drop%d" % best.uid, "wx": best.x, "wy": best.y + 1.35, "wz": best.z, "drop": best}
