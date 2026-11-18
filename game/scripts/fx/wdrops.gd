class_name WeaponDrops
extends RefCounted
## Port of the visuals of Inkbolt src/game/wdrops.js (IB.WeaponDrops): guns of a quality tier (gray, green, blue,
## purple, orange) and melee weapons lying in the level. The loot glow is one designed effect per tier, taller, wider
## and brighter than any gear beam; every gun on the floor is drawn by three shared batches (three draw calls in all):
##   beam    one camera-facing card per drop (shaders/fx/fx_wd_beam): a soft shaft, brightest at the foot
##   floor   one flat card per drop (fx_wd_floor): a pool of light and inked rings, one / two / three by tier, a ripple
##   motes   slow sparks rising round the beam (fx_wd_mote): Rare 4, Epic 7, Legendary 10
## plus a gentle rim of the tier colour on the turning gun. One envelope per drop drives all of it (life, breath,
## distance fade).
##   WeaponDrops.init(scene) / clear() / update(dt, t, player) / radar()
##   WeaponDrops.spawn(id, tier, x, z, melee, y, level, roll)   lay a gun (or melee weapon) on the floor
##   WeaponDrops.lay_down({id, tier, level, roll}, x, z, y)
##   WeaponDrops.use_target(player)    the drop E would take: {d, color, gun: {...}} or null
##   WeaponDrops.take(d)               the drop goes (glow and gun ease out); the arsenal side is take_hook
## LOGIC HOOKS (arsenal / HUD belong to the game loop): take_hook = func(d: WeaponDrops.WDrop) -> void.
## The drop rolls of wdrops.js (roll, rollLauncher, melee, acquire, dropGun) are game rules and are not in this file.

const TIERS := [
	{"id": "gray", "name": "Standard", "color": "#C9C6BE", "dmg": 1.00, "gems": 15, "rank": 0},
	{"id": "green", "name": "Tuned", "color": "#6BE05A", "dmg": 1.07, "gems": 30, "rank": 1},
	{"id": "blue", "name": "Rare", "color": "#4A9BFF", "dmg": 1.14, "gems": 60, "rank": 2},
	{"id": "purple", "name": "Epic", "color": "#B77BFF", "dmg": 1.22, "gems": 110, "rank": 3},
	{"id": "orange", "name": "Legendary", "color": "#FF9A2E", "dmg": 1.32, "gems": 200, "rank": 4},
]
const CAP := 40
const USE_R := 2.4      # E reach (looking at it)
const CLOSE_R := 1.2    # reach whatever you look at
const PEEK_R := 7.0     # card distance
const BEAM_H := 7.5
## per rank (gray .. orange; melee weapons rank 0): beam height (m) and motes
const LOOKS := [{"h": 5.4, "motes": 0}, {"h": 5.9, "motes": 0}, {"h": 6.4, "motes": 4}, {"h": 6.9, "motes": 7}, {"h": 7.5, "motes": 10}]
const SPAWN_T := 0.5
const OUT_T := 0.4
const MOTES := 10
const MELEE_COL := "#FFC23A"
const OUT_MAX := 0.006   # ink outline cap for the turning gun (it is drawn 1.7x)

class WDrop:
	var on := false
	var out := -1.0
	var grp: Node3D
	var spin: Node3D
	var seed: Array = []
	var rim: ShaderMaterial
	var phase := 0.0
	var mesh: Node3D
	var id := ""
	var tier := "gray"
	var melee := false
	var x := 0.0; var z := 0.0; var y := 0.0; var t := 0.0; var gt := 0.0; var life := 0.0
	var level := 1
	var roll: Variant = null
	var col := Vector3.ONE
	var rank := 0
	var beam_h := 7.5

static var list: Array[WDrop] = []
static var ready := false
static var scene: Node
static var root: Node3D
static var beam: FxAssets.Batch
static var floor_b: FxAssets.Batch
static var motes: FxAssets.Batch
static var take_hook := Callable()
static var _template: Node3D
static var _beam_mat: ShaderMaterial
static var _floor_mat: ShaderMaterial
static var _mote_mat: ShaderMaterial
static var _melee_mat: ShaderMaterial
static var _cap := 0


