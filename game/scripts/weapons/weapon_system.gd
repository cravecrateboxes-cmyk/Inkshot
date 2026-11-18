extends Node
## The player's weapons in play: the part of Inkbolt's game.js that drives IB.Weapons (input -> W.slot / cycle /
## reload / meleeSwing / throwStart, the fixed-step projectile sims, W.update with its ctx, shoot(), meleeHit(),
## doShove(), throwFrag(), the camera recoil and the aim zoom) on top of the ported files:
##   weapons.gd (InkWeapons, the viewmodel node `vm`), launchers.gd, throwables.gd, projectiles.gd, gear.gd.
## `ws` is Inkbolt's G.ws (the weapon state Dictionary of InkWeapons.create()).
## Hits go to anything with take_hit(info) through its Area3D hitboxes on physics layer 8 (meta "target", "part");
## see WeaponsEnv for the info fields. The properties below `# ---- legacy` keep the names the HUD, the loot code and
## the run cards already use.

signal fired(id: String)
signal hit_landed(hit: Dictionary)
signal ammo_changed

const STEP := 1.0 / 60.0           # game.js fixed step
const MELEE_WINDED := {"rate": 1.0 / 1.5, "dmg": 0.6}

var player: CharacterBody3D
var cam: Camera3D
var vm: InkWeapons                 # IB.Weapons (W) and its vmRoot
var ws: Dictionary = {}            # G.ws
var projectiles: InkProjectiles
var throwables: InkThrowables
var launchers: InkLaunchers
var gear: InkGear
var slot := {"upgrades": {}, "rockets": 0.0, "arsenal": [], "melee": [], "meleeSel": "", "gunTier": {}, "gunRoll": {}}   # G.slot (the parts the weapons read)
var bank := {}                     # G.bank
var p := {}                        # the player as weapons.js reads it (IB.Player's p)
var run := {"shots": 0, "hits": 0, "coreHits": 0, "kills": 0, "time": 0.0, "started": true}   # G.run
var head_bob := true               # settings.headBob
var shake_setting := true          # settings.shake
var shake := 0.0                   # G.shake
var fov_kick := 0.0                # G.fovKick
var fov_mul := 1.0                 # R.fovMul
var hitstop := 0.0                 # G.hitstop
var melee_winded := false          # G.meleeWinded
var last_kill_cls := ""            # G.lastKillCls
var t_all := 0.0
var _acc := 0.0
var _look := Vector2.ZERO
var _press := {}                   # input presses latched until the next frame consumes them
var _bob_t := 0.0
var _shot := {}
# ---- hooks for the level's game loop (game.js playFrame) ----
var step_hook := Callable()        ## called with STEP at the start of every fixed step (AI.update runs there)
var kill_hook := Callable()        ## called at the end of on_kill(r): the rest of game.js onKill (XP, gems, drops)
var dmg_mul_hook := Callable()     ## IB.WeaponDrops.dmgMul(id): the gun's tier x level multiplier
var external_hitstop := false      ## the level counts G.hitstop down and sets `frozen` (game.js frame: dt = 0)
var frozen := false                ## hit-stop: the simulation dt is 0 this frame (the pose keeps the raw dt)

# ---- legacy (HUD, loot, cards, tests) ----
var defs := {}                     # id -> weapon def (loot code swaps in defs with attachments applied)
var loadout: Array[String] = []
var slot_max := 2
var grenade_id := "frag"
var melee_id := "dagger"
var grenades := 3
var sim_input := false             # tests drive fire() / reload() directly
var rng := RandomNumberGenerator.new()
var dmg_mul := 1.0
var reload_mul := 1.0
var mag_mul := 1.0
var rof_mul := 1.0
var override_def := {}             # while piloting BOLT: the mech cannon replaces the gun in hand
var _bolt_cool := 0.0
var _sim_aim := false

var cur: String:
	get: return str(ws["cur"]) if (not ws.is_empty() and ws["cur"] != null) else (str(ws["pending"]) if (not ws.is_empty() and ws.get("pending") != null) else "")
	set(v):
		if v == "" and not ws.is_empty():
			_force_reequip = true
var guns: Dictionary:
	get: return ws["guns"] if not ws.is_empty() else {}
var aiming: bool:
	get: return bool(p.get("aiming", false))
	set(v): _sim_aim = v
var ads: float:
	get: return float(ws["aim"]) if not ws.is_empty() else 0.0
	set(v):
		if not ws.is_empty():
			ws["aim"] = v
			ws["vm"]["ads"] = v
var cool: float:
	get: return maxf(0.0, float(ws["next"])) if not ws.is_empty() else 0.0
	set(v):
		if not ws.is_empty():
			ws["next"] = v
var reloading: float:
	get: return maxf(0.0001, float(ws["reloadT"]) - float(ws["t"])) if (not ws.is_empty() and ws["state"] == "reload") else 0.0
var recoil_pitch: float:
	get: return rad_to_deg(float(ws["recoilP"])) if not ws.is_empty() else 0.0
var _force_reequip := false


func _ready() -> void:
	defs = InkWeapons.data().duplicate()
	rng.randomize()


