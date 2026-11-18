class_name InkGunSkins
extends RefCounted
## Gun skins (core/gunskins.js, IB.GunSkinData): every gun's colourway and how each rarity tier dresses it up.
## The palette tables below are the JS tables (data/gunskins is not exported to JSON; the parity fixtures
## compare every gun x tier skin against the JS output). Pure, no rendering.

const STEEL := "#B7BDC9"
const STEEL2 := "#8C92A3"
const SURF_DEF: Array = [0.22, 0.1]
const GLOSS_UP: Array = [0.0, 0.02, 0.12, 0.10, 0.20]
const TIER_IDS: Array = ["gray", "green", "blue", "purple", "orange"]
const DEF := {"body": "#5A586D", "frame": "#48475A", "acc": "#6E6B85", "furn": "#4A4257", "trim": "#FFB21E", "epic": "carbon"}

const CELLS: Array = ["HULL","ink","paper","white","teal","amber","gunmetal","red","gun2","gun3","steel","steel2","brass","lens","glove","glove2","glove3","sleeve","sleeve2","sleeve3","chip","chip2","ammo","ammo2","ammo3","health","health2","health3","glove4","olive","olive2","olive3","furn","trim","body2","frame2","acc2","mark","emis","rubber"]

const ROLE: Dictionary = {"body":"gunmetal","frame":"gun2","acc":"gun3","furn":"furn","trim":"trim","steel":"steel","steel2":"steel2","red":"red","lens":"lens","body2":"body2","frame2":"frame2","acc2":"acc2","mark":"mark","emis":"emis","rubber":"rubber"}

const SURF: Dictionary = {"gunmetal":[0.52,0.85],"gun2":[0.2,0],"gun3":[0.4,0.5],"furn":[0.24,0],"trim":[0.6,0.6],"steel":[0.8,1],"steel2":[0.62,1],"red":[0.4,0.2],"lens":[0.95,0.3],"body2":[0.44,0.8],"frame2":[0.18,0],"acc2":[0.34,0.5],"mark":[0.12,0],"emis":[0.9,0.2],"rubber":[0.1,0],"brass":[0.85,1],"ink":[0.08,0],"HULL":[0,0]}

const PATTERNS: Dictionary = {"none":0,"camo":1,"hex":2,"carbon":3,"wood":4,"filigree":5,"sheen":6,"veins":7,"oil":8,"aurora":9,"damascus":10,"pearl":11}

