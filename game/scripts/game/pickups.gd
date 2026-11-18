class_name InkPickups
extends Node3D
## Ammo boxes and health cans, ported from src/game/game.js: initPickups (44 pooled meshes, 22 of each, their own
## actor material with the ink outline capped at 2 cm), G.spawnPickup (rests on the highest floor under its whole
## footprint), updatePickups (spin, hover, blob shadow, the pickup test, 'Ammo full' / '+N health' ticks) and the
## health director (healthDirector: keeps 1 - 8 health cans on open, reachable ground near a hurt player in the fight
## area he stands in; Inkbolt's zones are the Farmlands fight areas here).
##   G (the level) provides: world (LevelWorld), enemy_world (EnemyWorld: is_open), areas (fight areas), weapons,
##   hud, heal_amount(), frag_carry(), player node (hp / max_hp), player_dict().

const CAP := 44
var G: Object
var list: Array = []          ## {kind, mesh, on, x, y, z, fullT}
var hd_t := 0.0


func setup(game: Object) -> void:
	G = game
	name = "Pickups"
	var glb: Node = (load("res://assets/models/fps-weapons.glb") as PackedScene).instantiate()
	var geo := {}
	for k: String in ["Ammo", "Health"]:
		var n := glb.find_child("PICKUP_" + k, true, false) as MeshInstance3D
		geo[k.to_lower()] = n.mesh if n != null else null
	glb.free()
	# their own material: the ink outline is capped at 2 cm, so a box across the zone is not swallowed in black
	var mat := EnemyEnv.shadowed(InkLook.actor_material("weapons", {"uni": "world", "out_max": 0.02}))
	for i in CAP:
		var kind := "ammo" if i < 22 else "health"
		var m := MeshInstance3D.new()
		m.mesh = geo[kind]
		m.material_override = mat
		m.visible = false
		add_child(m)
		list.append({"kind": kind, "mesh": m, "on": false, "x": 0.0, "y": 0.0, "z": 0.0, "fullT": 0.0})


func clear() -> void:
	for pk: Dictionary in list:
		pk["on"] = false
		(pk["mesh"] as MeshInstance3D).visible = false


## G.spawnPickup(kind, x, z, y): y = a height hint (a robot on a deck finds that deck, not the floor below it)
func spawn(kind: String, x: float, z: float, y := NAN) -> Variant:
	var W: LevelWorld = G.world
	var hint := y if not is_nan(y) else 0.0
	var top := -1e9
	for k in 9:
		var sx := x + (cos(k * PI / 4.0) * 0.4 if k > 0 else 0.0)
		var sz := z + (sin(k * PI / 4.0) * 0.4 if k > 0 else 0.0)
		top = maxf(top, maxf(W.floor_at(sx, sz, hint + 0.6), W.ground_at(sx, sz)))
	for pk: Dictionary in list:
		if pk["on"] or pk["kind"] != kind:
			continue
		pk["on"] = true; pk["x"] = x; pk["y"] = top; pk["z"] = z; pk["fullT"] = 0.0
		var m: MeshInstance3D = pk["mesh"]
		m.position = Vector3(x, top, z)
		m.visible = true
		return pk
	return null


func radar() -> Array:
	var out: Array = []
	for pk: Dictionary in list:
		if pk["on"]:
			out.append({"x": pk["x"], "z": pk["z"], "kind": pk["kind"]})
	return out


