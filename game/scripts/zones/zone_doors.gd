class_name ZoneDoors
extends RefCounted
## Breakable doors and panels (src/game/doors.js; theme symbol option `breakable`). Each door's frame is merged into
## its zone; the leaf (whole, dented, cracked, broken stub) is a set of meshes of its own and its collision boxes
## block movement, shots, sight lines and the nav grid until it breaks. Effects and sounds are signals on ZoneWorld
## (door_damaged, door_broken, door_sparks) for the effects code to answer.
##
## A door: { zone, index, x, y, z, lo [3], hi [3], yaw, ax, az, w, h, hp0, hp, state (0..2), broken, boxes [ids],
##   after [ids] (solid only once broken), meshes [Node3D or null x 4: whole, dented, cracked, broken], group, kind
##   ("metal" | "glass" | "mesh" | "field"), color, word, piece, spark_t, mounts [indices into zone.mounts] }

const BLAST_MUL := 4.0     # explosives against doors
const MELEE_MUL := 1.5     # a blade or an axe against a door

static var stats := {"hits": 0, "blasts": 0, "broken": 0}
## AI.hpMul: the level's robot health multiplier (door hp is in level-1 damage units); the game loop sets it
static var hp_mul := 1.0


static func setup(zw: ZoneWorld, z: ZoneArea) -> void:
	z.doors = []
	var list: Array = z.raw.get("doors", [])
	for i in list.size():
		var d: Dictionary = list[i]
		var rec := {"zone": z.idx, "index": i, "x": float(d["x"]), "y": float(d["y"]), "z": float(d["z"]), "lo": d["lo"], "hi": d["hi"], "yaw": float(d["yaw"]),
			"ax": float(d["ax"]), "az": float(d["az"]), "w": float(d["w"]), "h": float(d["h"]), "hp0": float(d["hp0"]), "hp": float(d["hp"]), "state": int(d["state"]),
			"broken": bool(d["broken"]), "boxes": [], "after": [], "meshes": [], "group": zw._node(d.get("group")), "kind": String(d.get("kind", "metal")),
			"color": d.get("color"), "word": d.get("word"), "piece": String(d.get("piece", "")), "spark_t": 0.0, "mounts": d.get("mounts", [])}
		for b: Variant in d.get("boxes", []):
			var id := ZoneWorld._box(b)
			rec["boxes"].append(id)
			zw.world.door[id] = i
			zw._dynamic[id] = true
		for b: Variant in d.get("after", []):
			var id2 := ZoneWorld._box(b)
			rec["after"].append(id2)
			zw._dynamic[id2] = true
		for m: Variant in d.get("meshes", []):
			rec["meshes"].append(zw._node(m))
		z.doors.append(rec)


## the door a box belongs to ({} when none)
static func door_of(zw: ZoneWorld, box_id: int) -> Dictionary:
	if box_id < 0 or zw.world.door[box_id] < 0:
		return {}
	var zi := zw.world.zone[box_id]
	if zi < 0 or zi >= zw.zones.size():
		return {}
	return zw.zones[zi].doors[zw.world.door[box_id]]


## doors.js show
static func show(rec: Dictionary) -> void:
	var k := 3 if rec["broken"] else int(rec["state"])
	var meshes: Array = rec["meshes"]
	for i in meshes.size():
		if meshes[i] != null:
			(meshes[i] as Node3D).visible = i == k or (rec["broken"] and i == 3)
	if not rec["broken"]:   # a missing damage stage shows the one before it
		var j := k
		while j > 0 and (j >= meshes.size() or meshes[j] == null):
			j -= 1
		if j < meshes.size() and meshes[j] != null:
			(meshes[j] as Node3D).visible = true


static func _burst(zw: ZoneWorld, rec: Dictionary, px: float, pz: float) -> void:
	rec["broken"] = true
	rec["hp"] = 0.0
	for b: int in rec["boxes"]:
		zw.set_box_on(b, false)
	for b: int in rec["after"]:
		zw.set_box_on(b, true)
	show(rec)
	zw.door_broken.emit(rec, px, pz)   # doors.js: Boom.shatter (debris away from what broke it), AI.hear(x, z, 30)
	zw.renav(int(rec["zone"]))
	stats["broken"] = int(stats["broken"]) + 1


## doors.js damage: amt in level-1 units; (px, pz): where the damage came from
static func damage(zw: ZoneWorld, rec: Dictionary, amt: float, px: float, pz: float) -> void:
	if rec["broken"] or not (amt > 0.0):
		return
	rec["hp"] = float(rec["hp"]) - amt
	if float(rec["hp"]) <= 0.0:
		_burst(zw, rec, px, pz)
		return
	var hp: float = rec["hp"]
	var hp0: float = rec["hp0"]
	var st := 2 if hp < hp0 / 3.0 else (1 if hp < hp0 * 2.0 / 3.0 else 0)
	if st != int(rec["state"]):
		rec["state"] = st
		show(rec)
		zw.door_damaged.emit(rec, st)