const GUNS: Dictionary = {
	"pip": {"body":"#4C5A78","frame":"#2F303C","acc":"#7D8BA8","furn":"#363445","trim":"#FFB21E","epic":"carbon","leg":"pearl","note":"slate-blue slide, black polymer"},
	"handcannon": {"body":"#8E97A6","frame":"#5D6575","acc":"#6B7384","furn":"#7A4627","trim":"#E3B04B","steel":"#CDD3DC","pat":{"type":"wood","on":["furn"],"col":"#4F2A15"},"epic":"carbon","leg":"damascus","note":"stainless frame, walnut grips"},
	"twintap": {"body":"#3B3F4A","frame":"#C9573F","acc":"#E27B5E","furn":"#B44C37","trim":"#FFE08A","epic":"hex","leg":"oil","note":"coral polymer, dark slide"},
	"buzz": {"body":"#3A3A44","frame":"#D9A21B","acc":"#4B4B57","furn":"#2E2E37","trim":"#F0443A","epic":"carbon","leg":"gold","note":"safety-yellow polymer"},
	"whisk": {"body":"#2E7F86","frame":"#22303A","acc":"#3FA7A8","furn":"#22303A","trim":"#FFB21E","epic":"hex","leg":"aurora","note":"teal anodised, gunmetal frame"},
	"hornet": {"body":"#D88A1E","frame":"#2A2730","acc":"#F2B233","furn":"#2A2730","trim":"#FFE3A0","epic":"hex","leg":"obsidian","note":"hornet amber and black"},
	"rivet": {"body":"#4A4A54","frame":"#B89A6A","acc":"#C9AE7E","furn":"#AE9061","trim":"#FFB21E","epic":"camo","leg":"gold","note":"desert-tan furniture"},
	"triplet": {"body":"#3F4554","frame":"#6E7A44","acc":"#8D9A5A","furn":"#5C6738","trim":"#F2D14B","epic":"camo","leg":"crimson","note":"olive drab"},
	"longtom": {"body":"#3E4250","frame":"#30323C","acc":"#8B5A33","furn":"#8B5A33","trim":"#E8C27A","pat":{"type":"wood","on":["furn","acc"],"col":"#5A3519"},"epic":"camo","leg":"gold","note":"blued steel, oiled walnut"},
	"brick": {"body":"#5A5E52","frame":"#4A5240","acc":"#717A62","furn":"#3F4636","trim":"#FF8A1E","epic":"camo","leg":"oil","note":"field grey-green"},
	"needle": {"body":"#3A3D46","frame":"#4E6B45","acc":"#6C8A5E","furn":"#4E6B45","trim":"#E9D58A","epic":"camo","leg":"damascus","note":"forest-green chassis"},
	"scrapper": {"body":"#3C3A42","frame":"#2F2D34","acc":"#5A5662","furn":"#9A6236","trim":"#F0443A","pat":{"type":"wood","on":["furn"],"col":"#633A1C"},"epic":"carbon","leg":"crimson","note":"parkerised steel, wood stock"},
	"thunder": {"body":"#2E3442","frame":"#3B4FA0","acc":"#5B73D8","furn":"#2B3150","trim":"#FFE14A","epic":"hex","leg":"aurora","note":"indigo polymer, volt-yellow"},
	"vanguard": {"body":"#3B3E46","frame":"#6B6F5A","acc":"#888C72","furn":"#55594A","trim":"#D9DCC4","epic":"camo","leg":"gold","note":"ranger green"},
	"railspike": {"body":"#30333C","frame":"#E6E4EE","acc":"#2B2D34","furn":"#E6E4EE","trim":"#1FD1E0","lens":"#7CF3FF","pat":{"type":"carbon","on":["acc","body"],"col":"#4A4E5A"},"epic":"hex","leg":"oil","note":"white polymer, carbon rails, cyan"},
	"hothead": {"body":"#3E3C46","frame":"#B8432F","acc":"#D9623E","furn":"#3E3C46","trim":"#FFC23A","epic":"carbon","leg":"obsidian","note":"brick-red tubes"},
	"murmur": {"body":"#2F4A4C","frame":"#24343A","acc":"#4F8C88","furn":"#24343A","trim":"#B7F0E0","epic":"hex","leg":"pearl","note":"deep teal, mint trims"}
}

