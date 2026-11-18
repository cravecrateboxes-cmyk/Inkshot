class_name InkLoadout
extends RefCounted
## Arsenal and loadout rules (core/loadout.js). Pure.
## arsenal: every gun owned; loadout: the guns carried, in key order (loadout[0] is key 1).

const RESERVE_CAP := 1.5


static func uniq(a: Variant) -> Array:
	var out: Array = []
	if a is Array:
		for id: Variant in a:
			if typeof(id) == TYPE_STRING and not out.has(id):
				out.append(id)
	return out


## arsenal: unique known weapon ids; ok (Callable(id) -> bool, optional) filters
static func fix_arsenal(arsenal: Variant, ok: Callable = Callable()) -> Array:
	var out: Array = []
	var w: Dictionary = InkData.weapons()
	for id: String in uniq(arsenal):
		if w.has(id) and (ok.is_null() or ok.call(id)):
			out.append(id)
	return out


## loadout: unique, owned, at most max; an empty one is filled with the first guns of the arsenal
static func fix(loadout: Variant, arsenal: Array, max_n: int) -> Array:
	var out: Array = []
	for id: Variant in uniq(loadout):
		if arsenal.has(id):
			out.append(id)
	out = out.slice(0, maxi(1, max_n))
	if out.is_empty():
		out = arsenal.slice(0, maxi(1, max_n))
	return out


## put `id` into slot index `si` (0-based). Returns a new array.
static func assign(loadout: Array, max_n: int, si_in: int, id: String) -> Array:
	var l: Array = loadout.duplicate()
	var j: int = l.find(id)
	var si: int = maxi(0, mini(max_n - 1, si_in))
	if si >= l.size():
		if j >= 0:
			l.remove_at(j)
		if l.size() < max_n:
			l.append(id)
		return l
	if j == si:
		if l.size() > 1:
			l.remove_at(si)
		return l
	if j >= 0:
		l[j] = l[si]
		l[si] = id
		return l
	l[si] = id
	return l


## a gun picked up from a weapon stand: {arsenal, loadout, slot (0-based)}
static func pickup(loadout: Array, arsenal: Array, max_n: int, id: String, cur_id: String) -> Dictionary:
	var a: Array = uniq(arsenal + [id])
	var l: Array = loadout.duplicate()
	var at: int = l.find(id)
	if at < 0:
		if l.size() < max_n:
			l.append(id)
			at = l.size() - 1
		else:
			at = maxi(0, l.find(cur_id))
			if l.find(cur_id) < 0:
				at = l.size() - 1
			l[at] = id
	return {"arsenal": a, "loadout": l, "slot": at}


static var _cls_max: Dictionary = {}


static func _infinite_or_ammo(def: Dictionary) -> bool:
	var r: Variant = def.get("reserve")
	return r == null or (typeof(r) == TYPE_FLOAT and is_inf(float(r))) or InkData.truthy(def.get("ammo"))


## every gun of a type draws on ONE shared reserve: the biggest reserve any gun of that type has. Infinity = INF.
static func class_reserve(def: Variant) -> float:
	if not (def is Dictionary):
		return 0.0
	var d: Dictionary = def
	if _infinite_or_ammo(d):
		return INF if d.get("reserve") == null else float(d["reserve"])
	if _cls_max.is_empty():
		var w: Dictionary = InkData.weapons()
		for k: String in w.keys():
			var wd: Dictionary = w[k]
			if _infinite_or_ammo(wd):
				continue
			_cls_max[wd["cls"]] = maxf(float(_cls_max.get(wd["cls"], 0.0)), float(wd["reserve"]))
	var m: float = float(_cls_max.get(d["cls"], 0.0))
	return m if m != 0.0 else float(d["reserve"])


## a gun's spare-ammo cap (1.5 x its reserve); ammo_mul: IB.AMMO_MUL (x from player LV 20)
static func reserve_cap(def: Dictionary, ammo_mul: float = 1.0) -> float:
	return floorf(class_reserve(def) * RESERVE_CAP * ammo_mul)


## guns: {id: {def, reserve}} (reserve null or INF = infinite): is every carried gun that takes boxes full?
static func ammo_full(guns: Dictionary, ammo_mul: float = 1.0) -> bool:
	for k: String in guns.keys():
		var g: Dictionary = guns[k]
		var r: Variant = g.get("reserve")
		var inf_res: bool = typeof(r) == TYPE_FLOAT and is_inf(float(r))
		var d: Dictionary = g["def"]
		var takes_ammo: bool = InkData.truthy(d.get("ammo"))
		if inf_res or takes_ammo or (r != null and float(r) >= reserve_cap(d, ammo_mul)):
			continue
		return false
	return true