## doors.js D.hit: a bullet, bolt or blade hit a box. Returns true when it was a (standing) door.
## dmg as dealt to robots; from: "player" | "robot" | "melee"; (x, y, z) the hit point, (nx, ny, nz) its normal.
static func hit(zw: ZoneWorld, box_id: int, dmg: float, x: float, _y: float, z: float, nx: float, _ny: float, nz: float, from := "player") -> bool:
	var rec := door_of(zw, box_id)
	if rec.is_empty() or rec["broken"]:
		return false
	stats["hits"] = int(stats["hits"]) + 1
	damage(zw, rec, dmg * (MELEE_MUL if from == "melee" else 1.0) / hp_mul, x + nx, z + nz)
	return true


## doors.js D.blast: a blast at (x, y, z) of radius R dealing dmg at its centre: every door in reach takes its share
static func blast(zw: ZoneWorld, x: float, y: float, z: float, R: float, dmg: float) -> void:
	if not (R > 0.0) or not (dmg > 0.0):
		return
	stats["blasts"] = int(stats["blasts"]) + 1
	for zone in zw.zones:
		for rec: Dictionary in zone.doors:
			if rec["broken"]:
				continue
			var lo: Array = rec["lo"]
			var hi: Array = rec["hi"]
			var cx := maxf(float(lo[0]), minf(float(hi[0]), x))
			var cy := maxf(float(lo[1]), minf(float(hi[1]), y))
			var cz := maxf(float(lo[2]), minf(float(hi[2]), z))
			var d := sqrt((cx - x) * (cx - x) + (cy - y) * (cy - y) + (cz - z) * (cz - z))
			if d >= R:
				continue
			damage(zw, rec, dmg * pow(1.0 - d / R, 0.5) * BLAST_MUL / hp_mul, x, z)


## doors.js D.update: sparks off damaged doors near the player; a cracked force field flickers
static func update(zw: ZoneWorld, dt: float, player: Dictionary) -> void:
	for zone in zw.zones:
		if zone.doors.is_empty() or not zone.group.visible:
			continue
		for rec: Dictionary in zone.doors:
			var st := int(rec["state"])
			if rec["broken"] or st == 0:
				continue
			var meshes: Array = rec["meshes"]
			if rec["kind"] == "field" and st < meshes.size() and meshes[st] != null:
				(meshes[st] as Node3D).visible = randf() > 0.12 * st
			rec["spark_t"] = float(rec["spark_t"]) - dt
			if float(rec["spark_t"]) > 0.0:
				continue
			rec["spark_t"] = randf_range(0.5, 1.8) / st
			if player.is_empty() or Vector2(float(player["x"]) - float(rec["x"]), float(player["z"]) - float(rec["z"])).length() > 36.0:
				continue
			var lo: Array = rec["lo"]
			var hi: Array = rec["hi"]
			var ax: float = rec["ax"]
			var az: float = rec["az"]
			var u := randf_range(-0.45, 0.45) * float(rec["w"])
			var side := -1.0 if randf() < 0.5 else 1.0
			var d := (float(hi[0]) - float(lo[0]) + float(hi[2]) - float(lo[2]) - float(rec["w"])) / 2.0 + 0.03
			zw.door_sparks.emit(rec, Vector3(float(rec["x"]) + ax * u - az * side * d, float(lo[1]) + randf_range(0.3, 0.9) * float(rec["h"]), float(rec["z"]) + az * u + ax * side * d),
				Vector3(-az * side, 0.2, ax * side), 3 + st * 2)


## doors.js D.reset: every door whole and shut, nav grids rebuilt where one was open
static func reset(zw: ZoneWorld) -> void:
	for zone in zw.zones:
		var dirty := false
		for rec: Dictionary in zone.doors:
			if rec["broken"]:
				dirty = true
			rec["hp"] = rec["hp0"]
			rec["state"] = 0
			rec["broken"] = false
			rec["spark_t"] = 0.0
			for b: int in rec["boxes"]:
				zw.set_box_on(b, true)
			for b: int in rec["after"]:
				zw.set_box_on(b, false)
			show(rec)
		if dirty and zone.nav != null and zone.nav.nx > 0:
			zw.renav(zone.idx)
	stats["hits"] = 0; stats["blasts"] = 0; stats["broken"] = 0