func setup(pl: CharacterBody3D, camera: Camera3D, viewmodel: Node3D, ids: Array, level := 1) -> void:
	player = pl
	cam = camera
	vm = viewmodel as InkWeapons
	slot_max = 3 if level >= 10 else 2
	WeaponsEnv.space = pl
	projectiles = InkProjectiles.new()
	throwables = InkThrowables.new()
	launchers = InkLaunchers.new()
	for n: Node3D in [projectiles, throwables, launchers]:
		n.top_level = true
		add_child(n)
	throwables.projectiles = projectiles
	gear = InkGear.new()
	vm.rand = func() -> float: return rng.randf()
	vm.set_meta("projectiles", projectiles)
	vm.tier_of = func(id: String) -> String: return str((slot["gunTier"] as Dictionary).get(id, "gray"))
	vm.roll_of = func(id: String) -> Variant: return (slot["gunRoll"] as Dictionary).get(id)
	vm.launcher_mag_of = launchers.mag_of
	vm.boom_on_fire = _boom_on_fire
	ws = vm.create([], {})
	launchers.W = vm
	launchers.ws = ws
	launchers.slot = slot
	launchers.bank = bank
	gear.W = vm
	gear.ws = ws
	gear.on_kill_cb = on_kill
	WeaponsEnv.hurt = func(src: Variant, dmg: float) -> void:
		if player != null and player.has_method("take_damage"):
			player.call("take_damage", dmg, src if src is Node else null)
	loadout.clear()
	for id in ids:
		give(str(id))
	if not loadout.is_empty():
		vm.equip(ws, loadout[0], true)
	# casings and effects that live in the viewmodel scene
	WeaponsEnv.call_cls("Boom", "init_casings", [vm.get_parent()])
	ammo_changed.emit()


func def(id := "") -> Dictionary:
	if id == "" and not override_def.is_empty():
		return override_def
	if id == "":
		var g: Variant = vm.current(ws) if vm != null else null
		return g["def"] if g != null else {}
	return defs.get(id, {})


func mag_size(d: Dictionary) -> int:
	return int(vm.mag_size(ws, d)) if (vm != null and d.has("mag") and d.get("mag") != null) else 0


func mag() -> int:
	var g: Variant = vm.current(ws) if vm != null else null
	return int(g["mag"]) if g != null else 0


func reserve() -> int:
	var g: Variant = vm.current(ws) if vm != null else null
	if g == null:
		return 0
	var r := InkWeapons.get_reserve(ws, g)
	return 999 if is_inf(r) else int(r)


## a gun joins the loadout (the gun in hand is replaced when the slots are full), a melee weapon the melee rack,
## a frag can the belt
func give(id: String) -> void:
	if not defs.has(id):
		return
	var d: Dictionary = defs[id]
	if d.get("cls") == "melee":
		melee_id = id
		if not (slot["melee"] as Array).has(id):
			(slot["melee"] as Array).append(id)
		slot["meleeSel"] = id
		return
	if d.get("fire") == "throw":
		grenade_id = id
		return
	if not vm.playable(id):
		return
	if not (slot["arsenal"] as Array).has(id):
		(slot["arsenal"] as Array).append(id)
		if InkGunLevel.is_launcher(d):
			launchers.on_acquire(id, true)
	if loadout.has(id):
		return
	if loadout.size() < slot_max:
		loadout.append(id)
	elif cur != "" and loadout.has(cur):
		loadout[loadout.find(cur)] = id
	else:
		return
	_apply_loadout()


func _apply_loadout() -> void:
	ws["fx"]["magMul"] = mag_mul
	var keep: Variant = ws["cur"]
	vm.set_loadout(ws, loadout, bank)
	for id: String in loadout:
		if ws["guns"].has(id) and defs.has(id):
			ws["guns"][id]["def"] = defs[id]
			defs[id]["id"] = id
	if keep != null and not loadout.has(keep) and not loadout.is_empty() and ws["cur"] == null:
		vm.equip(ws, loadout[0], true)
	launchers.settle()


func switch_to(id: String) -> void:
	if not loadout.has(id):
		return
	if not ws["guns"].has(id) or _force_reequip:
		_apply_loadout()
	_force_reequip = false
	if ws["cur"] == null:
		vm.equip(ws, id, true)
	else:
		vm.equip(ws, id)
	ammo_changed.emit()


func cycle(step: int) -> void:
	vm.cycle(ws, step)
	ammo_changed.emit()


func _unhandled_input(e: InputEvent) -> void:
	if sim_input or Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		return
	if e is InputEventMouseMotion:
		_look += (e as InputEventMouseMotion).relative
		return
	for i in 3:
		if e.is_action_pressed("weapon_%d" % (i + 1)):
			_press["slot"] = i + 1
	for a: String in ["weapon_next", "weapon_prev", "reload", "grenade", "melee", "fire", "debug_next_gun", "debug_prev_gun"]:
		if InputMap.has_action(a) and e.is_action_pressed(a):
			_press[a] = true


## Test helper: replace the gun in hand with the next one in Inkbolt's weapon order.
func debug_swap(step: int) -> void:
	var guns_only: Array = []
	for id: String in defs:
		if vm.playable(id):
			guns_only.append(id)
	if guns_only.is_empty() or cur == "":
		return
	var i := (guns_only.find(cur) + step + guns_only.size()) % guns_only.size()
	var nid: String = guns_only[i]
	while loadout.has(nid) and nid != cur:
		i = (i + step + guns_only.size()) % guns_only.size()
		nid = guns_only[i]
	loadout[loadout.find(cur)] = nid
	_apply_loadout()
	vm.equip(ws, nid)
	ammo_changed.emit()