const LEGEND: Dictionary = {
	"gold": {"word":["Sunforged","Goldcrest","Kingsgold"],"pat":"filigree","patCol":"#D9A441","glow":"#FFB347","shim":"#FFEBB3","c":{"body":"#241C28","frame":"#2F2329","acc":"#E2AA45","furn":"#5B2A1C","steel":"#F4D88A","steel2":"#C99A45","trim":"#FFB347","lens":"#FFD27A","red":"#FF8A2E"},"flag":{"furn":"pat","acc":"shim","steel":"shim","steel2":"shim","body":"shim","trim":"glow","lens":"glow","red":"glow"}},
	"pearl": {"word":["Seraph","Pearlcrest","Rosemoon"],"pat":"pearl","patCol":"#F6D9E4","glow":"#FFB8C8","shim":"#FFF1F4","c":{"body":"#ECE8EF","frame":"#D9D3DE","acc":"#D8957C","furn":"#E7DFE6","steel":"#EAB6A0","steel2":"#B97A66","trim":"#FFB8C8","lens":"#FFD6E0","red":"#FF8FB0"},"flag":{"body":"patshim","frame":"pat","furn":"pat","acc":"shim","steel":"shim","steel2":"shim","trim":"glow","lens":"glow","red":"glow"}},
	"obsidian": {"word":["Magmaborn","Cinderheart","Obsidian"],"pat":"veins","patCol":"#FF7A1F","patGlow":1,"glow":"#FF8A2E","shim":"#FFB070","c":{"body":"#17141A","frame":"#211B22","acc":"#2A2229","furn":"#1C171D","steel":"#5B5560","steel2":"#3C363F","trim":"#FF8A2E","lens":"#FFB45A","red":"#FF5A1F"},"flag":{"body":"patshim","frame":"pat","furn":"pat","acc":"pat","steel":"shim","steel2":"shim","trim":"glow","lens":"glow","red":"glow"}},
	"oil": {"word":["Prismatic","Spectre","Mirage"],"pat":"oil","patCol":"#9AD8FF","glow":"#8FF4FF","shim":"#FFFFFF","c":{"body":"#C9D0DA","frame":"#2A2D36","acc":"#B6BECB","furn":"#24262E","steel":"#EEF2F7","steel2":"#AEB7C6","trim":"#8FF4FF","lens":"#C7A2FF","red":"#FF7AE0"},"flag":{"body":"patshim","acc":"patshim","steel":"shim","steel2":"shim","trim":"glow","lens":"glow","red":"glow"}},
	"crimson": {"word":["Bloodroyal","Cardinal","Vermilion"],"pat":"filigree","patCol":"#BCC1CB","patS":0.62,"glow":"#FF6A6A","shim":"#FFF4F0","c":{"body":"#6E0F1E","frame":"#620D1B","acc":"#C9CED8","furn":"#5A0C18","steel":"#E7EAF0","steel2":"#A9AFBC","trim":"#F2F4F8","lens":"#FF8C8C","red":"#FF5A5A"},"flag":{"body":"patshim","frame":"patshim","furn":"patshimgrad","acc":"shim","steel":"shim","steel2":"shim","trim":"glow","lens":"glow","red":"glow"},"grad":[-0.11,-0.02]},
	"aurora": {"word":["Starfall","Nebula","Borealis"],"pat":"aurora","patCol":"#6AF0D0","glow":"#7CFFE0","shim":"#E6FFFA","c":{"body":"#141A3A","frame":"#1A1433","acc":"#2A2F5E","furn":"#1D1840","steel":"#D9E2F5","steel2":"#9AA6C8","trim":"#7CFFE0","lens":"#E09BFF","red":"#FF7AD8"},"flag":{"body":"patshim","frame":"pat","acc":"pat","furn":"pat","steel":"shim","trim":"glow","lens":"glow","red":"glow"}},
	"damascus": {"word":["Damask","Tempered","Ivorybrand"],"pat":"damascus","patCol":"#3A3E47","glow":"#9FE8FF","shim":"#F4F8FF","c":{"body":"#A7ACB5","frame":"#3A3640","acc":"#B9BDC5","furn":"#EDE3CF","steel":"#D5D9E0","steel2":"#8E939E","trim":"#D9B676","lens":"#B6EEFF","red":"#E0A060"},"flag":{"body":"patshim","acc":"pat","steel":"shim","steel2":"shim","trim":"shim","lens":"glow","red":"glow"}}
}

const WORDS: Dictionary = {
	"green": ["Tuned","Honed","Keen","Trued"],
	"blue": ["Cobalt","Azure","Bluesteel","Tidewater"],
	"purple": ["Nightshade","Phantom","Hexweave","Umbral"],
	"orange": ["Sunforged","Goldcrest","Dawnfire","Kingsgold"]
}

const FEEL: Dictionary = {
	"gray": {"pitch":1,"gain":1,"ring":0,"flash":"#FFB21E","tracer":"#FFB21E"},
	"green": {"pitch":0.99,"gain":1.04,"ring":0,"flash":"#B5F06A","tracer":"#C6F58A"},
	"blue": {"pitch":0.975,"gain":1.08,"ring":0,"flash":"#8CCBFF","tracer":"#A6DCFF"},
	"purple": {"pitch":0.96,"gain":1.12,"ring":0.16,"flash":"#E08CFF","tracer":"#E59BFF"},
	"orange": {"pitch":0.945,"gain":1.16,"ring":0.22,"flash":"#FFC23A","tracer":"#FFD56A"}
}

# ---------- colour helpers (hex <-> rgb, mix) ----------

static func rgb(h: String) -> Array:
	var s: String = h.replace("#", "")
	return [s.substr(0, 2).hex_to_int(), s.substr(2, 2).hex_to_int(), s.substr(4, 2).hex_to_int()]


static func hex(c: Array) -> String:
	var out: String = "#"
	for v: Variant in c:
		var n: int = int(maxf(0.0, minf(255.0, InkData.js_round(float(v)))))
		out += "%02X" % n
	return out