static func tier(id: Variant) -> Dictionary:
	for t: Dictionary in TIERS:
		if t["id"] == id:
			return t
	return TIERS[0]


## WD.init(scene)
static func init(scene_root: Node) -> void:
	if ready and is_instance_valid(root) and root.get_parent() == scene_root:
		return
	if is_instance_valid(root):
		root.queue_free()
	list.clear()
	scene = scene_root
	root = Node3D.new()
	root.name = "WeaponDrops"
	scene_root.add_child(root)
	_template = (load(FxAssets.MODEL_DIR + "fps-weapons.glb") as PackedScene).instantiate()
	_template.visible = false
	_template.process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(_template)
	_melee_mat = null
	for i in CAP:
		add_slot()
	_build_batches(CAP)
	ready = true


static func add_slot() -> WDrop:
	var d := WDrop.new()
	d.grp = Node3D.new()
	d.grp.visible = false
	root.add_child(d.grp)
	d.spin = Node3D.new()
	d.spin.position.y = 0.95
	d.grp.add_child(d.spin)
	for k in MOTES:
		d.seed.append([randf() * PI * 2.0, 0.2 + randf() * 0.45, (k + randf() * 0.8) / MOTES, 0.6 + randf() * 0.8])
	d.phase = randf()
	list.append(d)
	return d


# the batches, sized for `cap` drops (regrown when more lie about)
static func _build_batches(cap: int) -> void:
	for b: FxAssets.Batch in [beam, floor_b, motes]:
		if b != null and is_instance_valid(b.node):
			b.node.queue_free()
	_cap = cap
	if _beam_mat == null:
		_beam_mat = FxAssets.material("fx_wd_beam", {"u_t": 0.0}, false, 3)
		_floor_mat = FxAssets.material("fx_wd_floor", {"u_t": 0.0}, false, 2)
		_mote_mat = FxAssets.material("fx_wd_mote", {"u_t": 0.0, "u_size": 0.15}, false, 4)
	# fixed order after the world: floor glow, then beams, then motes; never culled
	floor_b = FxAssets.Batch.new(FxAssets.plane(2, 2, Vector3.ZERO, true), _floor_mat, cap, root, "WdFloor")
	beam = FxAssets.Batch.new(FxAssets.plane(1, 1, Vector3(0, 0.5, 0)), _beam_mat, cap, root, "WdBeam")
	motes = FxAssets.Batch.new(FxAssets.plane(1, 1), _mote_mat, cap * MOTES, root, "WdMotes")


static func clear() -> void:
	for d in list:
		d.on = false
		d.out = -1.0
		d.grp.visible = false


# the beam is cut down under a ceiling or deck above the drop: its fall to nothing ends 0.4 m past it
static func _beam_height(x: float, floor: float, z: float, h: float) -> float:
	var hit: Variant = FxEnv.ray(x, floor + 1.2, z, 0, 1, 0, h)
	return maxf(1.6, minf(h, 1.2 + float(FxEnv.g(hit, "t")) + 0.4)) if hit != null else h


# the gun as Inkbolt's G.gunGeo(id, tier) draws it: the gun, its rarity layers and the magazine on the MAG socket
static func _gun_model(id: String, tier_id: String, melee: bool, d: WDrop) -> Node3D:
	var key := "WPN_" + id.to_upper()
	var src := _template.find_child(key, true, false) as Node3D
	if src == null:
		return null
	var holder := Node3D.new()
	var gun := src.duplicate() as Node3D
	gun.transform = Transform3D.IDENTITY
	gun.visible = true
	holder.add_child(gun)
	if melee:
		if _melee_mat == null:
			_melee_mat = InkLook.actor_material("weapons", {"uni": "world", "out_max": OUT_MAX})
		for c in gun.get_children():
			if c is MeshInstance3D:
				(c as MeshInstance3D).visible = false
		if gun is MeshInstance3D:
			(gun as MeshInstance3D).material_override = _melee_mat
		return holder
	var mag_src := _template.find_child(key + "_Mag", true, false) as Node3D
	var sock := gun.find_child(key + "_MAG", false, false) as Node3D
	if mag_src != null:
		var mag := mag_src.duplicate() as Node3D
		mag.transform = sock.transform if sock != null else Transform3D.IDENTITY
		mag.visible = true
		gun.add_child(mag)
	InkLook.skin_weapon(holder, id, tier_id, "world", OUT_MAX)
	# rarity skin with this slot's rim (the loot glow on the turning gun)
	d.rim = InkLook.gun_material(id, tier_id, "world", OUT_MAX, {"color": d.col, "amount": 0.0})
	for mi: MeshInstance3D in holder.find_children("*", "MeshInstance3D", true, false):
		mi.material_override = d.rim
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return holder


