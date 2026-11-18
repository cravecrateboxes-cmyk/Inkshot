class_name InkGunLevel
extends RefCounted
## Gun levels, launcher rolls and the rocket ammo director (core/gunlevel.js). Pure.
## defs / slots / st are plain Dictionaries; rng is an InkRng. JS `null` returns are null.

const STEP := 0.055
const CATCHUP := 4.0
const MAX_LEVEL := 50.0
const LAUNCHER_LEVEL := 14
const LAUNCHER_DROP := {"soldier": 0.012, "other": 0.0016}
const LAUNCHER_TIERS := {"gray": 50.0, "green": 28.0, "blue": 15.0, "purple": 5.5, "orange": 1.5}
const RACK_LAUNCHER := 0.03
const ROCKET := {"cap": 16.0, "start": 6.0, "carriedTarget": 0.7, "packTarget": 0.3, "useWindow": 90.0, "useFull": 6.0, "maxChance": 0.5,
	"pity": 3.0, "budgetPerSoldier": 0.27, "minBudget": 14.0, "dropWeight": {"soldier": 4, "grenadier": 4, "rocketeer": 4, "blader": 1}, "torpedoCapMul": 1.5}


static func _n(d: Variant, key: String, default: float = 0.0) -> float:
	if not (d is Dictionary):
		return default
	var v: Variant = (d as Dictionary).get(key)
	if v == null:
		return default
	return float(v)


static func _tn(d: Variant, key: String) -> bool:
	return _n(d, key) != 0.0


static func _clamp(x: float, a: float, b: float) -> float:
	return a if x < a else (b if x > b else x)


# ---------------- gun levels ----------------

static func mul(level: Variant) -> float:
	var l: float = float(level) if InkData.truthy(level) else 1.0
	return 1.0 + STEP * (_clamp(InkData.js_round(l), 1.0, MAX_LEVEL) - 1.0)


static func effective(own: float, player_lv: float, plan_lv: float) -> float:
	var pl: float = player_lv if player_lv != 0.0 else 1.0
	var ref: float = minf(pl, plan_lv if plan_lv != 0.0 else pl)
	var o: float = InkData.js_round(own if own != 0.0 else 1.0)
	return _clamp(maxf(o, ref - CATCHUP), 1.0, MAX_LEVEL)


static func power(tier_mul: float, level: float) -> float:
	return (tier_mul if tier_mul != 0.0 else 1.0) * mul(level)


static func default_level(highest: Variant) -> float:
	return _clamp(InkData.js_round(float(highest) if InkData.truthy(highest) else 0.0), 1.0, MAX_LEVEL)


## give every arsenal gun without a level one (saves migrate, game level start); returns the slot
static func fill(slot: Variant) -> Variant:
	if not (slot is Dictionary):
		return slot
	var s: Dictionary = slot
	if not (s.get("gunLevel") is Dictionary):
		s["gunLevel"] = {}
	var d: float = default_level(_n(s, "highest"))
	var ars: Variant = s.get("arsenal")
	for id: Variant in (ars if ars is Array else []):
		var v: Variant = (s["gunLevel"] as Dictionary).get(id)
		if not (typeof(v) == TYPE_FLOAT or typeof(v) == TYPE_INT) or not (float(v) >= 1.0):
			(s["gunLevel"] as Dictionary)[id] = d
	if not (s.get("gunRoll") is Dictionary):
		s["gunRoll"] = {}
	var r: Variant = s.get("rockets")
	if not (typeof(r) == TYPE_FLOAT or typeof(r) == TYPE_INT) or not (float(r) >= 0.0):
		s["rockets"] = 0
	return s


# ---------------- launchers ----------------

static func is_launcher(def: Variant) -> bool:
	return def is Dictionary and (def as Dictionary).get("ammo") == "rocket"


static func launchers() -> Array:
	var out: Array = []
	var w: Dictionary = InkData.weapons()
	for k: String in w.keys():
		if is_launcher(w[k]):
			out.append(k)
	return out


static func element(id: String) -> Dictionary:
	var e: Dictionary = InkData.launcher_elements()
	return e[id] if e.has(id) else e["none"]


