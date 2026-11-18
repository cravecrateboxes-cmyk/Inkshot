extends SceneTree
## Parity tests for the Inkbolt core port (scripts/core/ink/*.gd).
## Replays every fixture in res://tests/fixtures/*.json (generated from the JS source by tools/make_fixtures.js)
## against the GDScript port. Run:
##   godot --headless --path game -s res://tests/run_core_tests.gd [-- --verbose]
## Prints PASS/FAIL per fixture file (FAIL lines per case), then `CORE TESTS: ALL PASS` or the failure count.
## Exit code 1 on any failure.

const FIXTURE_DIR := "res://tests/fixtures/"
const EPS := 1e-9
const MAX_FAILS_SHOWN := 12

var _classes: Dictionary = {}
var _methods: Dictionary = {}  # class key -> {snake_name: [arg types]}
var _verbose: bool = false


func _init() -> void:
	_verbose = OS.get_cmdline_user_args().has("--verbose")
	InkData.parity_mode = true
	_classes = {
		"rng": InkRng, "damage": InkDamage, "loot": InkLoot, "gems": InkGems, "gunlevel": InkGunLevel, "gunskins": InkGunSkins,
		"loadout": InkLoadout, "skills": InkSkills, "upgrades": InkUpgrades, "saves": InkSaves, "data": InkData,
	}
	for key: String in _classes.keys():
		var m: Dictionary = {}
		for info: Dictionary in (_classes[key] as Script).get_script_method_list():
			var types: Array = []
			for a: Dictionary in info["args"]:
				types.append(int(a["type"]))
			m[info["name"]] = types
		_methods[key] = m

	var total_cases: int = 0
	var total_fail: int = 0
	var dir := DirAccess.open(FIXTURE_DIR)
	var names: Array = []
	for f: String in dir.get_files():
		if f.ends_with(".json"):
			names.append(f)
	names.sort()
	for f: String in names:
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(FIXTURE_DIR + f))
		if not (parsed is Dictionary):
			print("FAIL %s: cannot parse fixture" % f)
			total_fail += 1
			continue
		var mod: String = parsed["module"]
		var cases: Array = parsed["cases"]
		var fails: int = 0
		for c: Dictionary in cases:
			var msg: String = _run_case(mod, c)
			if msg == "":
				if _verbose:
					print("PASS ", c["name"])
			else:
				fails += 1
				if fails <= MAX_FAILS_SHOWN:
					print("FAIL %s: %s" % [c["name"], msg])
		total_cases += cases.size()
		total_fail += fails
		if fails == 0:
			print("PASS %s (%d cases)" % [mod, cases.size()])
		else:
			print("FAIL %s (%d of %d cases failed)" % [mod, fails, cases.size()])
	if total_fail == 0:
		print("CORE TESTS: ALL PASS (%d cases)" % total_cases)
		quit(0)
	else:
		print("CORE TESTS: %d FAILED of %d cases" % [total_fail, total_cases])
		quit(1)


# ---------------------------------------------------------------- case execution

func _run_case(mod: String, c: Dictionary) -> String:
	var args: Array = _build(c["args"])
	var fn: String = c["fn"]
	var actual: Variant
	if c.has("repeat"):
		var arr: Array = []
		for i in int(c["repeat"]):
			arr.append(_call(mod, fn, args))
		actual = arr
	else:
		actual = _call(mod, fn, args)
	if c.has("mutates"):
		var after: Array = []
		for i: Variant in c["mutates"]:
			after.append(args[int(i)])
		actual = {"ret": actual, "after": after}
	return _eq(actual, c["out"], "")


## rebuilds the tagged arguments ($rng / $weapon / $enemy / $inf)
func _build(v: Variant) -> Variant:
	if v is Array:
		var out: Array = []
		for x: Variant in v:
			out.append(_build(x))
		return out
	if v is Dictionary:
		var d: Dictionary = v
		if d.has("$rng"):
			var spec: Dictionary = d["$rng"]
			return InkRng.mulberry32(int(spec["seed"])) if spec.has("seed") else InkRng.from_seq(spec["seq"])
		if d.has("$weapon"):
			return (InkData.weapons()[d["$weapon"]] as Dictionary).duplicate(true)
		if d.has("$enemy"):
			return (InkData.enemies()[d["$enemy"]] as Dictionary).duplicate(true)
		if d.has("$inf"):
			return INF
		var o: Dictionary = {}
		for k: String in d.keys():
			o[k] = _build(d[k])
		return o
	return v