# the player as weapons.js reads it, from the body
func _read_player(dt: float) -> void:
	var v := player.velocity
	var on_floor := player.is_on_floor()
	var sliding: bool = str(player.get("state")) == "slide"
	var hs := Vector2(v.x, v.z).length()
	# player.js: the bob phase is the distance moved on the ground (x 1.15)
	if on_floor and hs > 1.0 and not sliding:
		_bob_t += dt * hs * 1.15
	var pb: Variant = player.get("bob_t")
	p["x"] = player.global_position.x
	p["y"] = player.global_position.y
	p["z"] = player.global_position.z
	p["vx"] = v.x
	p["vy"] = v.y
	p["vz"] = v.z
	p["yaw"] = player.global_rotation.y
	p["onGround"] = on_floor
	p["sliding"] = sliding
	p["sprinting"] = bool(player.get("sprinting")) if player.get("sprinting") != null else false
	p["moving"] = hs > 0.8
	p["bobT"] = float(pb) if pb != null else _bob_t
	p["alive"] = float(player.get("hp")) > 0.0 if player.get("hp") != null else true


func _sync_legacy() -> void:
	var fx: Dictionary = ws["fx"]
	fx["rateMul"] = rof_mul
	fx["reloadMul"] = reload_mul
	if float(fx.get("magMul", 1.0)) != mag_mul:
		fx["magMul"] = mag_mul
	for id: String in ws["guns"]:
		var g: Dictionary = ws["guns"][id]
		# a def swapped in by the loot code (attachments applied)
		if defs.has(id) and not is_same(defs[id], g["def"]) and not g["def"].has("adsDist"):
			defs[id]["id"] = id
			g["def"] = defs[id]
		# code that wrote g.reserve directly (ammo boxes): into the shared pool; then the field mirrors the pool
		if g.has("_seen") and float(g["reserve"]) != float(g["_seen"]):
			InkWeapons.set_reserve(ws, g, float(g["reserve"]))
		var r := InkWeapons.get_reserve(ws, g)
		g["reserve"] = 9999.0 if is_inf(r) else r
		g["_seen"] = g["reserve"]


## one game.js frame (Inkbolt runs the weapons per rendered frame with the raw dt)
func _process(dt: float) -> void:
	if vm == null or ws.is_empty() or player == null:
		return
	dt = minf(dt, 0.1)   # game.js frame(): dtRaw = min(0.1, elapsed)
	t_all += dt
	_read_player(dt)
	_sync_legacy()
	var captured := Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and not sim_input
	var alive: bool = p["alive"]
	if not external_hitstop:
		hitstop = maxf(0.0, hitstop - dt)
	var raw_dt := dt
	if frozen:
		dt = 0.0   # game.js frame(): while G.hitstop > 0 the play frame runs with dt = 0 (W.pose keeps dtRaw)
	# weapon switching / actions (game.js frame)
	if alive and override_def.is_empty():
		if _press.has("slot") and int(_press["slot"]) <= loadout.size():
			vm.equip(ws, loadout[int(_press["slot"]) - 1])
		if _press.has("weapon_next"):
			vm.cycle(ws, 1)
		if _press.has("weapon_prev"):
			vm.cycle(ws, -1)
		if _press.has("reload"):
			vm.reload(ws)
		# V: strike with the melee weapon (a shove until one is picked up); G: throw a frag can
		if _press.has("melee"):
			melee()
		if _press.has("grenade"):
			throw_grenade()
		if _press.has("debug_next_gun") or _press.has("debug_prev_gun"):
			debug_swap(1 if _press.has("debug_next_gun") else -1)
	# fixed-step simulation of the things in flight
	_acc += dt
	var steps := 0
	var actx := {"player": p, "onKill": on_kill, "hurt": WeaponsEnv.hurt, "source": player}
	while _acc >= STEP and steps < 4:
		_acc -= STEP
		steps += 1
		if step_hook.is_valid():
			step_hook.call(STEP)
		throwables.update(STEP)
		launchers.update(STEP, actx)
		projectiles.update(STEP, actx)
	if _acc > STEP * 4.0:
		_acc = 0.0
	run["time"] = float(run["time"]) + dt
	launchers.run_time = run["time"]
	launchers.game_player = p
	gear.player = p if gear.player.is_empty() else gear.player
	# weapons
	var fire_held := captured and Input.is_action_pressed("fire") and alive
	var inp := {"fire": fire_held, "firePressed": captured and _press.has("fire") and alive, "aim": (captured and Input.is_action_pressed("aim") and alive) or (sim_input and _sim_aim)}
	if not override_def.is_empty():
		_bolt_cannon(dt, inp)
		inp = {"fire": false, "firePressed": false, "aim": false}
	var mag0 := mag()
	var st0: String = ws["state"]
	vm.update(ws, dt, _ctx(inp))
	if mag() != mag0 or ws["state"] != st0:
		ammo_changed.emit()
	gear.update(raw_dt)
	if not override_def.is_empty():
		ws["hidden"] = true   # piloting BOLT: no gun in the hands
	# FOV: aim zoom, plus a small widen at sprint and a kick while sliding
	var cw: Variant = vm.current(ws)
	var aim_zoom: float = (1.0 / float(cw["def"]["scopeZoom"]) if InkWeapons.truthy(cw["def"].get("scopeZoom")) else InkWeapons.nz(cw["def"].get("aimZoom"), 0.85)) if cw != null else 0.85
	fov_kick += ((0.1 if p["sliding"] else (0.05 if p["sprinting"] else 0.0)) - fov_kick) * minf(1.0, raw_dt * 8.0)
	var target_mul: float = (1.0 + (aim_zoom - 1.0) * float(ws["aim"])) * (1.0 + fov_kick)
	if absf(target_mul - fov_mul) > 0.002:
		fov_mul = target_mul
	if cam != null:
		# R.applyFov: the HORIZONTAL fov (100) is scaled, then converted; "ads_zoom" is the same as a factor on the
		# vertical fov the player code keeps; "fov_mul" scales the look sensitivity (game.js sens * zoomScale)
		var aspect := 16.0 / 9.0
		var vp := cam.get_viewport()
		if vp != null:
			var sz := vp.get_visible_rect().size
			aspect = sz.x / maxf(1.0, sz.y)
		cam.set_meta("ads_zoom", InkLook.vfov(100.0 * fov_mul, aspect) / InkLook.vfov(100.0, aspect))
		cam.set_meta("fov_mul", fov_mul)
		# camera recoil (game.js: camera.rotation = pitch + recoilP, yaw + recoilY), on top of the player's own look
		shake = maxf(0.0, shake - raw_dt * 2.5)
		var co: Variant = player.get("cam_offset")   # player.gd: shake, trauma, landing kick, death tip
		var off: Vector2 = co if co is Vector2 else Vector2.ZERO
		cam.rotation.x = float(ws["recoilP"]) + off.x
		cam.rotation.y = float(ws["recoilY"]) + off.y
	# render side
	throwables.sync(t_all)
	launchers.sync(raw_dt, t_all, cam)
	vm.portrait = false
	vm.pose(ws, raw_dt, p, _look.x, _look.y, head_bob, t_all)
	_look = Vector2.ZERO
	_press.clear()


