class_name InkGear
extends RefCounted
## Port of Inkbolt Source/src/game/gear.js (IB.Gear): the loot inventory in play.
##   refresh(fill)           weapon defs with attachments applied (stats), attachment meshes on the first-person guns
##                           (MUZZLE socket: muzzle can, SIGHT / SCOPE: scope, under the barrel: grip, under the
##                           magazine: extended mag), ADS through the scope's eye point, the equipped shield
##                           (fill: start it full) and the worn vest's extra max health
##   absorb(dmg)             player damage hits the shield first, the vest cuts what goes on; returns what reaches
##                           health (an armed Nova cell that breaks queues its shock burst)
##   on_hit(...)             bullet hit glue from shoot(): damage number, acid DoT, Arc / Boom / Void cans
##   on_kill()               a player kill: Overcharge cells start recharging at once
##   update(dt)              shield recharge, Nova burst, scope view blend, can glass pulse, Void pulls
## Models: fps-gear.glb (GEAR_*). The 10 gear sounds (gear.js synth) are baked WAVs played through Sfx.
## The rules (InkLoot) are pure; this file is the runtime on top. HUD parts (IB.LootHUD) go through `hud` if set.

const GLB_PATH := "res://assets/models/fps-gear.glb"
const MAG_W := 0.026   # GEAR_Mag's inner footprint (fam_gear.py build_mag)
const MAG_D := 0.036
const MESH := {"grip": "GEAR_Grip", "scope": "GEAR_Scope", "muzzle": "GEAR_Acid", "mag": "GEAR_Mag"}
const MAG_VISUAL := {"pistol": true, "smg": true, "rifle": true, "sniper": true}   # shotgun tubes / cylinders: stats only
const ADS_DIST := {"pistol": 0.34, "smg": 0.22, "rifle": 0.17, "sniper": 0.13}
const CAN_MESH := {"acid": "GEAR_Acid", "shock": "GEAR_Shock", "blast": "GEAR_Blast", "void": "GEAR_Void"}
const CAN_GLOW := {"acid": [0x7BE34A, 0xC8FF8A], "shock": [0x3FB4FF, 0xBDF0FF], "blast": [0xFF7A1E, 0xFFD27A], "void": [0x9A5BFF, 0xE0C8FF]}
const SLOTS := ["grip", "scope", "muzzle", "mag"]   # IB.LOOT.slots

var W: InkWeapons
var ws: Dictionary = {}          ## G.ws
var slot: Dictionary = {}        ## G.slot (gear, arsenal)
var player: Dictionary = {}      ## G.player: shield, health, maxHp, vestHp, alive, x, y, z
var hud: Object                  ## IB.LootHUD: shield(st), shield_hit(broke), shield_event(ev), perk(id), scope(k), tick(dt), reset()
var on_kill_cb: Callable = Callable()
var rand: Callable = func() -> float: return randf()
var ready := false
var vm_mat: ShaderMaterial
var glow_mats := {}
var nova_q := 0.0
var nova_count := 0
var nova_last := 0
var voids: Array = []
var _lib := {}                   # node name -> {mesh, pos}
var _clock := 0.0


func _init() -> void:
	if not ResourceLoader.exists(GLB_PATH):
		return
	var glb: Node = load(GLB_PATH).instantiate()
	for n in glb.find_children("*", "Node3D", true, false):
		_lib[String(n.name)] = {"mesh": (n as MeshInstance3D).mesh if n is MeshInstance3D else null, "pos": (n as Node3D).position}
	glb.free()
	# attachments shade like the guns they sit on (Gear.vmMat: gear palette, viewmodel outline, tactical)
	vm_mat = InkLook.tactical_material("gear", "vm", null, 0.0035)
	ready = true


func gear() -> Variant:
	if slot.is_empty():
		return null
	if not (slot.get("gear") is Dictionary) or not slot.get("_gearOk", false):
		slot["gear"] = InkLoot.migrate_gear(slot.get("gear"))
		slot["_gearOk"] = true
	return slot["gear"]