func _snake(s: String) -> String:
	var out: String = ""
	for i in s.length():
		var ch: String = s[i]
		if ch != ch.to_lower():
			out += "_" + ch.to_lower()
		else:
			out += ch
	return out


const OVERRIDES := {
	"rng": {"range": "range_f", "int": "int_range"},
	"gunskins": {"name": "gun_name"},
}


func _call(mod: String, fn: String, args: Array) -> Variant:
	match mod + "." + fn:
		"rng.mulberryN":
			var r: InkRng = InkRng.mulberry32(int(args[0]))
			var out: Array = []
			for i in int(args[1]):
				out.append(r.next_float())
			return out
		"loot.applyModsView":
			return _apply_mods_view(args[0], args[1] if args[1] is Dictionary else {})
		"loot.shieldSim":
			return _shield_sim(args[0], args[1])
		"loot.gearSim":
			return _gear_sim(args[0], args[1])
		"saves.storeSim":
			return _store_sim(args[0])
		"loadout.reserveCapMul":
			return InkLoadout.reserve_cap(args[0], float(args[1]))
		"loadout.ammoFullMul":
			return InkLoadout.ammo_full(args[0], float(args[1]))
		"gunlevel.rocketCapMul":
			return InkGunLevel.rocket_cap(args[0], float(args[1]))
	var name: String = (OVERRIDES.get(mod, {}) as Dictionary).get(fn, _snake(fn))
	var types: Array = (_methods[mod] as Dictionary).get(name, [])
	var conv: Array = []
	for i in args.size():
		var a: Variant = args[i]
		if typeof(a) == TYPE_FLOAT and i < types.size() and types[i] == TYPE_INT:
			a = int(a)
		conv.append(a)
	return (_classes[mod] as Script).callv(name, conv)


func _apply_mods_view(def: Dictionary, mods: Dictionary) -> Dictionary:
	var d: Dictionary = InkLoot.apply_mods(def, mods)
	var o: Dictionary = {}
	for k: String in ["recoil", "recoilH", "spreadHip", "spreadAim", "aimZoom", "optic", "acid", "acidDur", "quiet", "can", "mag", "reload", "damage"]:
		o[k] = d.get(k)
	var mk: Array = (d["mods"] as Dictionary).keys()
	mk.sort()
	o["modKeys"] = mk
	return o


func _shield_sim(item: Variant, steps: Array) -> Dictionary:
	var st: Variant = InkLoot.shield_state(item)
	var res: Array = []
	for s: Dictionary in steps:
		match s["op"]:
			"absorb":
				res.append(InkLoot.absorb(st, float(s["dmg"])))
			"tick":
				res.append(InkLoot.tick_shield(st, float(s["dt"])))
			_:
				res.append(InkLoot.shield_kill(st))
	return {"res": res, "state": st}


func _gear_sim(gear: Dictionary, steps: Array) -> Dictionary:
	var res: Array = []
	var weapons: Dictionary = InkData.weapons()
	for s: Dictionary in steps:
		match s["op"]:
			"add":
				res.append(InkLoot.add_item(gear, s["item"], float(s["cap"]) if s.get("cap") != null else -1.0))
			"attach":
				res.append(InkLoot.attach(gear, s["wid"], weapons[s["wid"]], s["id"]))
			"detach":
				res.append(InkLoot.detach(gear, s["wid"], s["slot"]))
			"discard":
				res.append(InkLoot.discard(gear, s["id"]))
			"equip":
				res.append(InkLoot.equip_worn(gear, s["slot"], s["id"]))
			"prune":
				InkLoot.prune(gear, s["owned"])
				res.append(null)
			"weaponItems":
				res.append(InkLoot.weapon_items(gear, s["wid"]))
			"attachedTo":
				res.append(InkLoot.attached_to(gear, s["id"]))
			"wornSlot":
				res.append(InkLoot.worn_slot(gear, s["id"]))
			"worn":
				res.append(InkLoot.worn(gear, s["slot"]))
			"find":
				res.append(InkLoot.find(gear, s["id"]))
	return {"res": res, "gear": gear}