func _ctx(inp: Dictionary) -> Dictionary:
	return {"player": p, "cam": cam, "input": inp, "shoot": shoot, "melee": melee_hit, "onThrow": throw_frag,
		"rocket": launchers.fire, "torpedo": launchers.torpedo,
		"onFire": func(d: Dictionary) -> void:
			if shake_setting and (d["cls"] == "smg" or d["cls"] == "rifle"):
				shake = maxf(shake, 0.15)
			fired.emit(str(d.get("id", "")))}


## boom.js onFire reads the EJECT socket of the gun in hand (viewmodel-scene space)
func _boom_on_fire(s: Dictionary, d: Dictionary) -> void:
	var m: Dictionary = vm.models.get(s["cur"], {})
	if not m.is_empty():
		var ej: Node3D = (m["mesh"] as Node3D).get_node_or_null("WPN_" + str(m["key"]) + "_EJECT")
		var vm_cam := vm.get_parent() as Node3D
		if ej != null and vm_cam != null and ej.is_inside_tree():
			s["eject"] = vm_cam.global_transform.affine_inverse() * ej.global_position
		else:
			s.erase("eject")
	s["vm_visible"] = vm.visible
	WeaponsEnv.boom("on_fire", [s, d])


func _up(id: String) -> float:
	return InkWeapons.nz((slot["upgrades"] as Dictionary).get(id), 0.0)


func _wd_mul(id: Variant) -> float:
	if dmg_mul_hook.is_valid():
		return float(dmg_mul_hook.call(id))
	var v: Variant = WeaponsEnv.call_cls("WeaponDrops", "dmg_mul", [id])
	return float(v) if v != null else 1.0