## a fresh launcher's roll: {mag, elem} (elem 'none' for launchers without elements)
static func roll_launcher(def: Dictionary, rng: InkRng) -> Dictionary:
	var r: Array = def["magRoll"] if def.get("magRoll") != null else [def["mag"], def["mag"]]
	var mag: float = float(r[0]) + floorf(rng.next_float() * (float(r[1]) - float(r[0]) + 1.0))
	var elem: String = "none"
	if InkData.truthy(def.get("elements")):
		var e: Dictionary = InkData.launcher_elements()
		var tot: float = 0.0
		for k: String in e.keys():
			tot += _n(e[k], "weight")
		var x: float = rng.next_float() * tot
		for k: String in e.keys():
			x -= _n(e[k], "weight")
			if x < 0.0:
				elem = k
				break
	return {"mag": _clamp(mag, float(r[0]), float(r[1])), "elem": elem}


## a Wyrmforged gun's roll: {mag, mult}
static func wyrm_roll(def: Dictionary, player_lv: float, rng: InkRng) -> Dictionary:
	var r: Dictionary = def["wyrm"]
	var pl: float = InkData.js_round(player_lv)
	var lv_f: float = (_clamp(pl if pl != 0.0 else 1.0, 1.0, 30.0) - 1.0) / 29.0
	var rm: Array = r["mag"]
	var mag: float = InkData.js_round(float(rm[0]) + (float(rm[1]) - float(rm[0])) * _clamp(0.6 * rng.next_float() + 0.4 * lv_f, 0.0, 1.0))
	var mult: Array = r["mult"]
	return {"mag": mag, "mult": mult[0] if rng.next_float() < 0.5 else mult[1]}


## a gun with a rolled magazine range (def.magRange): {mag}, uniform over the range
static func roll_mag_range(def: Dictionary, rng: InkRng) -> Dictionary:
	var r: Array = def["magRange"]
	return {"mag": InkData.js_round(float(r[0]) + (float(r[1]) - float(r[0])) * rng.next_float())}


static func fix_mag_range(def: Dictionary, roll: Variant = null) -> Dictionary:
	var r: Array = def["magRange"]
	var m: float = _n(roll, "mag")
	return {"mag": _clamp(InkData.js_round(m if m != 0.0 else float(r[0])), float(r[0]), float(r[1]))}


static func fix_wyrm(def: Dictionary, roll: Variant = null) -> Dictionary:
	var r: Dictionary = def["wyrm"]
	var rm: Array = r["mag"]
	var mult: Array = r["mult"]
	var m: float = _n(roll, "mag")
	return {"mag": _clamp(InkData.js_round(m if m != 0.0 else float(rm[0])), float(rm[0]), float(rm[1])),
		"mult": mult[1] if _n(roll, "mult") == float(mult[1]) else mult[0]}


static func fix_roll(def: Dictionary, roll: Variant = null) -> Dictionary:
	var r: Array = def["magRoll"] if def.get("magRoll") != null else [def["mag"], def["mag"]]
	var m: float = _n(roll, "mag")
	var elem: String = "none"
	if InkData.truthy(def.get("elements")) and roll is Dictionary and (roll as Dictionary).get("elem") != null \
			and InkData.launcher_elements().has((roll as Dictionary)["elem"]):
		elem = str((roll as Dictionary)["elem"])
	return {"mag": _clamp(InkData.js_round(m if m != 0.0 else float(def["mag"])), float(r[0]), float(r[1])), "elem": elem}


## power of a gun for "is this pickup better": tier x level, launchers x (mag / base mag)^0.35
static func score(def: Dictionary, tier_mul: float, level: float, roll: Variant = null) -> float:
	var p: float = power(tier_mul, level)
	if is_launcher(def) and roll is Dictionary:
		var rm: float = _n(roll, "mag")
		p *= pow((rm if rm != 0.0 else float(def["mag"])) / float(def["mag"]), 0.35)
	return p


static func display_name(def: Variant, roll: Variant = null) -> String:
	if not (def is Dictionary):
		return ""
	var d: Dictionary = def
	var e: Variant = element(str((roll as Dictionary).get("elem"))) if InkData.truthy(d.get("elements")) and roll is Dictionary else null
	if not (e is Dictionary) or str((e as Dictionary).get("name", "")) == "":
		return str(d["name"])
	var p: PackedStringArray = str(d["name"]).split(" ")
	var rest: String = " ".join(p.slice(1)) if p.size() > 1 else str(d["name"])
	return str((e as Dictionary)["name"]) + " " + rest


