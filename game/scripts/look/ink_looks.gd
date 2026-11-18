class_name InkLooks
extends RefCounted
## Tactical look data: port of Inkbolt src/data/looks.js (LOOKS.defaults / families / themes / tiers / dress,
## guess(), resolve(), tier()). The tables are scripts/look/data/looks.json, exported from the Inkbolt source
## unchanged. A look = defaults <- family preset <- theme entry.

static var _d: Dictionary


static func data() -> Dictionary:
	if _d.is_empty():
		_d = JSON.parse_string(FileAccess.get_file_as_string("res://scripts/look/data/looks.json"))
	return _d


static func _merge(dst: Dictionary, src: Variant) -> Dictionary:
	if not (src is Dictionary):
		return dst
	for k: String in (src as Dictionary).keys():
		var v: Variant = src[k]
		if v is Dictionary:
			var base: Dictionary = dst[k] if dst.get(k) is Dictionary else {}
			dst[k] = _merge(base, v)
		elif v is Array:
			dst[k] = (v as Array).duplicate()
		else:
			dst[k] = v
	return dst


static func _lum(hex: Variant) -> float:
	var h := String(hex if hex != null else "#888888").trim_prefix("#")
	if h.length() == 3:
		h = "%s%s%s%s%s%s" % [h[0], h[0], h[1], h[1], h[2], h[2]]
	var n := h.hex_to_int()
	return (0.2126 * ((n >> 16) & 255) + 0.7152 * ((n >> 8) & 255) + 0.0722 * (n & 255)) / 255.0


## a theme with no entry (a future map): family and scene type from its env
static func guess(env: Dictionary) -> Dictionary:
	var fog: Dictionary = env.get("fog", {})
	if env.get("sky") == null:
		var l := _lum(fog.get("color", env.get("clear")))
		if l < 0.28:
			return {"family": "dark-int", "type": "int-dark"}
		if l < 0.55:
			return {"family": "ind-int", "type": "int-ind"}
		return {"family": "civic-int", "type": "int-lit"}
	var s: Array = env.get("sun", [0.42, 0.82, 0.38])
	var L := sqrt(float(s[0]) * float(s[0]) + float(s[1]) * float(s[1]) + float(s[2]) * float(s[2]))
	if L == 0.0:
		L = 1.0
	var up := float(s[1]) / L
	if _lum((env["sky"] as Array)[0]) < 0.2:
		return {"family": "mil-ext", "type": "ext-night"}
	return {"family": "urban-ext", "type": "ext-dusk" if up < 0.5 else "ext-day"}


## defaults <- family <- theme (deep merge); env is the theme's env (used when the theme has no entry)
static func resolve(theme_id: String, env: Dictionary = {}) -> Dictionary:
	var D := data()
	var themes: Dictionary = D["themes"]
	var known := themes.has(theme_id)
	var t: Dictionary = themes[theme_id] if known else guess(env)
	var fam: String = t.get("family", D["defaults"]["family"])
	var out := _merge(_merge(_merge({}, D["defaults"]), (D["families"] as Dictionary).get(fam, {})), t)
	out["family"] = fam
	out["themeId"] = theme_id
	out["guessed"] = not known
	return out


static func tier(name: String) -> Dictionary:
	var T: Dictionary = data()["tiers"]
	return T[name] if T.has(name) else T["high"]