# ---------------- first-person attachments ----------------
## per weapon: mount points in gun space, found once from its sockets and its mesh
func mounts(id: String) -> Variant:
	if W == null or W.model(id).is_empty():
		return null
	var m: Dictionary = W.models[id]
	if m.has("gearMounts"):
		return m["gearMounts"]
	var key := "WPN_" + str(m["key"])
	var mesh_node: MeshInstance3D = m["mesh"]
	var sk := func(sfx: String, dflt: Vector3) -> Vector3:
		var o: Node3D = mesh_node.get_node_or_null(key + sfx)
		return o.position if o != null else dflt
	var muz: Vector3 = sk.call("_MUZZLE", Vector3(0, 0.03, -0.25))
	var sight: Vector3 = sk.call("_SIGHT", Vector3(0, 0.08, 0.08))
	var mag: Vector3 = sk.call("_MAG", Vector3(0, -0.04, -0.06))
	var arr := mesh_node.mesh.surface_get_arrays(0)
	var pos: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var uv2: Variant = arr[Mesh.ARRAY_TEX_UV2]
	# scope: eye 3 cm ahead of the sight point, axis above everything under the tube (rear sight, reflex boxes)
	var z_eye := sight.z - 0.03
	var top := sight.y - 0.02
	# underside profile between the muzzle and the mag, 1 cm bins (barrel vs handguard)
	var z0 := muz.z
	var nb := maxi(1, ceili((mag.z - muz.z) / 0.01))
	var bins := PackedFloat32Array()
	bins.resize(nb)
	bins.fill(INF)
	for i in pos.size():
		if uv2 != null and (uv2 as PackedVector2Array)[i].x > 0.0:   # ink-shell vertex
			continue
		var p := pos[i]
		if absf(p.x) < 0.02 and p.z < z_eye + 0.01 and p.z > z_eye - 0.115 and p.y > top:
			top = p.y
		if absf(p.x) < 0.014 and p.z >= z0 and p.z < mag.z and p.y < muz.y:
			var b := int(floorf((p.z - z0) / 0.01))
			if b >= 0 and b < nb and p.y < bins[b]:
				bins[b] = p.y
	# grip: ~9.5 cm behind the muzzle (out past the support glove, so it reads), but never under a bare barrel: it
	# moves back to the first bin where a handguard reaches 1.6 cm below the bore; always 6 cm ahead of the mag
	var guard := -1
	for i in nb:
		if bins[i] < muz.y - 0.016:
			guard = i
			break
	var zg := muz.z + 0.095
	if guard >= 0:
		zg = maxf(zg, z0 + guard * 0.01 + 0.03)
	zg = minf(zg, mag.z - 0.06)
	var bot := INF
	var bg := int(floorf((zg - z0) / 0.01))
	for i in range(maxi(0, bg - 2), mini(nb - 1, bg + 2) + 1):
		bot = minf(bot, bins[i])
	if is_inf(bot):
		bot = muz.y - 0.025
	var axis := maxf(sight.y + 0.008, top + 0.0118 + 0.004)
	m["gearMounts"] = {"muzzle": Vector3(muz.x, muz.y, muz.z + 0.012), "scope": Vector3(sight.x, axis, z_eye), "sightZ": sight.z, "grip": Vector3(0, bot + 0.0015, zg)}
	return m["gearMounts"]