## updatePickups(dt, t)
func update(dt: float, t: float) -> void:
	var pl: Node = G.player
	var p: Dictionary = G.player_dict()
	var px: float = p["x"]; var py: float = p["y"]; var pz: float = p["z"]
	var i := 0
	for pk: Dictionary in list:
		if not pk["on"]:
			i += 1
			continue
		if float(pk["fullT"]) > 0.0:
			pk["fullT"] = float(pk["fullT"]) - dt
		var m: MeshInstance3D = pk["mesh"]
		m.rotation.y = t * 1.5 + i
		# hover clear of the floor (its lowest point stays ~22 cm up, so the base and its ink outline never sink in)
		m.position.y = float(pk["y"]) + 0.27 + sin(t * 3.0 + i) * 0.03
		InkFX.blob(pk["x"], pk["y"], pk["z"], 0.35)
		var y0: float = pk["y"]
		if Vector2(px - float(pk["x"]), pz - float(pk["z"])).length() < 0.9 and py < y0 + 1.0 and py > y0 - 0.8 and bool(p["alive"]):
			if pk["kind"] == "health":
				if float(pl.hp) >= float(pl.max_hp):
					i += 1
					continue
				var heal: float = G.heal_amount()
				pl.hp = minf(float(pl.max_hp), float(pl.hp) + heal)
				G.hud.toast("+%d health" % int(heal), 1.2, "tick:hp")
			else:
				# full on every gun (and no frag can to gain): leave the box where it is
				var ws: Dictionary = G.weapons.ws
				var got_can: bool = G.has_frag() and int(G.weapons.grenades) < G.frag_carry()
				if not got_can and G.weapons.vm.ammo_full(ws):
					if not (float(pk["fullT"]) > 0.0):
						G.hud.toast("Ammo full", 1.0, "call")
					pk["fullT"] = 3.0
					i += 1
					continue
				G.weapons.vm.add_ammo(ws, 0.5)
				if got_can:
					G.weapons.grenades = int(G.weapons.grenades) + 1
				G.hud.toast("Ammo + frag can" if got_can else "Ammo", 1.0, "tick:ammo")
			pk["on"] = false
			m.visible = false
			Sfx.play("pickup")
		i += 1


## healthDirector(dt): health cans on the map where the player fights, more and closer the more he is hurt
func health_director(dt: float) -> void:
	hd_t -= dt
	if hd_t > 0.0:
		return
	hd_t = 2.5
	var pl: Node = G.player
	var p: Dictionary = G.player_dict()
	var EW: EnemyWorld = G.enemy_world
	if EW == null:
		return
	var zi := EW.zone_at(float(p["x"]), float(p["z"]))
	if zi < 0:
		return
	var plan := InkDamage.health_plan(float(pl.hp) / maxf(1.0, float(pl.max_hp)))
	hd_t = float(plan["every"])   # critically hurt: twice as often (and twice as many cans, closer)
	var a: Dictionary = G.areas[zi]
	var ox: float = a["ox"]; var oz: float = a["oz"]; var aw: float = a["w"]; var ah: float = a["h"]
	var want: int = plan["want"]
	var have := 0
	for pk: Dictionary in list:
		if pk["on"] and pk["kind"] == "health" and float(pk["x"]) > ox and float(pk["x"]) < ox + aw and float(pk["z"]) > oz and float(pk["z"]) < oz + ah:
			have += 1
	if have >= want:
		return
	for tries in 60:
		var x := ox + 2.0 + randf() * (aw - 4.0)
		var zz := oz + 2.0 + randf() * (ah - 4.0)
		var d := Vector2(x - float(p["x"]), zz - float(p["z"])).length()
		if d < float(plan["dMin"]) or d > float(plan["dMax"]) or not EW.is_open(zi, x, zz) or not EW.is_open(zi, x + 0.6, zz) or not EW.is_open(zi, x - 0.6, zz) or not EW.is_open(zi, x, zz + 0.6) or not EW.is_open(zi, x, zz - 0.6):
			continue
		var near := false
		for pk: Dictionary in list:
			if pk["on"] and Vector2(float(pk["x"]) - x, float(pk["z"]) - zz).length() < (2.5 if plan["critical"] else 4.0):
				near = true
				break
		if near:
			continue
		if spawn("health", x, zz, float(p["y"])) != null:
			InkFX.puff(x, G.world.ground_at(x, zz) + 0.4, zz, 4, InkLook.PAL["green"], 0.15, 0.45, 1.5)
			return