## wdrops.js spawn(id, tier, x, z, melee, y, level, roll)
static func spawn(id: String, tier_id: String, x: float, z: float, melee := false, y := 0.0, level := 0, roll: Variant = null) -> WDrop:
	if not ready:
		return null
	if _template.find_child("WPN_" + id.to_upper(), true, false) == null:
		return null
	# a free slot (not one still fading out from a pickup: that one finishes its fade)
	var d: WDrop = null
	for q in list:
		if not q.on and q.out < 0.0:
			d = q
			break
	# list full: one more slot. A dropped gun is never removed; it stays until the player takes it or leaves
	if d == null:
		d = add_slot()
	if d.mesh != null and is_instance_valid(d.mesh):
		d.mesh.queue_free()
	var floor := FxEnv.floor_y(x, z, y + 0.6)   # the floor (or deck) it fell on
	# the rarer the gun, the taller and fuller its glow (a melee weapon gets the plain one, in gold)
	d.rank = 0 if melee else int(tier(tier_id)["rank"])
	d.col = InkLook.rgb(MELEE_COL if melee else str(tier(tier_id)["color"]))
	d.rim = null
	d.mesh = _gun_model(id, tier_id, melee, d)
	var sc := 1.5 if melee else 1.7
	d.mesh.scale = Vector3(sc, sc, sc)
	d.mesh.rotation = Vector3(0, 0, 0.5) if melee else Vector3.ZERO
	d.spin.add_child(d.mesh)
	d.on = true; d.id = id; d.tier = tier_id; d.melee = melee; d.x = x; d.z = z; d.t = 0.0; d.y = floor
	d.level = maxi(1, level if level != 0 else int(FxEnv.level)); d.roll = roll
	d.grp.position = Vector3(x, floor, z); d.grp.visible = true; d.spin.scale = Vector3(0.001, 0.001, 0.001)
	d.out = -1.0; d.gt = 0.0; d.life = 0.0
	d.beam_h = _beam_height(x, floor, z, float(LOOKS[d.rank]["h"]))
	Sfx.at("pickup", Vector3(x, 0, z), 0.6, 0.7)
	return d


## WD.layDown(g, x, z, y): lay a gun {id, tier, level, roll} on the floor
static func lay_down(g: Dictionary, x: float, z: float, y := 0.0) -> WDrop:
	return spawn(str(g["id"]), str(g.get("tier", "gray")), x, z, false, y, int(g.get("level", 0)), g.get("roll"))


static func radar() -> Array:
	var out: Array = []
	for d in list:
		if d.on:
			out.append({"x": d.x, "z": d.z, "kind": "weapon"})
	return out


## wdrops.js take(d, G): E on a drop. Gone for the game at once; the glow and the gun ease out over OUT_T.
static func live() -> Array:
	var out: Array = []
	for d in list:
		if d.on:
			out.append({"id": d.id, "tier": d.tier, "melee": d.melee, "x": d.x, "z": d.z, "level": d.level, "roll": d.roll})
	return out


static func take(d: WDrop) -> bool:
	if d == null or not d.on:
		return false
	d.on = false; d.out = 0.0
	if take_hook.is_valid():
		take_hook.call(d)
	Sfx.play("pickup")
	InkFX.puff(d.x, d.y + 0.9, d.z, 10, (MELEE_COL if d.melee else str(tier(d.tier)["color"])).trim_prefix("#").hex_to_int(), 0.14, 0.45, 3.5)
	return true