# ---------------- combat glue (game.js shoot) ----------------
func shoot(origin: Vector3, dir: Vector3, d: Dictionary, _k: int = 0) -> void:
	run["shots"] = int(run["shots"]) + 1
	var wh: Variant = WeaponsEnv.ray(origin, dir, 200.0)
	var wt: float = float(WeaponsEnv.bf(wh, "t", 200.0)) if wh != null else 200.0
	var rh: Variant = WeaponsEnv.raycast(origin, dir, wt)
	var end_t: float = rh["t"] if rh != null else wt
	var crit_rng := InkRng.from_seq([rng.randf()])
	# piercing guns (Needle, Railspike): the round goes on through each robot it hits, weaker each time
	if rh != null and InkWeapons.nz(d.get("pierce"), 0.0) > 0.0:
		var skip: Array = [rh["robot"]]
		var mul := 1.0
		for pi in int(d["pierce"]):
			var nx: Variant = WeaponsEnv.raycast(origin, dir, wt, skip)
			if nx == null:
				break
			mul *= InkWeapons.nz(d.get("pierceMul"), 0.7)
			var hr: Variant = nx["robot"]
			skip.append(hr)
			var res2: Dictionary = InkDamage.hit({"weapon": d, "dist": nx["t"], "zone": nx["zone"], "dmgLevel": _up("dmg"), "coreLevel": _up("core"), "critLevel": _up("crit"), "rng": InkRng.from_seq([rng.randf()])})
			var pd: float = float(res2["damage"]) * mul * dmg_mul
			var e: Vector3 = origin + dir * float(nx["t"])
			var pk := _damage(hr, pd, {"kx": dir.x * 3.0, "kz": dir.z * 3.0}, d, nx["zone"], nx["zone"] == "head", e, nx["normal"], nx["t"])
			WeaponsEnv.boom("robot_hit", [hr, e.x, e.y, e.z, dir.x, dir.y, dir.z, nx["zone"], pk])
			gear.on_hit(hr, {"damage": pd, "crit": nx["zone"] == "head"}, nx["zone"], d, pk)
	var end := origin + dir * end_t
	var mz := InkWeapons.muzzle_world(cam) if cam != null else origin
	if d["fire"] != "auto" or int(run["shots"]) % 2 == 0:
		if WeaponsEnv.boom_ready():
			WeaponsEnv.boom("tracer", [mz.x, mz.y, mz.z, end.x, end.y, end.z, d])
		elif WeaponsEnv.has("InkFX", "tracer") and bool(WeaponsEnv.cls("InkFX").get("ready")):
			WeaponsEnv.fx("tracer", [mz.x, mz.y, mz.z, end.x, end.y, end.z])
		else:
			_old_fx("tracer", [mz, end])
	WeaponsEnv.hear(p.get("x", origin.x), p.get("z", origin.z), 20.0 * InkWeapons.nz(d.get("quiet"), 1.0))   # acid muzzles are silenced
	var P := InkLook.PAL
	if rh != null:
		var r: Variant = rh["robot"]
		var zone: String = rh["zone"]
		var res: Dictionary = InkDamage.hit({"weapon": d, "dist": end_t, "zone": zone, "dmgLevel": _up("dmg"), "coreLevel": _up("core"), "critLevel": _up("crit"), "rng": crit_rng, "blinded": str(WeaponsEnv.g(r, "state", "")) == "blinded"})
		run["hits"] = int(run["hits"]) + 1
		if zone == "core" or zone == "head":
			run["coreHits"] = int(run["coreHits"]) + 1
		# Heavy Ink, the gun's tier, Dart when zoomed in (and Inkshot's run-card multiplier)
		var dmg: float = float(res["damage"]) * WeaponsEnv.skill_mul("hit_mul") * _wd_mul(d.get("id")) * (WeaponsEnv.skill_mul("dart_mul") if float(ws["aim"]) > 0.5 else 1.0) * dmg_mul
		res["damage"] = dmg
		_shot = {"ox": origin.x, "oy": origin.y, "oz": origin.z, "dx": dir.x, "dy": dir.y, "dz": dir.z, "t": rh["t"], "wt": wt, "def": d}
		var killed := _damage(r, dmg, {"kx": dir.x * 4.0, "kz": dir.z * 4.0}, d, zone, bool(res["crit"]) or zone != "body", end, rh["normal"], end_t)
		# Electrify, Stream, Ricochet, Hazard, Hydrate, Chain Reaction
		WeaponsEnv.call_cls("SkillFX", "on_hit", [r, dmg, zone, killed, end, on_kill, _shot])
		WeaponsEnv.fx("puff", [end.x, end.y, end.z, 5 if (zone == "core" or zone == "head") else 3, P["ink"], 0.12, 0.38, 2.2])
		if zone == "core" or zone == "head":
			WeaponsEnv.fx("puff", [end.x, end.y, end.z, 2, P["amber"], 0.08, 0.2, 3.0])
		WeaponsEnv.boom("robot_hit", [r, end.x, end.y, end.z, dir.x, dir.y, dir.z, zone, killed])   # sparks, chips, core pop
		if not killed:
			WeaponsEnv.hud_call("hit", ["core" if zone != "body" else "hit"])
			Sfx.play("core" if zone != "body" else "hit")
		gear.on_hit(r, res, zone, d, killed)   # damage number, acid DoT, cans
		# Warden split: a hit may split the round in two; the second half hits the nearest robot close by
		var sp: Variant = d.get("split")
		if sp is Dictionary and rng.randf() < float(sp["chance"]):
			var rp := WeaponsEnv.pos(r) if not (r is Object and not is_instance_valid(r)) else end
			var other: Variant = WeaponsEnv.nearest(rp.x, rp.z, sp["range"], func(o: Variant) -> bool: return not is_same(o, r))
			if other != null:
				var op := WeaponsEnv.pos(other)
				var sk := _damage(other, dmg, {"kx": dir.x * 2.0, "kz": dir.z * 2.0}, d, "body", false, op + Vector3(0, 0.9, 0), -dir, end_t)
				WeaponsEnv.fx("tracer", [end.x, end.y, end.z, op.x, op.y + 0.9, op.z])
				gear.on_hit(other, {"damage": dmg}, "body", d, sk)
	elif wh != null:
		var box: Variant = WeaponsEnv.bf(wh, "box")
		var n := Vector3(WeaponsEnv.bf(wh, "nx", 0.0), WeaponsEnv.bf(wh, "ny", 1.0), WeaponsEnv.bf(wh, "nz", 0.0))
		var kind := str(WeaponsEnv.bf(box, "kind", "")) if box != null else ""
		if kind == "canister" and WeaponsEnv.boom_ready():
			WeaponsEnv.boom("hit_can", [box, InkWeapons.nz(d.get("damage"), 15.0)])   # explosive canister
		elif box != null and WeaponsEnv.bf(box, "door") != null and WeaponsEnv.has("Doors", "hit"):
			WeaponsEnv.call_cls("Doors", "hit", [box, InkWeapons.nz(d.get("damage"), 15.0) * _wd_mul(d.get("id")), end.x, end.y, end.z, n.x, n.y, n.z, "player"])
		elif kind == "gate":
			WeaponsEnv.fx("puff", [end.x, end.y, end.z, 3, P["ink"], 0.1, 0.3, 1.5])
		elif WeaponsEnv.has("InkFX", "impact") and bool(WeaponsEnv.cls("InkFX").get("ready")):
			WeaponsEnv.fx("impact", [end.x, end.y, end.z, n.x, n.y, n.z, rng.randf() < 1.0 / 3.0])
		else:
			_old_fx("impact", [end, n])
		WeaponsEnv.boom("impact", [end.x, end.y, end.z, n.x, n.y, n.z, box])   # sparks / chips / dust by surface