static func mix(a: String, b: String, t: float) -> String:
	var x: Array = rgb(a)
	var y: Array = rgb(b)
	var o: Array = []
	for i in 3:
		o.append(float(x[i]) + (float(y[i]) - float(x[i])) * t)
	return hex(o)


static func lum(h: String) -> float:
	var c: Array = rgb(h)
	return (0.299 * float(c[0]) + 0.587 * float(c[1]) + 0.114 * float(c[2])) / 255.0


static func rank(tier: String) -> int:
	var i: int = TIER_IDS.find(tier)
	return 0 if i < 0 else i


## the skin of a gun at a tier: {gun, tier, cells: {cellName: {hex, flag}}, surf, pat: {type, col, scale}, glow,
## shimmer, shimCol, patGlow, legend, grad}
static func skin(gun_id: String, tier: String) -> Dictionary:
	var g: Dictionary = GUNS[gun_id] if GUNS.has(gun_id) else DEF
	var r: int = rank(tier)
	var c: Dictionary = {}
	var flag: Dictionary = {}
	var pat: Dictionary = {"type": "none", "col": "#000000", "scale": 1}
	for k: String in ROLE.keys():
		c[k] = g[k] if g.has(k) else (DEF[k] if DEF.has(k) else null)
	c["steel"] = g.get("steel", STEEL)
	c["steel2"] = g.get("steel2", STEEL2)
	c["red"] = g.get("red", "#F0443A")
	c["lens"] = g.get("lens", "#86EAF2")
	var gpat: Variant = g.get("pat")
	if gpat is Dictionary:
		pat = {"type": gpat["type"], "col": gpat["col"], "scale": 1}
		for role: String in gpat["on"]:
			flag[role] = "pat"
	var glow: String = "#000000"
	var shimmer: int = 0
	var legend: Variant = null
	var grad: Variant = null
	var pat_on: Array = (gpat["on"] as Array) if gpat is Dictionary else []
	var is_wood: bool = gpat is Dictionary and gpat["type"] == "wood"
	if r == 1:
		c["trim"] = "#6BE05A"
		c["acc"] = mix(c["acc"], "#4FB04A", 0.72)
		c["steel"] = mix(c["steel"], "#FFFFFF", 0.2)
		if gpat is Dictionary and pat_on.has("acc"):
			c["acc"] = g["acc"]
	elif r == 2:
		c["body"] = mix(c["body"], "#2B5FC9", 0.84)
		c["acc"] = mix(c["acc"], "#4A8DF0", 0.78)
		c["frame"] = mix(c["frame"], "#22345A", 0.78)
		c["furn"] = c["furn"] if is_wood else mix(c["furn"], "#1A2644", 0.8)
		c["trim"] = "#A6DCFF"
		c["steel"] = "#DCE3EE"
		c["steel2"] = "#A9B6CC"
		c["lens"] = "#9FE6FF"
		if not is_wood:
			flag["acc"] = "pat"
			flag["body"] = "pat"
			pat = {"type": "sheen", "col": "#7FB6FF", "scale": 1}
		elif flag.get("acc") == "pat":
			c["acc"] = g["acc"]
	elif r == 3:
		c["body"] = "#35214F"
		c["acc"] = "#8B4FE6"
		c["frame"] = mix(c["frame"], "#1E1428", 0.62)
		c["furn"] = "#3F2766"
		c["steel"] = "#C9BEE0"
		c["steel2"] = "#8D7FB0"
		c["trim"] = "#E59BFF"
		c["lens"] = "#F0B8FF"
		c["red"] = "#FF6AD5"
		var et: String = str(g.get("epic", "carbon"))
		pat = {"type": et, "col": "#5A3C86" if et == "carbon" else ("#B98AFF" if et == "hex" else "#9A6FE0"), "scale": 1}
		flag = {"furn": "pat", "frame": "pat"}
		if et != "camo":
			flag["body"] = "pat"
		flag["trim"] = "glow"
		flag["lens"] = "glow"
		flag["red"] = "glow"
		glow = "#D98BFF"
	elif r == 4:
		var lg: Dictionary = LEGEND[g["leg"]] if (g.has("leg") and LEGEND.has(g["leg"])) else LEGEND["gold"]
		for k: String in (lg["c"] as Dictionary).keys():
			c[k] = lg["c"][k]
		pat = {"type": lg["pat"], "col": lg["patCol"], "scale": lg.get("patS", 1)}
		flag = {}
		for k: String in (lg["flag"] as Dictionary).keys():
			flag[k] = lg["flag"][k]
		glow = lg["glow"]
		shimmer = 1
		if lg.has("grad") and (lg["c"] as Dictionary).has("furn"):
			grad = {"from": lg["c"]["body"], "y0": lg["grad"][0], "y1": lg["grad"][1]}
		legend = {"id": g["leg"] if (g.has("leg") and LEGEND.has(g["leg"])) else "gold", "shimCol": lg["shim"], "patGlow": lg.get("patGlow", 0)}
	# second tones follow their material (and its pattern); stencil paint contrasts with the body; energy cells
	c["body2"] = mix(c["body"], "#000000", 0.30)
	c["frame2"] = mix(c["frame"], "#000000" if lum(c["frame"]) > 0.5 else "#FFFFFF", 0.16)
	c["acc2"] = mix(c["acc"], "#000000", 0.28)
	for m: String in ["body", "frame", "acc"]:
		if flag.has(m):
			flag[m + "2"] = "patshim" if flag[m] == "patshimgrad" else flag[m]
	c["mark"] = mix("#1E1E26" if lum(c["body"]) > 0.55 else "#E6E1D3", c["trim"], 0.0 if r == 0 else 0.22)
	c["rubber"] = mix(c["frame"], "#000000", 0.45) if r == 4 else "#2B2A33"
	c["emis"] = "#3B4452" if r == 0 else ("#7DF06A" if r == 1 else ("#7FD0FF" if r == 2 else glow))
	if r == 1 or r == 2:
		glow = c["emis"]
	if r > 0:
		flag["emis"] = "glow"
	var cells: Dictionary = {}
	var surf: Dictionary = {}
	var gu: float = GLOSS_UP[r]
	for k: String in ROLE.keys():
		if c[k] != null:
			cells[ROLE[k]] = {"hex": c[k], "flag": flag.get(k)}
	for k: String in SURF.keys():
		surf[k] = (SURF[k] as Array).duplicate()
	for n: String in ["gunmetal", "gun3", "body2", "acc2", "steel", "steel2", "trim"]:
		surf[n] = [minf(1.0, float(surf[n][0]) + gu), surf[n][1]]
	if is_wood and r < 4:
		for role: String in pat_on:
			surf[ROLE[role]] = [0.34, 0]
	return {"gun": gun_id, "tier": TIER_IDS[r], "cells": cells, "surf": surf, "pat": pat, "glow": glow, "shimmer": shimmer,
		"shimCol": legend["shimCol"] if legend != null else "#FFEBB3", "patGlow": legend["patGlow"] if legend != null else 0,
		"legend": legend["id"] if legend != null else null, "grad": grad}