func _store_sim(steps: Array) -> Array:
	var be: Dictionary = {}
	var res: Array = []
	var now: float = 0.0
	for s: Dictionary in steps:
		match s["op"]:
			"set":
				be[s["key"]] = s["raw"]
				res.append(null)
			"save":
				now = float(s["now"])
				var r: Variant = InkSaves.save_slot(be, s["slot"], now)
				res.append("throws" if r == null else r)
			"load":
				res.append(InkSaves.load_slot(be, s["id"]))
			"listSlots":
				res.append(InkSaves.list_slots(be))
			"freeSlot":
				res.append(InkSaves.free_slot(be))
			"newest":
				res.append(InkSaves.newest(be))
			"loadSettings":
				res.append(InkSaves.load_settings(be))
			"saveSettings":
				res.append(InkSaves.save_settings(be, s["s"]))
			"remove":
				InkSaves.remove_slot(be, int(s["id"]))
				res.append(null)
			"resetAll":
				InkSaves.reset_all(be)
				res.append(null)
			"get":
				res.append(JSON.parse_string(be[s["key"]]) if be.has(s["key"]) else null)
			"keys":
				var ks: Array = be.keys()
				ks.sort()
				res.append(ks)
	return res


# ---------------------------------------------------------------- comparison

func _short(v: Variant) -> String:
	var s: String = JSON.stringify(v) if (v is Dictionary or v is Array) else str(v)
	return s if s.length() <= 140 else s.substr(0, 140) + "..."


## "" when equal, else a description of the first difference
func _eq(a: Variant, e: Variant, path: String) -> String:
	if e == null:
		# JS null / undefined: the port may use "", {}, -1 or null for "nothing"
		if a == null or (a is String and a == "") or (a is Dictionary and (a as Dictionary).is_empty()) or ((typeof(a) == TYPE_INT or typeof(a) == TYPE_FLOAT) and float(a) == -1.0):
			return ""
		return "%s: expected null, got %s" % [path, _short(a)]
	if e is String:
		if (e == "Infinity" or e == "-Infinity") and (typeof(a) == TYPE_FLOAT):
			return "" if (is_inf(a) and (a > 0) == (e == "Infinity")) else "%s: expected %s, got %s" % [path, e, _short(a)]
		if e == "NaN" and typeof(a) == TYPE_FLOAT:
			return "" if is_nan(a) else "%s: expected NaN, got %s" % [path, _short(a)]
		if (a is String or a is StringName) and str(a) == e:
			return ""
		return "%s: expected \"%s\", got %s" % [path, e, _short(a)]
	if typeof(e) == TYPE_BOOL:
		return "" if (typeof(a) == TYPE_BOOL and a == e) else "%s: expected %s, got %s" % [path, e, _short(a)]
	if typeof(e) == TYPE_FLOAT or typeof(e) == TYPE_INT:
		if typeof(a) != TYPE_FLOAT and typeof(a) != TYPE_INT:
			return "%s: expected number %s, got %s" % [path, _short(e), _short(a)]
		var fa: float = a
		var fe: float = e
		if absf(fa - fe) <= EPS * maxf(1.0, maxf(absf(fa), absf(fe))):
			return ""
		return "%s: expected %s, got %s" % [path, _short(e), _short(a)]
	if e is Array:
		if not (a is Array):
			return "%s: expected array, got %s" % [path, _short(a)]
		if (a as Array).size() != (e as Array).size():
			return "%s: array size expected %d, got %d (%s)" % [path, (e as Array).size(), (a as Array).size(), _short(a)]
		for i in (e as Array).size():
			var m: String = _eq(a[i], e[i], "%s[%d]" % [path, i])
			if m != "":
				return m
		return ""
	if e is Dictionary:
		if not (a is Dictionary):
			return "%s: expected object, got %s" % [path, _short(a)]
		var ad: Dictionary = a
		var ed: Dictionary = e
		for k: String in ed.keys():
			var m: String = _eq(ad.get(k), ed[k], "%s.%s" % [path, k])
			if m != "":
				return m
		for k: Variant in ad.keys():
			if not ed.has(str(k)) and ad[k] != null and not (ad[k] is String and ad[k] == "") and not (ad[k] is Dictionary and (ad[k] as Dictionary).is_empty()):
				return "%s: unexpected key %s = %s" % [path, str(k), _short(ad[k])]
		return ""
	return "%s: unsupported expected type" % path