## extended mag: where it rides on the gun's own magazine mesh (mag-local): the magazine's base plate, i.e. its
## biggest downward face near the bottom (its normal gives the axis), the plate's centre and its footprint
func mag_mount(m: Dictionary) -> Variant:
	if m.has("magMount"):
		return m["magMount"]
	m["magMount"] = null
	var mg: MeshInstance3D = m["mag"]
	if mg == null or mg.mesh == null:
		return null
	var arr := mg.mesh.surface_get_arrays(0)
	var pos: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var uv2: Variant = arr[Mesh.ARRAY_TEX_UV2]
	var idx: Variant = arr[Mesh.ARRAY_INDEX]
	if idx == null:
		return null
	var solid := func(i: int) -> bool: return uv2 == null or (uv2 as PackedVector2Array)[i].x <= 0.0
	var y0 := INF
	var pts: Array[Vector3] = []
	for i in pos.size():
		if solid.call(i):
			pts.append(pos[i])
			y0 = minf(y0, pos[i].y)
	if pts.size() < 8:
		return null
	# downward faces within 2 cm of the lowest point, merged by normal: the largest group is the base plate
	var groups: Array = []
	var ia: PackedInt32Array = idx
	for i in range(0, ia.size(), 3):
		# Godot's importer flips the winding of glTF triangles (clockwise front faces): read them back in glTF order
		var a := ia[i]; var b := ia[i + 2]; var c := ia[i + 1]
		if not solid.call(a) or not solid.call(b) or not solid.call(c):
			continue
		var A := pos[a]; var B := pos[b]; var C := pos[c]
		var nrm := (B - A).cross(C - A)
		var area := nrm.length() / 2.0
		if area < 1e-7:
			continue
		nrm = nrm.normalized()
		if nrm.y > -0.6 or absf(nrm.x) > 0.3 or minf(A.y, minf(B.y, C.y)) > y0 + 0.02:
			continue
		var gr: Variant = null
		for g: Dictionary in groups:
			if (g["n"] as Vector3).dot(nrm) > 0.995:
				gr = g
				break
		if gr == null:
			gr = {"n": nrm, "area": 0.0}
			groups.append(gr)
		gr["area"] = float(gr["area"]) + area
	if groups.is_empty():
		return null
	groups.sort_custom(func(p: Dictionary, q: Dictionary) -> bool: return float(p["area"]) > float(q["area"]))
	var axis: Vector3 = -(groups[0]["n"] as Vector3)
	axis.x = 0.0
	axis = axis.normalized()
	var wv := Vector3(0, -axis.z, axis.y)   # depth direction, square to the axis and to x
	var tmin := INF
	for p in pts:
		tmin = minf(tmin, p.dot(axis))
	var x0 := INF; var x1 := -INF; var s0 := INF; var s1 := -INF
	for p in pts:
		if p.dot(axis) < tmin + 0.003:
			x0 = minf(x0, p.x); x1 = maxf(x1, p.x)
			var s := p.dot(wv)
			s0 = minf(s0, s); s1 = maxf(s1, s)
	var w := x1 - x0
	var d := s1 - s0
	var up := Vector3(0, 1, 0)
	var q := Quaternion(up, axis) if absf(up.dot(axis)) < 0.999999 else (Quaternion.IDENTITY if axis.y > 0.0 else Quaternion(Vector3(1, 0, 0), PI))
	m["magMount"] = {"pos": Vector3((x0 + x1) / 2.0, 0, 0) + wv * ((s0 + s1) / 2.0) + axis * tmin, "quat": q,
		"scale": Vector3(maxf(0.5, w / MAG_W), maxf(0.7, minf(1.05, (w / MAG_W + d / MAG_D) / 2.0)), maxf(0.5, d / MAG_D))}
	return m["magMount"]


func _glow_mat(type: String) -> ShaderMaterial:
	if not glow_mats.has(type):
		var gm := ShaderMaterial.new()
		gm.shader = load("res://shaders/weapons/unlit.gdshader")
		gm.set_shader_parameter("u_display_out", InkLook.display_buffer)
		gm.set_shader_parameter("u_color", InkLook.rgb(CAN_GLOW.get(type, CAN_GLOW["acid"])[0]))
		glow_mats[type] = gm
	return glow_mats[type]