## WD.useTarget(G): the drop E would take: the one you stand over, else the one you look at within reach
static func use_target(player: Dictionary = {}) -> Variant:
	if player.is_empty():
		player = FxEnv.player
	if player.is_empty() or not player.get("alive", true):
		return null
	var best: WDrop = null
	var bs := -1.0
	var px: float = player.get("x", 0.0); var py: float = player.get("y", 0.0); var pz: float = player.get("z", 0.0)
	var yaw: float = player.get("yaw", 0.0)
	for q in list:
		if not q.on or q.t < 0.35:
			continue
		var dx := q.x - px
		var dz := q.z - pz
		var dist := Vector2(dx, dz).length()
		if dist > USE_R or absf(py - q.y) > 1.6:
			continue
		var face := (-sin(yaw) * dx - cos(yaw) * dz) / dist if dist > 0.01 else 1.0
		if dist > CLOSE_R and face < 0.6:
			continue
		var sc := (2.0 if dist <= CLOSE_R else face) - dist * 0.2
		if sc > bs:
			bs = sc; best = q
	if best == null:
		return null
	return {"d": best, "color": "#FFC23A" if best.melee else str(tier(best.tier)["color"]),
		"gun": {"id": best.id, "tier": best.tier, "level": best.level, "roll": best.roll, "melee": best.melee, "wx": best.x, "wy": best.y + 1.9, "wz": best.z}}


static func _ease(k: float) -> float:   # ease out (cubic)
	k = clampf(k, 0.0, 1.0)
	return 1.0 - (1.0 - k) * (1.0 - k) * (1.0 - k)


static func _smooth(a: float, b: float, x: float) -> float:
	var k := clampf((x - a) / (b - a), 0.0, 1.0)
	return k * k * (3.0 - 2.0 * k)


# atmo.js Atmo.fogAmount (the CPU twin of the haze in shaders/ink_lib)
static func _fog_amount(depth: float, world_y: float, haze_len: float, wall_far: float) -> float:
	var wall := _smooth(wall_far * 0.72, wall_far, depth)
	var thin := exp(-maxf(world_y - 2.0, 0.0) * 0.045)
	var haze := (1.0 - exp(-depth / maxf(haze_len, 1.0) * thin)) * 0.92
	return maxf(wall, haze)


## WD.envelope(d, t, cam): the shared envelope of one drop: life 0..1 (spawn eases out, a take eases in), breath
## 0..1 (the idle pulse), fade (fog at the drop's distance) and the motes' distance fade
static func envelope(d: WDrop, t: float, cam: Variant) -> Dictionary:
	var inn := _ease(d.gt / SPAWN_T)
	var out := 1.0 if d.out < 0.0 else 1.0 - _smooth(0, 1, d.out / OUT_T)
	var e := {"life": inn * out, "inn": inn, "out": 0.0 if d.out < 0.0 else _smooth(0, 1, d.out / OUT_T), "breath": 0.5 + 0.5 * sin(t * 2.4 + d.phase * 6.2832), "fade": 1.0, "motes": 1.0}
	if cam is Vector3:
		var c: Vector3 = cam
		var dx := c.x - d.x
		var dy := c.y - d.y - 1.0
		var dz := c.z - d.z
		var dist := sqrt(dx * dx + dy * dy + dz * dz)
		var fog: Dictionary = InkLook.fog
		var has_fog: bool = fog.get("on", false)
		var f := 0.0
		if has_fog:
			f = _fog_amount(dist, d.y + 2.0, float(fog["near"]), float(fog["far"])) if InkLook.on else _smooth(float(fog["near"]), float(fog["far"]), dist)
		# the glow goes with the fogged gun it marks, a little slower (it is light), and is gone at the fog wall
		e["fade"] = (1.0 - 0.75 * f) * (1.0 - _smooth(float(fog["far"]) * 0.85, float(fog["far"]), dist) if has_fog else 1.0)
		e["motes"] = 1.0 - _smooth(18, 32, dist)   # the fine sparks cross-fade out with distance
	return e