# until the effects port is initialised in a scene, the old Fx autoload draws tracers and impacts
func _old_fx(method: String, args: Array) -> void:
	var fx: Node = get_node_or_null("/root/Fx")
	if fx != null and fx.has_method(method) and is_inside_tree():
		fx.callv(method, [get_tree().current_scene] + args)


func _damage(r: Variant, dmg: float, opts: Dictionary, d: Dictionary, zone: String, crit: bool, point: Vector3, normal: Vector3, dist: float, extra: Dictionary = {}) -> bool:
	var info := {"weapon": d.get("id", ""), "cls": d.get("cls", ""), "part": zone, "zone": zone, "crit": crit, "point": point, "normal": normal, "dist": dist, "source": player, "element": "", "splash": false, "kind": "crit" if (crit and zone == "head") else ("core" if zone == "core" else "hit"), "def": d}
	info.merge(extra, true)
	last_kill_cls = str(d.get("cls", ""))
	var killed := WeaponsEnv.damage(r, dmg, opts, on_kill, info)
	info["damage"] = dmg
	info["killed"] = killed
	hit_landed.emit(info)
	return killed


func on_kill(r: Variant) -> void:
	run["kills"] = int(run["kills"]) + 1
	WeaponsEnv.call_cls("SkillFX", "surge_kill", [])
	WeaponsEnv.hud_call("hit", ["kill"])
	if r is Node3D and is_instance_valid(r):
		Sfx.play("crunch", {"pos": (r as Node3D).global_position})
	else:
		Sfx.play("crunch", {"pos": Vector2(float(WeaponsEnv.g(r, "x")), float(WeaponsEnv.g(r, "z")))})
	launchers.on_kill(r)
	gear.on_kill()
	if kill_hook.is_valid():
		kill_hook.call(r)


func do_shove() -> void:
	var fx := -sin(float(p["yaw"]))
	var fz := -cos(float(p["yaw"]))
	var hit_any := false
	Sfx.play("shove")
	for r in WeaponsEnv.robots():
		if not WeaponsEnv.fightable(r):
			continue
		var rp := WeaponsEnv.pos(r)
		var dx: float = rp.x - float(p["x"])
		var dz: float = rp.z - float(p["z"])
		var d := sqrt(dx * dx + dz * dz)
		if d > 2.2 or (dx * fx + dz * fz) / (d if d != 0.0 else 1.0) < 0.5:
			continue
		hit_any = true
		last_kill_cls = "shove"
		WeaponsEnv.damage(r, 20.0 * InkWeapons.nz(ws["fx"].get("meleeMul"), 1.0), {"stagger": true, "kx": dx / d * 6.0, "kz": dz / d * 6.0}, on_kill, {"weapon": "shove", "cls": "melee", "source": player, "kind": "hit"})
		WeaponsEnv.fx("puff", [rp.x, 0.6, rp.z, 4, InkLook.PAL["ink"], 0.15, 0.4, 2.0])
	if hit_any:
		hitstop = 0.035
		WeaponsEnv.set_hitstop(0.035)
		WeaponsEnv.hud_call("hit", ["hit"])
		Sfx.play("hit")


