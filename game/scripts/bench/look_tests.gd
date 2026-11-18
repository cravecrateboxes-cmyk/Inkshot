extends Node
## Headless checks of the look port's pure parts (no rendering):  tools/gd.sh run res://scenes/bench/look_tests.tscn
## Prints "LOOK TESTS passed N failed M"; exits 1 on any failure or when fewer checks ran than expected.

const MIN_CHECKS := 40
var _n := 0
var _bad := 0


func ok(cond: bool, what: String) -> void:
	_n += 1
	if not cond:
		_bad += 1
		print("FAIL: ", what)


func _same(a: Variant, b: Variant, path: String) -> void:
	if a is Dictionary and b is Dictionary:
		for k: String in (b as Dictionary).keys():
			if not (a as Dictionary).has(k):
				ok(b[k] == null, path + "." + k + " missing")
				continue
			_same(a[k], b[k], path + "." + k)
		ok((a as Dictionary).size() >= (b as Dictionary).size(), path + " key count")
	elif a is Array and b is Array:
		ok((a as Array).size() == (b as Array).size(), path + " length")
		for i in mini((a as Array).size(), (b as Array).size()):
			_same(a[i], b[i], "%s[%d]" % [path, i])
	elif (a is float or a is int) and (b is float or b is int):
		ok(absf(float(a) - float(b)) < 1e-9, "%s: %s != %s" % [path, a, b])
	else:
		ok(a == b, "%s: %s != %s" % [path, a, b])


func _ready() -> void:
	# data/looks.js resolve(): the Godot merge equals Inkbolt's own output for known and guessed themes
	var ref: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://scripts/look/data/looks_resolve_ref.json"))
	for theme: String in ref.keys():
		var env := {"sky": ["#101020", "#202030"], "sun": [0.3, 0.4, 0.2]} if theme == "nosuchtheme" else {}
		_same(InkLooks.resolve(theme, env), ref[theme], "resolve(" + theme + ")")
	ok(InkLooks.tier("high")["msaa"] == 4 and InkLooks.tier("nope")["bloom"] == 5, "tier()")
	# gunskins.js layerOn
	ok(InkLook.layer_on("WPN_RIVET_L45", "purple"), "L45 purple")
	ok(not InkLook.layer_on("WPN_RIVET_L5", "purple"), "L5 purple")
	ok(InkLook.layer_on("WPN_RIVET_L5", "orange"), "L5 orange")
	ok(not InkLook.layer_on("WPN_RIVET_L345", "green"), "L345 green")
	ok(InkLook.layer_on("WPN_RIVET_Mag_L345", "blue"), "Mag L345 blue")
	ok(InkLook.layer_on("WPN_RIVET", "gray") and InkLook.layer_on("BOT_GUNNER_Lid", "gray") and InkLook.layer_on("WPN_BRICK_L", "gray"), "non-layers are always on")
	ok(not InkLook.layer_on("WPN_RIVET_L45", "nosuchtier"), "unknown tier counts as Standard")
	# render.js vfov / applyFov
	ok(absf(InkLook.vfov(100.0, 16.0 / 9.0) - 67.67274797) < 1e-4, "vfov 100 @ 16:9")
	ok(absf(InkLook.vfov(100.0, 0.5) - 100.0) < 1e-6, "vfov portrait keeps the setting")
	ok(InkLook.viewmodel_fov(1.78) == 58.0 and absf(InkLook.viewmodel_fov(0.5) - 58.0 / sqrt(0.5)) < 1e-5 and InkLook.viewmodel_fov(0.2) == 88.0, "viewmodel fov")
	# colour helpers
	ok(InkLook.rgb(0x15121C).distance_to(Vector3(21, 18, 28) / 255.0) < 1e-6 and InkLook.rgb("#FFB21E").distance_to(Vector3(255, 178, 30) / 255.0) < 1e-6, "rgb()")
	# skin texture: flags in alpha, cell layout (cell i at x = i & 7, y = 7 - (i >> 3))
	var sk := InkGunSkins.skin("rivet", "orange")
	var img := InkLook.gun_skin_texture(sk).get_image()
	var cells: Array = InkGunSkins.CELLS
	for cell: String in ["gunmetal", "trim", "furn", "steel"]:
		var i := cells.find(cell)
		var px := img.get_pixel(i & 7, 7 - (i >> 3))
		var want: Array = InkGunSkins.rgb(sk["cells"][cell]["hex"])
		var flag: Variant = sk["cells"][cell]["flag"]
		ok(px.r8 == int(want[0]) and px.g8 == int(want[1]) and px.b8 == int(want[2]), "skin texel colour " + cell)
		ok(px.a8 == (int(InkLook.FLAG_A[flag]) if flag != null else 255), "skin texel flag " + cell)
	var st := InkLook.gun_surf_texture(sk["surf"]).get_image()
	var gi := cells.find("steel")
	ok(st.get_pixel(gi & 7, 7 - (gi >> 3)).r8 == roundi(float(sk["surf"]["steel"][0]) * 255.0), "surf texel gloss")
	# surface.js texFor: class 15 cells are emissive
	var S := InkLook.surfaces()
	var bots: Dictionary = S["families"]["bots"]
	var li: int = (bots["names"] as Array).find("light")
	var bt := InkLook.surf_texture("bots").get_image()
	ok(int(bots["cls"][li]) == 15 and bt.get_pixel(li & 7, 7 - (li >> 3)).a8 == 255, "bots 'light' cell is emissive")
	ok(InkLook.surf_all(15).get_image().get_pixel(3, 3).a8 == 255 and InkLook.surf_flat(1, 0.14) == Vector4(0.14, 0, 1.0 / 15.0, 0), "surf_all / surf_flat")
	# trooperrig.js recolour
	var src := Image.create(2, 1, false, Image.FORMAT_RGBA8)
	src.set_pixel(0, 0, Color8(100, 110, 120))
	src.set_pixel(1, 0, Color8(10, 20, 30))
	var rc := InkLook.recolour_palette(ImageTexture.create_from_image(src), ["#FF0000"], ["#666F79"]).get_image()
	ok(rc.get_pixel(0, 0) == Color8(255, 0, 0) and rc.get_pixel(1, 0) == Color8(10, 20, 30), "recolour within 3/255 of the key")
	# begin_level writes the look uniforms and ink sets (look.js Look.begin)
	var L := InkLook.begin_level("mountains", {"sky": ["#8ED2FF", "#FFF1D6"], "sun": [0.5, 0.8, 0.35], "fog": {"color": "#D5E3F0", "far": 420}})
	ok(absf(float(InkLook.U["u_sun_i"]) - 0.85) < 1e-9 and float(InkLook.U["u_indoor"]) == 0.0, "mountains sun / outdoor")
	ok(float(InkLook.outline["world"]["px"]) == 1.5 and float(InkLook.outline["world"]["base"]) == 0.0045 and float(InkLook.outline["vm"]["px"]) == 1.3, "look ink widths")
	ok(float(InkLook.fog["near"]) == float(L["fog"]["length"]) and float(InkLook.fog["far"]) == 420.0, "fog: near = haze length, far = theme wall")
	InkLook.end_level()
	print("LOOK TESTS passed ", _n - _bad, " failed ", _bad)
	get_tree().quit(1 if _bad > 0 or _n < MIN_CHECKS else 0)