## WD.update(dt, t, G): t = the game clock
static func update(dt: float, t: float, _player: Dictionary = {}) -> void:
	if not ready or not is_instance_valid(root):
		return
	var camn := FxEnv.cam()
	var cam: Variant = camn.global_position if camn != null else null
	_beam_mat.set_shader_parameter("u_t", t)
	_floor_mat.set_shader_parameter("u_t", t)
	_mote_mat.set_shader_parameter("u_t", t)
	if list.size() > _cap:
		_build_batches(maxi(list.size(), _cap * 2))
	var n := 0
	var m := 0
	var i := 0
	for d in list:
		if not d.on and d.out < 0.0:
			i += 1
			continue
		if d.on:
			d.t += dt   # gameplay clock (E is offered from 0.35 s), untouched by the glow
		d.gt += dt
		if d.out >= 0.0:
			d.out += dt
			if d.out >= OUT_T:
				d.out = -1.0
				d.grp.visible = false
				i += 1
				continue
		var e := envelope(d, t, cam)
		var L: Dictionary = LOOKS[d.rank]
		var life: float = e["life"]
		var inn: float = e["inn"]
		var eo: float = e["out"]
		var breath: float = e["breath"]
		d.life = life
		# the gun: it grows in as it settles from a little above, turns and bobs, and on a take shrinks and lifts away
		var bob := sin(t * 2.2 + i) * 0.09 * (0.4 + 0.6 * inn)
		d.spin.rotation.y = t * 1.5 + i
		d.spin.position.y = 0.95 + bob + (1.0 - inn) * 0.55 + eo * 0.45
		var ss := maxf(0.001, inn * (1.0 - eo))
		d.spin.scale = Vector3(ss, ss, ss)
		if d.rim != null:
			d.rim.set_shader_parameter("u_rim_a", 0.5 * life * (0.8 + 0.2 * breath))
		var c := d.col
		beam.set_axes(n, d.beam_h, 0, 0, 0, 1, 0, 0, 0, 1, d.x, d.y, d.z)
		beam.set_color(n, c.x, c.y, c.z, d.rank)
		beam.set_custom(n, life, breath, float(e["fade"]), d.phase)
		n += 1
		var mf: float = life * float(e["fade"]) * float(e["motes"])
		if int(L["motes"]) > 0 and mf > 0.002:
			for j in int(L["motes"]):
				var sd: Array = d.seed[j]
				# origin = aP.xyz, basis x = (aP.w, aM.x, aM.y), basis y = aS.xyz, basis z.x = aS.w
				motes.set_axes(m, d.beam_h, mf, breath, sd[0], sd[1], sd[2], sd[3], 0, 0, d.x, d.y, d.z)
				motes.set_color(m, c.x, c.y, c.z, d.rank)
				m += 1
		i += 1
	if n > 0:
		floor_b.buf = beam.buf   # one set of per-drop data, read by both the beam and the floor cards
	beam.flush(n)
	floor_b.flush(n)
	motes.flush(m)


## the drop whose weapon card shows (wdrops.js update, HUD peek): the nearest one you look at within PEEK_R
static func peek_target(player: Dictionary = {}) -> WDrop:
	if player.is_empty():
		player = FxEnv.player
	if player.is_empty() or not player.get("alive", true):
		return null
	var best: WDrop = null
	var bs := 0.0
	var px: float = player.get("x", 0.0); var py: float = player.get("y", 0.0); var pz: float = player.get("z", 0.0)
	var yaw: float = player.get("yaw", 0.0)
	for q in list:
		if not q.on:
			continue
		var dx := q.x - px
		var dz := q.z - pz
		var dist := Vector2(dx, dz).length()
		if dist > PEEK_R or absf(py - q.y) > 2.5:
			continue
		var face := (-sin(yaw) * dx - cos(yaw) * dz) / dist if dist > 0.01 else 1.0
		if dist > CLOSE_R and face < 0.82:
			continue
		var sc := (2.0 if dist <= CLOSE_R else face) - dist * 0.05
		if sc > bs:
			bs = sc; best = q
	return best