## chance that a player kill on campaign level L drops a launcher
static func launcher_drop_chance(type: String, level: float) -> float:
	if level < float(LAUNCHER_LEVEL):
		return 0.0
	if type == "soldier" or type == "grenadier" or type == "rocketeer":
		return LAUNCHER_DROP["soldier"]
	return LAUNCHER_DROP["other"]


# ---------------- rocket ammo director ----------------

## the rocket pool's cap: the Torpedo skill adds 50% (ammo_mul: IB.AMMO_MUL, x from player LV 20)
static func rocket_cap(torpedo: bool = false, ammo_mul: float = 1.0) -> float:
	return InkData.js_round(float(ROCKET["cap"]) * (float(ROCKET["torpedoCapMul"]) if torpedo else 1.0) * ammo_mul)


static func rocket_drop_weight(type: String) -> float:
	return float((ROCKET["dropWeight"] as Dictionary).get(type, 0))


## st: {owned, carried, ammo, pending, used, per, cap?} -> 0..1
static func rocket_need(st: Variant) -> float:
	if not (st is Dictionary):
		return 0.0
	var s: Dictionary = st
	var cap: float = _n(s, "cap") if _tn(s, "cap") else float(ROCKET["cap"])
	if not InkData.truthy(s.get("owned")):
		return 0.0
	var have: float = _n(s, "ammo") + _n(s, "pending")
	if have >= cap:
		return 0.0
	var carried: bool = InkData.truthy(s.get("carried"))
	var target: float = cap * (float(ROCKET["carriedTarget"]) if carried else float(ROCKET["packTarget"]))
	if have >= target:
		return 0.0
	var need: float = 1.0 - have / target
	var use: float = _clamp(_n(s, "used") / float(ROCKET["useFull"]), 0.0, 1.0)
	need *= (0.55 + 0.45 * use) if carried else 0.5
	return _clamp(need, 0.0, 1.0)


static func rocket_budget(soldiers: float) -> float:
	return maxf(float(ROCKET["minBudget"]), InkData.js_round(soldiers * float(ROCKET["budgetPerSoldier"])))


## one soldier kill: rockets in the crate it drops (0 = none)
static func rocket_drop(st: Dictionary, rng: InkRng) -> float:
	var need: float = rocket_need(st)
	var cap: float = _n(st, "cap") if _tn(st, "cap") else float(ROCKET["cap"])
	if need <= 0.0:
		return 0.0
	var budget: float = INF if st.get("budget") == null else float(st["budget"])
	var left: float = budget - _n(st, "dropped")
	if left <= 0.0:
		return 0.0
	var have: float = _n(st, "ammo") + _n(st, "pending")
	var carried: bool = InkData.truthy(st.get("carried"))
	var per: float = _n(st, "per") if _tn(st, "per") else 1.0
	var pity: bool = carried and have < per and _n(st, "dry") >= float(ROCKET["pity"]) - 1.0
	var w: float = 1.0 if st.get("w") == null else float(st["w"])
	if w <= 0.0:
		return 0.0
	if not pity and rng.next_float() >= float(ROCKET["maxChance"]) * need * w:
		return 0.0
	return maxf(1.0, minf(minf(cap - have, left), 2.0 + InkData.js_round(3.0 * need)))


# ---------------- balance helpers ----------------

static func shot_damage(def: Dictionary) -> float:
	if is_launcher(def):
		var ms: float = _n(def, "missiles") if _tn(def, "missiles") else 1.0
		return ms * (_n(def, "damage") + _n(def, "splash"))
	var pellets: float = _n(def, "pellets") if _tn(def, "pellets") else 1.0
	var burst: float = _n(def, "burst")
	return _n(def, "damage") * pellets * (burst if burst > 1.0 else 1.0)


static func sustained_dps(def: Dictionary, mag_in: float = 0.0) -> float:
	var mag: float = mag_in if mag_in != 0.0 else _n(def, "mag")
	var per_shot: float = shot_damage(def)
	var burst: float = _n(def, "burst")
	var shots: float = mag / burst if burst > 1.0 else mag
	var cyc: float = _n(def, "cycle") if _tn(def, "cycle") else 60.0 / _n(def, "rpm")
	var reload: float = _n(def, "reload") * mag if InkData.truthy(def.get("reloadPerShell")) else _n(def, "reload")
	return per_shot * shots / (shots * cyc + reload)