# ---------------- melee hits, frag cans (game.js) ----------------
## a melee blow lands (weapons.gd calls this at the swing's 'hit' fraction): every robot in range inside the arc, in
## sight; the nearest takes the full blow, the rest x0.6 (nunchucks: all full). Katana: the third swing x comboMul.
## Dagger: x backstab on a robot that has not seen the player or is struck from behind. Voltaxe: shock DoT, then arcs
## to the nearest robots.
func melee_hit(d: Dictionary, combo: int, hit_no: int) -> int:
	var yaw: float = p["yaw"]
	var fx := -sin(yaw)
	var fz := -cos(yaw)
	var cos_arc := cos(float(d["arc"]) * PI / 360.0)
	var px: float = p["x"]; var py: float = p["y"]; var pz: float = p["z"]
	var eye := cam.global_position if cam != null else Vector3(px, py + 1.55, pz)
	var hits: Array = []
	for r in WeaponsEnv.robots():
		if not WeaponsEnv.fightable(r) or WeaponsEnv.rogue(r):
			continue
		var v := WeaponsEnv.vis(r)
		var rp := WeaponsEnv.pos(r)
		var dx := rp.x - px
		var dz := rp.z - pz
		var dist := sqrt(dx * dx + dz * dz)
		var reach := dist - float(v["radius"])
		if reach > float(d["range"]):
			continue
		if rp.y + float(v["y1"]) < py - 0.4 or rp.y + float(v["y0"]) > py + 2.4:
			continue
		if dist > 0.6 and (dx * fx + dz * fz) / dist < cos_arc:
			continue
		if not WeaponsEnv.los(Vector3(px, eye.y, pz), Vector3(rp.x, rp.y + (float(v["y0"]) + float(v["y1"])) / 2.0, rp.z)):
			continue
		var dd := dist if dist != 0.0 else 1.0
		hits.append({"r": r, "d": reach, "dx": dx / dd, "dz": dz / dd})
	hits.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["d"]) < float(b["d"]))
	var base: float = float(d["damage"]) * InkWeapons.nz(ws["fx"].get("meleeMul"), 1.0) * WeaponsEnv.skill_mul("hit_mul")
	if InkWeapons.nz(d.get("combo"), 0.0) > 1.0 and combo >= int(d["combo"]) - 1:
		base *= InkWeapons.nz(d.get("comboMul"), 1.0)
	if melee_winded:
		base *= float(MELEE_WINDED["dmg"])
	base *= _wd_mul(d.get("id")) * dmg_mul
	var landed := 0
	for i in hits.size():
		var h: Dictionary = hits[i]
		var r: Variant = h["r"]
		var dmg: float = base * (1.0 if (i == 0 or d["id"] == "nunchucks") else 0.6)
		if InkWeapons.truthy(d.get("backstab")):
			var ryaw: float = float(WeaponsEnv.g(r, "yaw", 0.0))
			var behind: bool = (sin(ryaw) * -float(h["dx"]) + cos(ryaw) * -float(h["dz"])) < -0.2   # the robot faces away from the player
			var st := str(WeaponsEnv.g(r, "state", ""))
			if not InkWeapons.truthy(WeaponsEnv.g(r, "seesPlayer", st == "combat")) or st == "idle" or behind:
				dmg *= float(d["backstab"])
		var kb: float = InkWeapons.nz(d.get("knockback"), 3.0) + (3.0 if combo == 2 else 0.0)
		var v := WeaponsEnv.vis(r)
		var rp := WeaponsEnv.pos(r)
		var hy := rp.y + (float(v["y0"]) + float(v["y1"])) / 2.0
		var at := Vector3(rp.x - float(h["dx"]) * float(v["radius"]), hy, rp.z - float(h["dz"]) * float(v["radius"]))
		var killed := _damage(r, dmg, {"stagger": InkWeapons.truthy(d.get("stagger")) or combo == 2 or d["id"] == "eaxe", "kx": float(h["dx"]) * kb, "kz": float(h["dz"]) * kb}, d, "body", false, at, Vector3(-float(h["dx"]), 0, -float(h["dz"])), float(h["d"]), {"cls": "melee"})
		last_kill_cls = "melee"
		landed += 1
		WeaponsEnv.boom("robot_hit", [r, at.x, at.y, at.z, h["dx"], 0.0, h["dz"], "body", killed])
		gear.on_hit(r, {"damage": dmg}, "body", d, killed)   # damage number
		var sh: Variant = d.get("shock")
		if sh is Dictionary and not killed:
			WeaponsEnv.status_apply(r, "shock", float(sh["dps"]), sh["dur"])
		if sh is Dictionary and i == 0:
			_chain_zap(r, dmg * float(sh["chainMul"]), sh)
	if landed > 0:
		hitstop = 0.07 if d["id"] == "eaxe" else 0.045
		WeaponsEnv.set_hitstop(hitstop)
		WeaponsEnv.hud_call("hit", ["hit"])
		Sfx.play("hit", {"pitch": 0.7 if d["id"] == "eaxe" else 1.0})
		if d["id"] == "eaxe":
			Sfx.play("boltHit")
			WeaponsEnv.add_trauma(0.25)
		else:
			WeaponsEnv.add_trauma(0.1)
		WeaponsEnv.hear(px, pz, 8.0)
	elif cam != null:
		# a swing into a wall or cover: chips and a clank
		var mv := -cam.global_transform.basis.z
		var wh: Variant = WeaponsEnv.ray(cam.global_position, mv, float(d["range"]))
		if wh != null and hit_no == 0:
			var e: Vector3 = cam.global_position + mv * float(WeaponsEnv.bf(wh, "t", 0.0))
			var n := Vector3(WeaponsEnv.bf(wh, "nx", 0.0), WeaponsEnv.bf(wh, "ny", 1.0), WeaponsEnv.bf(wh, "nz", 0.0))
			var box: Variant = WeaponsEnv.bf(wh, "box")
			if box != null and str(WeaponsEnv.bf(box, "kind", "")) == "canister" and WeaponsEnv.boom_ready():
				WeaponsEnv.boom("hit_can", [box, d["damage"]])
			elif box != null and WeaponsEnv.bf(box, "door") != null and WeaponsEnv.has("Doors", "hit"):
				WeaponsEnv.call_cls("Doors", "hit", [box, base, e.x, e.y, e.z, n.x, n.y, n.z, "melee"])
			else:
				if WeaponsEnv.has("InkFX", "impact") and bool(WeaponsEnv.cls("InkFX").get("ready")):
					WeaponsEnv.fx("impact", [e.x, e.y, e.z, n.x, n.y, n.z, false])
				else:
					_old_fx("impact", [e, n])
				WeaponsEnv.boom("impact", [e.x, e.y, e.z, n.x, n.y, n.z, box])
			Sfx.play("hit", {"pitch": 0.6, "gain": 0.6})
	return landed