# ---------- names ----------

static func _hash(s: String) -> int:
	var h: int = 7
	for i in s.length():
		h = (h * 31 + s.unicode_at(i)) & 0xFFFFFFFF
	return h


## tier word for a gun ("Tuned", "Cobalt", ...), or ""
static func word(gun_id: String, tier: String) -> String:
	var g: Variant = GUNS.get(gun_id)
	var w: Variant
	if tier == "orange" and g != null and LEGEND.has((g as Dictionary).get("leg")):
		w = LEGEND[(g as Dictionary)["leg"]]["word"]
	else:
		w = WORDS.get(tier)
	if w == null:
		return ""
	return (w as Array)[_hash(gun_id) % (w as Array).size()]


## display name: base = the gun's name ('AR-22 Rivet' -> 'Tuned Rivet')
static func gun_name(gun_id: String, tier: String, base: String) -> String:
	var w: String = word(gun_id, tier)
	if w == "":
		return base
	var p: PackedStringArray = base.split(" ")
	var has_digit: bool = RegEx.create_from_string("\\d").search(p[0]) != null
	var core: String = " ".join(p.slice(1)) if (p.size() > 1 and has_digit) else base
	return w + " " + core


static func feel(tier: String) -> Dictionary:
	return FEEL[TIER_IDS[rank(tier)]]