func _mesh(node: String, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = _lib[node]["mesh"]
	mi.material_override = mat
	mi.layers = 2
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.extra_cull_margin = 0.5
	return mi


# attachments hang under a plain node of the gun / magazine: the gun's own mesh children are its rarity layers, which
# InkLook.skin_weapon() re-materials and shows by tier
func _holder(parent: Node3D) -> Node3D:
	var h: Node3D = parent.get_node_or_null("GEAR")
	if h == null:
		h = Node3D.new()
		h.name = "GEAR"
		parent.add_child(h)
	return h


func vm_part(m: Dictionary, slot_name: String, type: String = "") -> Variant:
	if not m.has("gearParts"):
		m["gearParts"] = {}
	var parts: Dictionary = m["gearParts"]
	var key := "muzzle." + (type if type != "" else "acid") if slot_name == "muzzle" else slot_name
	if parts.has(key):
		return parts[key]
	var node: String = CAN_MESH.get(type, MESH["muzzle"]) if slot_name == "muzzle" else MESH[slot_name]
	if not _lib.has(node) or _lib[node]["mesh"] == null:
		parts[key] = null
		return null
	var mesh := _mesh(node, vm_mat)
	mesh.name = "VM_" + node
	if slot_name == "muzzle":
		if _lib.has(node + "_Glow"):
			mesh.add_child(_mesh(node + "_Glow", _glow_mat(type)))
		var tip := Node3D.new()
		tip.name = "VM_CAN_TIP"
		tip.position = _lib[node + "_TIP"]["pos"]
		tip.scale = Vector3.ONE * 0.6
		mesh.add_child(tip)
		mesh.set_meta("tip", tip)
	if slot_name == "mag":
		# rides the magazine (so it drops out and comes back with it on a reload)
		var mm: Variant = mag_mount(m)
		var def: Dictionary = InkWeapons.WEAPONS.get(m["id"], {})
		if mm == null or def.is_empty() or not MAG_VISUAL.has(def.get("cls")):
			parts[slot_name] = null
			return null
		mesh.transform = Transform3D(Basis(mm["quat"]) * Basis.from_scale(mm["scale"]), mm["pos"])
		_holder(m["mag"]).add_child(mesh)
	else:
		mesh.position = mounts(str(m["id"]))[slot_name]
		_holder(m["mesh"]).add_child(mesh)
	parts[key] = mesh
	return mesh


## show the attachment meshes for weapon id (items by slot), move the muzzle flash and the ADS eye point
func dress_viewmodel(id: String, items: Dictionary, is_cur: bool) -> void:
	if W == null or not ready or W.model(id).is_empty():
		return
	var m: Dictionary = W.models[id]
	if not m.has("gearParts"):
		m["gearParts"] = {}
	var parts: Dictionary = m["gearParts"]
	for sl: String in SLOTS:
		if sl == "muzzle":   # hide every can model, show the one fitted
			for k: String in parts:
				if k.begins_with("muzzle.") and parts[k] != null:
					(parts[k] as Node3D).visible = false
			if items.get("muzzle") != null:
				var cp: Variant = vm_part(m, "muzzle", str(items["muzzle"]["type"]))
				if cp != null:
					(cp as Node3D).visible = true
			continue
		var on: bool = items.get(sl) != null
		var part: Variant = vm_part(m, sl) if on else parts.get(sl)
		if part != null:
			(part as Node3D).visible = on
	# muzzle flash rides the can's tip
	if not m.has("muzzle0"):
		m["muzzle0"] = m["muzzle"]
	var can: Variant = parts.get("muzzle." + str(items["muzzle"]["type"])) if items.get("muzzle") != null else null
	var want: Variant = (can as Node3D).get_meta("tip") if can != null else m["muzzle0"]
	if want != null and m["muzzle"] != want:
		m["muzzle"] = want
		if is_cur:
			W._flash_to(want)
	# ADS: the scope's eye point replaces the gun's sight point
	if items.get("scope") != null and parts.get("scope") != null:
		var eye: Vector3 = _lib["GEAR_Scope_EYE"]["pos"] if _lib.has("GEAR_Scope_EYE") else Vector3.ZERO
		m["sight"] = (parts["scope"] as Node3D).position + eye
		m["sightScoped"] = true
	elif m.get("sightScoped", false):
		m["sight"] = null
		m["sightScoped"] = false


## the def a carried gun fights with (weapons.gd modded())
func modded(id: String, def: Dictionary) -> Dictionary:
	var g: Variant = gear()
	return InkLoot.apply_mods(InkWeapons.WEAPONS.get(id, def), InkLoot.weapon_items(g, id)) if g != null else def


# ---------------- refresh: stats + viewmodel + shield ----------------
func refresh(fill: bool = false) -> void:
	var g: Variant = gear()
	if g == null or ws.is_empty():
		return
	var owned: Array = (ws["guns"] as Dictionary).keys()
	# attachments stay on every gun in the arsenal (a gun parked by the Tab loadout keeps its mods)
	InkLoot.prune(g, owned + Array(slot.get("arsenal", [])))
	for id: String in owned:
		var gun: Dictionary = ws["guns"][id]
		var items: Dictionary = InkLoot.weapon_items(g, id)
		gun["def"] = InkLoot.apply_mods(InkWeapons.WEAPONS[id], items)
		# a mag taken off: the rounds that no longer fit go back to the spare ammo
		var size := W.mag_size(ws, gun["def"])
		if float(gun["mag"]) > size:
			var r := InkWeapons.get_reserve(ws, gun)
			if not is_inf(r):
				InkWeapons.set_reserve(ws, gun, r + float(gun["mag"]) - size)
			gun["mag"] = size
		# ADS keeps the camera where the iron sights put it (the eye point is further forward), so the arms never clip
		if items.get("scope") != null:
			var mt: Variant = mounts(id)
			gun["def"]["adsDist"] = float(ADS_DIST.get(gun["def"]["cls"], 0.25)) + ((float(mt["sightZ"]) - (mt["scope"] as Vector3).z) * 0.85 if mt != null else 0.0)
		dress_viewmodel(id, items, ws["cur"] == id)
	var it: Variant = InkLoot.find(g, g["shield"]) if g.get("shield") != null else null
	if it == null:
		player["shield"] = null
	elif player.get("shield") == null or player["shield"]["id"] != it["id"] or fill:
		var st: Dictionary = InkLoot.shield_state(it)
		st["id"] = it["id"]
		var old: Variant = player.get("shield")
		if old != null and old["id"] == it["id"] and not fill:
			st["cur"] = minf(st["max"], old["cur"])
			st["nova"] = old.get("nova", false) and st.get("nova", false)
			st["since"] = old["since"]
		player["shield"] = st
	# vest: extra max health (a vest put on / taken off here moves the cap, health itself never goes up from swapping)
	var hp := vest_hp()
	var dv: float = hp - float(player.get("vestHp", 0.0))
	if dv != 0.0:
		player["maxHp"] = maxf(1.0, float(player.get("maxHp", 100.0)) + dv)
		player["vestHp"] = hp
		player["health"] = minf(player["maxHp"], float(player.get("health", 100.0)) + dv if (fill and dv > 0.0) else float(player.get("health", 100.0)))
	_hud("shield", [player.get("shield")])


func vest_hp() -> float:
	var g: Variant = gear()
	return float(InkLoot.armor_of(InkLoot.worn(g, "armor"))["hp"]) if g != null else 0.0


func start_level() -> void:
	voids.clear()
	_hud("reset", [])
	nova_q = 0.0
	refresh(true)


func fill_shield() -> void:
	var s: Variant = player.get("shield")
	if s != null:
		s["cur"] = s["max"]; s["since"] = 99.0; s["charging"] = false; s["boostT"] = 0.0
		if s.get("perk") is Dictionary and s["perk"]["id"] == "nova":
			s["nova"] = true


func _hud(method: String, args: Array) -> void:
	if hud != null and is_instance_valid(hud) and hud.has_method(method):
		hud.callv(method, args)


# ---------------- damage in / out ----------------
func absorb(dmg: float) -> float:
	var st: Variant = player.get("shield")
	var through := dmg
	if st != null:
		var r: Dictionary = InkLoot.absorb(st, dmg)
		if float(r["absorbed"]) > 0.0:
			Sfx.play("shieldBreak" if r["broke"] else "shieldHit", {"gain": 0.9})
			_hud("shield_hit", [r["broke"]])
		# the burst goes off next frame (this runs inside a robot's attack)
		if r.get("nova", false):
			nova_q = 0.05
		through = r["through"]
	var g: Variant = gear()
	var vest: Variant = InkLoot.worn(g, "armor") if g != null else null
	if vest != null and through > 0.0:
		through = InkLoot.armor_cut(vest, through)
	return through


## Nova: shock burst round the player: damage + stagger + a short shock burn on every robot in reach
func nova() -> int:
	var st: Variant = player.get("shield")
	var pk: Variant = st.get("perk") if st != null else null
	if not (pk is Dictionary) or pk["id"] != "nova" or not bool(player.get("alive", true)):
		return 0
	var R: float = InkWeapons.nz(pk.get("radius"), 5.0)
	var n := 0
	var px: float = player["x"]; var pz: float = player["z"]
	for r in WeaponsEnv.robots():
		if not WeaponsEnv.fightable(r) or WeaponsEnv.rogue(r):
			continue
		var rp := WeaponsEnv.pos(r)
		var dx := rp.x - px; var dz := rp.z - pz
		var d := sqrt(dx * dx + dz * dz)
		if d > R:
			continue
		var k := 1.0 / d if d > 0.01 else 0.0
		var ry := rp.y + 0.6
		WeaponsEnv.boom("arc", [px, 1.0, pz, rp.x, ry, rp.z, 0x5FC2FF, 0.3, 0.9])
		var killed := WeaponsEnv.damage(r, pk["v"], {"stagger": true, "kx": dx * k * 6.0, "kz": dz * k * 6.0}, on_kill_cb, {"element": "shock", "kind": "shock", "weapon": "nova"})
		if not killed:
			WeaponsEnv.status_apply(r, "shock", float(pk["v"]) * 0.08, 2.5)
		WeaponsEnv.fx("damage_number", [rp.x, rp.y + float(WeaponsEnv.vis(r)["y1"]) + 0.22, rp.z, pk["v"], "shock"])
		n += 1
	WeaponsEnv.boom("zap", [px, 1.0, pz, 1.6, 0x5FC2FF])
	WeaponsEnv.boom("zap", [px, 0.5, pz, 1.1, 0xFFFDF7])
	for i in 10:
		var a := i / 10.0 * PI * 2.0
		WeaponsEnv.fx("puff", [px + cos(a) * R * 0.5, 0.4, pz + sin(a) * R * 0.5, 1, 0x5FC2FF, 0.12, 0.4, 4.0])
	Sfx.play("shieldNova", {"gain": 1.0})
	WeaponsEnv.add_trauma(0.3)
	_hud("perk", ["nova"])
	nova_count += 1
	nova_last = n
	return n


## a player kill: Overcharge starts the recharge at once and speeds it up
func on_kill() -> bool:
	var st: Variant = player.get("shield")
	if st != null and InkLoot.shield_kill(st):
		Sfx.play("overcharge", {"gain": 0.7})
		_hud("perk", ["overcharge"])
		return true
	return false


## res: InkDamage.hit result; zone 'core' | 'body' | 'head'; killed: the damage call returned true
func on_hit(r: Variant, res: Dictionary, zone: String, def: Dictionary, killed: bool) -> void:
	var rp := WeaponsEnv.pos(r) if not (r is Object and not is_instance_valid(r)) else Vector3.ZERO
	if not (r is Object and not is_instance_valid(r)):
		WeaponsEnv.fx("damage_number", [rp.x, rp.y + float(WeaponsEnv.vis(r)["y1"]) + 0.22, rp.z, res["damage"], "crit" if res.get("crit", false) else ("core" if zone == "core" else "hit")])
	if not killed and InkWeapons.nz(def.get("acid"), 0.0) > 0.0:
		WeaponsEnv.status_apply(r, "acid", float(res["damage"]) * float(def["acid"]) / float(def["acidDur"]), def["acidDur"])
	var can: Variant = def.get("can")
	if can is Dictionary and float(rand.call()) < float(can["stats"]["chance"]):
		_can_fx(can, r, res["damage"], killed)


# ---------------- Arc / Boom / Void cans ----------------
static func mid(r: Variant) -> float:
	var v := WeaponsEnv.vis(r)
	return float(WeaponsEnv.g(r, "y")) + (float(v["y0"]) + float(v["y1"])) / 2.0


func _can_fx(can: Dictionary, r: Variant, dmg: float, killed: bool) -> void:
	if r is Object and not is_instance_valid(r):
		return
	var st: Dictionary = can["stats"]
	var y := mid(r)
	var rp := WeaponsEnv.pos(r)
	if can["type"] == "shock":
		# the robot is shocked, then the arc jumps to the nearest robot within 5 m
		if not killed:
			WeaponsEnv.status_apply(r, "shock", dmg * float(st["arc"]) / 3.0, 3.0)
		var best: Variant = null
		var bd := 5.0
		for o in WeaponsEnv.robots():
			if WeaponsEnv.fightable(o) and not is_same(o, r) and not WeaponsEnv.rogue(o):
				var d := Vector2(float(WeaponsEnv.g(o, "x")) - rp.x, float(WeaponsEnv.g(o, "z")) - rp.z).length()
				if d < bd:
					bd = d
					best = o
		WeaponsEnv.boom("zap", [rp.x, y, rp.z, 0.5])
		if best != null:
			var bp := WeaponsEnv.pos(best)
			WeaponsEnv.boom("lightning", [rp.x, y, rp.z, bp.x, mid(best), bp.z])
			if not WeaponsEnv.damage(best, dmg * float(st["arc"]), {"stagger": false}, on_kill_cb, {"element": "shock", "kind": "shock"}):
				WeaponsEnv.status_apply(best, "shock", dmg * float(st["arc"]) / 3.0, 3.0)
		Sfx.play("boltHit", {"gain": 0.5, "pitch": 1.4})
	elif can["type"] == "blast":
		# a small blast on the robot: robots only (the player takes nothing from their own can)
		var pj: Variant = W.get_meta("projectiles") if (W != null and W.has_meta("projectiles")) else null
		if pj != null:
			(pj as InkProjectiles).explode(rp.x, y, rp.z, 2.4, 0.0, dmg * float(st["power"]), {"type": "blast", "x": rp.x, "z": rp.z})
	elif can["type"] == "void":
		voids.append({"x": rp.x, "y": y, "z": rp.z, "r": r, "t": 1.4, "R": st["radius"]})
		Sfx.play("shove", {"pitch": 0.5, "gain": 0.8})


# singularities: robots within reach are dragged toward the centre (stopping short of it and of walls)
func _tick_voids(dt: float) -> void:
	var i := voids.size() - 1
	while i >= 0:
		var v: Dictionary = voids[i]
		v["t"] = float(v["t"]) - dt
		var vr: Variant = v["r"]
		if vr != null and not (vr is Object and not is_instance_valid(vr)) and bool(WeaponsEnv.g(vr, "on", true)):
			v["x"] = WeaponsEnv.g(vr, "x"); v["z"] = WeaponsEnv.g(vr, "z")
		if float(v["t"]) <= 0.0:
			voids.remove_at(i)
			i -= 1
			continue
		var a: float = float(rand.call()) * 6.28
		var rr: float = 0.6 + float(rand.call()) * float(v["R"]) * 0.4
		WeaponsEnv.fx("puff", [float(v["x"]) + cos(a) * rr, v["y"], float(v["z"]) + sin(a) * rr, 1, 0x9A5BFF, 0.06, 0.18, 0.5])
		for o in WeaponsEnv.robots():
			if not WeaponsEnv.fightable(o) or is_same(o, vr) or WeaponsEnv.rogue(o):
				continue
			var vis := WeaponsEnv.vis(o)
			var op := WeaponsEnv.pos(o)
			if vis.get("flying", false) and op.y > 2.0:
				continue
			# flyers and the shoulder-braced Rocket Soldier resist the pull (data/enemies.js pullResist)
			var res_v: Variant = WeaponsEnv.call_cls("InkData", "pull_resist", [str(WeaponsEnv.g(o, "type", ""))])
			var res: float = float(res_v) if res_v != null else 0.0
			if res >= 1.0:
				continue
			var dx: float = float(v["x"]) - op.x; var dz: float = float(v["z"]) - op.z
			var d := sqrt(dx * dx + dz * dz)
			if d > float(v["R"]):
				continue
			# how hard it is pulled (0..1): the bodies lean, drag, lift and flail by it
			var k := minf(1.0, 0.45 + 0.6 * (1.0 - d / float(v["R"]))) * minf(1.0, float(v["t"]) / 0.25) * (1.0 - res)
			if k > float(WeaponsEnv.g(o, "pullTgt", 0.0)):
				WeaponsEnv.call_cls("FxEnv", "s", [o, "pullTgt", k])
				WeaponsEnv.call_cls("FxEnv", "s", [o, "pullX", v["x"]])
				WeaponsEnv.call_cls("FxEnv", "s", [o, "pullZ", v["z"]])
			if d < 1.1:
				continue
			var step := minf(d - 1.1, dt * (3.0 + 6.0 * (1.0 - d / float(v["R"]))) * (1.0 - res))
			var np := Vector3(op.x + dx / d * step, op.y, op.z + dz / d * step)
			# the robot's owner moves it (zones: only onto open cells)
			var ai := WeaponsEnv.get_ai()
			if ai != null and ai.has_method("pull_to"):
				ai.call("pull_to", o, np.x, np.z)
			elif o is Node3D and WeaponsEnv.los(op + Vector3(0, 0.5, 0), np + Vector3(0, 0.5, 0)):
				(o as Node3D).global_position = np
		i -= 1


func void_count() -> int:
	return voids.size()


# ---------------- per frame ----------------
func update(dt: float) -> void:
	_clock += dt
	if not voids.is_empty():
		_tick_voids(dt)
	var st: Variant = player.get("shield")
	if st != null and bool(player.get("alive", true)):
		var ev: Variant = InkLoot.tick_shield(st, dt)
		if ev == "start":
			Sfx.play("shieldUp", {"gain": 0.7})
		elif ev == "full":
			Sfx.play("shieldFull", {"gain": 0.6})
		if ev != null and ev is String and ev != "":
			_hud("shield_event", [ev])
	if nova_q > 0.0:
		nova_q -= dt
		if nova_q <= 0.0:
			nova_q = 0.0
			nova()
	_hud("shield", [st])
	_hud("tick", [dt])
	# a scope (a fitted one, or the tube scope built into the gun: def.scopeZoom / def.scopeView): past ~70 % aim the
	# comic scope view fades in and the viewmodel steps aside
	if not ws.is_empty() and W != null:
		var w: Variant = W.current(ws)
		var scoped: bool = w != null and (InkWeapons.truthy(w["def"].get("optic")) or InkWeapons.nz(w["def"].get("scopeZoom"), 0.0) > 0.0 or InkWeapons.truthy(w["def"].get("scopeView")))
		var k: float = clampf((float(ws["aim"]) - 0.7) / 0.22, 0.0, 1.0) if (scoped and bool(player.get("alive", true)) and ws["melee"] == null) else 0.0
		_hud("scope", [k])
		ws["hidden"] = k >= 0.98
		ws["scopeK"] = k
	# the can glass pulses
	var kk := 0.5 + 0.5 * sin(_clock * 6.0)
	for t: String in glow_mats:
		var gm: ShaderMaterial = glow_mats[t]
		if t == "acid":
			gm.set_shader_parameter("u_color", Vector3(0.48 + 0.3 * kk, 0.89 + 0.1 * kk, 0.29 + 0.25 * kk))
		else:
			var c: Array = CAN_GLOW[t]
			gm.set_shader_parameter("u_color", InkLook.rgb(c[0]).lerp(InkLook.rgb(c[1]), kk * 0.6))


## bench: fit attachments of the given item types on a gun (no inventory): {slot: {type, stats}}
func bench_dress(id: String, types: Array, _dump: Dictionary = {}) -> void:
	var items := {}
	for t in types:
		var sl := "muzzle" if str(t) in ["acid", "shock", "blast", "void"] else str(t)
		items[sl] = {"type": str(t), "stats": {}}
	dress_viewmodel(id, items, true)