func _chain_zap(src: Variant, dmg: float, sh: Dictionary) -> void:
	var sp := WeaponsEnv.pos(src) if not (src is Object and not is_instance_valid(src)) else Vector3.ZERO
	var near: Array = []
	for r in WeaponsEnv.robots():
		if WeaponsEnv.fightable(r) and not is_same(r, src) and not WeaponsEnv.rogue(r):
			var dd := Vector2(float(WeaponsEnv.g(r, "x")) - sp.x, float(WeaponsEnv.g(r, "z")) - sp.z).length()
			if dd < float(sh["chainRange"]):
				near.append({"r": r, "d": dd})
	near.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["d"]) < float(b["d"]))
	for nn: Dictionary in near.slice(0, int(sh["chain"])):
		var r: Variant = nn["r"]
		var rp := WeaponsEnv.pos(r)
		var vb := WeaponsEnv.vis(r)
		WeaponsEnv.boom("lightning", [sp.x, sp.y + 0.9, sp.z, rp.x, rp.y + (float(vb["y0"]) + float(vb["y1"])) / 2.0, rp.z])
		last_kill_cls = "melee"
		if not WeaponsEnv.damage(r, dmg, {"stagger": true}, on_kill, {"element": "shock", "cls": "melee", "kind": "shock", "source": player}):
			WeaponsEnv.status_apply(r, "shock", float(sh["dps"]), sh["dur"])


## V: strike with the melee weapon (a shove until one is picked up). A swing spends stamina and ends a sprint; out
## of stamina it is slower and weaker (game.js meleeSwing).
func melee() -> void:
	if ws.is_empty() or not override_def.is_empty():
		return
	var mid: String = melee_id if (slot["melee"] as Array).has(melee_id) else (str(slot["melee"][0]) if not (slot["melee"] as Array).is_empty() else "")
	if mid == "":
		if vm.shove(ws):
			do_shove()
		return
	if not vm.melee_ready(ws):
		return
	var d: Dictionary = defs[mid]
	var st: Variant = player.get("stamina")
	var st_max: float = InkWeapons.nz(player.get("stamina_max"), 4.0)
	var cost: float = InkWeapons.nz(d.get("stamina"), 0.15) * st_max
	melee_winded = st != null and float(st) < cost * 0.5
	ws["fx"]["meleeRate"] = float(MELEE_WINDED["rate"]) if melee_winded else 1.0
	if vm.melee_start(ws, mid):
		if st != null:
			player.set("stamina", maxf(0.0, float(st) - cost))
		if melee_winded:
			WeaponsEnv.hud_call("toast", ["Winded · slower swings", 0.9, "call"])


## G: the support hand throws a frag can over the gun in hand
func throw_grenade() -> void:
	if ws.is_empty() or not override_def.is_empty():
		return
	if grenades > 0:
		vm.throw_start(ws)
	else:
		WeaponsEnv.hud_call("toast", ["No frag cans · ammo boxes give one back", 1.4, "call"])


## the frag can leaves the support hand (the throw clip's release frame): from by the left shoulder, along the view
func throw_frag() -> void:
	if grenades <= 0 or cam == null:
		return
	grenades -= 1
	var d: Dictionary = defs[grenade_id] if defs.has(grenade_id) else defs["frag"]
	var c := cam.global_position
	var mv := -cam.global_transform.basis.z
	var yaw: float = p["yaw"]
	var rx := cos(yaw)
	var rz := -sin(yaw)
	var sp: float = InkWeapons.nz(d.get("speed"), 18.0)
	var lift: float = InkWeapons.nz(d.get("throwUp"), 4.0)
	var hp_mul: float = 1.0 + 0.2 * _up("blast")
	throwables.throw(c.x - rx * 0.25 + mv.x * 0.5, c.y - 0.1 + mv.y * 0.5, c.z - rz * 0.25 + mv.z * 0.5,
		mv.x * sp * 0.68 + float(p["vx"]) * 0.5, mv.y * sp * 0.68 + lift * 0.8, mv.z * sp * 0.68 + float(p["vz"]) * 0.5, d, hp_mul * dmg_mul)   # ~12 m on the flat
	ammo_changed.emit()


# ---------------- driving the weapons from code (tests, the old API) ----------------
## Pull the trigger once now.
func fire() -> bool:
	if ws.is_empty():
		return false
	if not override_def.is_empty():
		return _bolt_shot()
	_read_player(0.0)
	var m0 := mag()
	vm.update(ws, 0.0, _ctx({"fire": true, "firePressed": true, "aim": _sim_aim}))
	if mag() != m0:
		ammo_changed.emit()
	return mag() < m0


func reload() -> void:
	if not ws.is_empty():
		vm.reload(ws)


# BOLT: the mech cannon replaces the gun in hand (not an Inkbolt weapon: hitscan with its own cycle)
func _bolt_cannon(dt: float, inp: Dictionary) -> void:
	_bolt_cool = maxf(0.0, _bolt_cool - dt)
	if (override_def.get("fire", "") == "auto" and inp["fire"]) or inp["firePressed"]:
		_bolt_shot()


func _bolt_shot() -> bool:
	if _bolt_cool > 0.0 or cam == null:
		return false
	var d := override_def
	_bolt_cool = float(d.get("cycle", 0.2))
	var b := cam.global_transform.basis
	for i in int(d.get("pellets", 1)):
		var a := deg_to_rad(float(d.get("spreadHip", 1.0))) * sqrt(rng.randf())
		var t := rng.randf() * TAU
		shoot(cam.global_position, (-b.z + (b.x * cos(t) + b.y * sin(t)) * tan(a)).normalized(), d, i)
	ws["recoilP"] = float(ws["recoilP"]) + deg_to_rad(float(d.get("recoil", 1.0)))
	fired.emit("bolt")
	return true


func _exit_tree() -> void:
	# static hooks must not outlive this node
	WeaponsEnv.hurt = Callable()
	if WeaponsEnv.space == player:
		WeaponsEnv.space = null
