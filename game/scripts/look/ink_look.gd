class_name InkLook
extends RefCounted
## The INK LOOK: Inkbolt's rendering look in Godot. Static API, no autoload needed.
##
## Port of (Inkbolt Source/src):  game/render.js (toon material factory, ink outline sets, PAL),
## game/assets.js (GLB -> toon materials), game/gunskins.js (gun skins, rarity layers, tactical shading),
## game/surface.js (surface light model: world / actor / decal), game/look.js (shared look uniforms, level look,
## viewmodel light link, flash lights), data/looks.js (via InkLooks), game/trooperrig.js (palette recolour).
## The post stack (game/post.js) is InkPost (scripts/look/ink_post.gd); InkLook.install_post() attaches it.
##
## COLOUR RULE. Inkbolt runs three.js r128 with outputEncoding = LinearEncoding and no tone mapping: palette hex
## values go through the light maths as raw display values. Every shader here computes that display value and
## returns ink_to_linear(value) so Godot's own linear -> sRGB step puts the same number on screen. Therefore:
##   - colours are passed to the shaders as Vector3 display values (InkLook.rgb(0xRRGGBB)), never as source_color;
##   - palette / skin / surface textures are sampled raw (no sRGB decode), nearest, no mipmaps;
##   - the Environment must use the Linear tonemapper, exposure 1, white 1, no glow, no adjustments
##     (InkLook.make_environment()); the look's own grade and bloom are InkPost.
##
## QUICK USE
##   var guns: Node3D = load("res://assets/models/fps-weapons.glb").instantiate()
##   InkLook.convert(guns, "viewmodel")                    # arms, held items, melee: tactical viewmodel material
##   InkLook.skin_weapon(guns, "rivet", "purple")          # gun + magazine: skin material, rarity layers shown
##   InkLook.convert(bots, "actor")                        # robots: surface light model + robot ink set
##   InkLook.convert(kit, "world", {"family": "kit-mountains", "palette": tex})
##   InkLook.attach_player_view(world_cam, vm_subviewport, vm_cam, "high", clear_colour)   # ONCE, player set-up:
##       MSAA, neutral Environments, Inkbolt's viewmodel lens, and ONE post stack (bloom + grade) for world + gun
##   InkLook.begin_level("mountains", {"sky": [...], "sun": [0.5, 0.8, 0.35], "fog": {...}})   # per level: look
##       uniforms, ink, fog, and the level's grade on the post installed above (no need to pass it)
##   InkLook.update_viewmodel(dt, light_sample, eye)       # every frame: the gun takes the light where the player stands
##   (time uniforms and flash-light decay tick by themselves: InkLook adds a small ticker node to the tree root;
##    set InkLook.auto_update = false before making materials to call InkLook.update(delta) yourself. The ticker also
##    keeps the viewmodel overlay linked to the world camera's post and the window camera decoded: see display_buffer)
##
## MESH DATA the shaders expect (made by tools/dequantize_glb.mjs + scripts/tools/post_import_glb.gd):
##   UV2.x > 0 marks an ink-shell vertex, NORMAL * UV2.x is its outline direction; COLOR.r = baked AO (kits: G ground
##   AO, B edge wear, troopers: A 0 on the removable carbine); CUSTOM0.xyz = position before skinning.
## Code-built geometry: leave UV2 at (0, 0) and add your own shell vertices the same way (see InkLook.add_box_hull()).

const SH_DIR := "res://shaders/"
const MODEL_DIR := "res://assets/models/"

## render.js PAL
const PAL := {
	"ink": 0x15121C, "paper": 0xFFFDF7, "cream": 0xFFF1D6, "sky": 0x8ED2FF, "teal": 0x12C7B6,
	"tangerine": 0xFF8A3D, "bubblegum": 0xFF7FB0, "sand": 0xF6D57A, "purple": 0x8A6CD8,
	"green": 0x5BCF4A, "ammo": 0x2F7BEA, "red": 0xF0443A, "amber": 0xFFB21E, "gunmetal": 0x2B2A33,
	"shadow": 0x5E4F8C, "chip": 0x12C7B6, "shard": 0xFF7FB0, "core": 0xFFC23A,
}
## assets.js A.BAKED: outline shell thickness modelled into each family (m). Families not listed: 0.02 for the
## family material (assets.js), 0 where a caller passes A.BAKED[fam] directly (gear.js).
const BAKED := {"common": 0.02, "weapons": 0.0035, "bots": 0.015, "troopers": 0.011, "kit-toytown": 0.02}
## gunskins.js GS.ARM_SURF: [gloss, metal] of the arm / glove cells of the weapons palette
const ARM_SURF := {"glove": [0.16, 0], "glove2": [0.20, 0], "glove3": [0.40, 0.2], "glove4": [0.50, 0.3], "sleeve": [0.10, 0],
	"sleeve2": [0.12, 0], "sleeve3": [0.10, 0], "amber": [0.55, 0.3], "teal": [0.5, 0.3], "paper": [0.2, 0], "white": [0.3, 0]}
const TIER_N := {"gray": "1", "green": "2", "blue": "3", "purple": "4", "orange": "5"}
const FLAG_A := {"pat": 223, "glow": 191, "shim": 159, "patshim": 127, "patshimgrad": 32}
## viewmodel camera (render.js R.vmCam / applyFov) and its sun (R.vmSun)
const VM_FOV := 58.0
const VM_NEAR := 0.01
const VM_FAR := 10.0
const VM_SUN_DIR := Vector3(0.3, 0.9, 0.5)
const WORLD_SUN_DIR := Vector3(0.42, 0.82, 0.38)

## the tactical look switch (look.js Look.on; false = Inkbolt's ?look=classic)
static var on := true
## device pixels per Inkbolt CSS pixel (outline widths are in CSS pixels): set to the window's content scale on HiDPI
static var px_scale := 1.0
## Undercover (render.js R.cloak 0..1, R.robotHull)
static var cloak := 0.0
static var robot_hull := 1.0
## render.js outline uniform sets. "robot" shares the world's width and has its own ink colour.
static var outline := {
	"world": {"ink": 0x15121C, "base": 0.012, "px": 3.2},
	"robot": {"ink": 0x15121C},
	"vm": {"ink": 0x15121C, "base": 0.0035, "px": 2.2},
}
## look.js Look.U: shared uniforms of every surface (world / actor / decal) material. Shader names are the snake_case
## of the three.js names (uSunI -> u_sun_i). Change with set_u() / begin_level(); refresh() pushes them.
static var U := {
	"u_sun_i": 1.5, "u_amb_sky": Vector3(0.55, 0.66, 0.85), "u_amb_ground": Vector3(0.34, 0.30, 0.27),
	"u_amb_i": 0.40, "u_amb_floor": 0.03, "u_indoor_amb": 0.20, "u_alb_sat": 0.96, "u_alb_gain": 0.90, "u_alb_ceil": 0.80,
	"u_indoor": 0.0, "u_em_boost": 1.8, "u_sun_dir_w": Vector3(0.42, 0.82, 0.38).normalized(), "u_sun_color": Vector3(1, 1, 1),
	"u_sun_fog": Vector3(1.0, 0.86, 0.66), "u_ink_fade": Vector2(45, 110),
	"u_grid": null, "u_grid_o": Vector4(0, 0, 1, 1), "u_grid_y": Vector4(0.9, 2.6, 1, 0.01), "u_grid_i": 0.0, "u_grid_on": 0.0,
	"u_detail": null, "u_detail_on": 0.0, "u_wet": 0.0, "u_caustic": 0.0, "u_water_body": 0.16, "u_water_flat": 0.0,
	"u_water_col": Vector3(0.5, 0.5, 0.5), "u_water_refl": Vector3(1, 1, 1), "u_time": 0.0,
	"u_grade_in_material": false, "u_g_expo": 1.0, "u_g_sat": 1.0, "u_g_con": 0.0, "u_g_lo": Vector3(1, 1, 1), "u_g_hi": Vector3(1, 1, 1),
	"u_flash_p": [Vector4(0, -999, 0, 1), Vector4(0, -999, 0, 1), Vector4(0, -999, 0, 1), Vector4(0, -999, 0, 1)],
	"u_flash_c": [Vector4(), Vector4(), Vector4(), Vector4()],
}
## three.js scene.fog of the world scene (render.js setFog / applyEnv; with the look on, near = haze length)
static var fog := {"on": false, "color": 0xFFF1D6, "near": 45.0, "far": 120.0}
## gunskins.js VM_LIGHT (viewmodel light link) and R.vmSun.color
static var vm_light := {"lo": Vector3(0.90, 0.82, 0.80), "hi": Vector3(0.95, 1.0, 1.07), "flash": Vector3.ZERO, "sun": Vector3(1, 1, 1)}
## gunskins.js time uniform (glow breathing, shimmer): set by update()
static var gun_time := 0.0
## the resolved look of the current level (look.js Look.cur), {} before begin_level()
static var cur := {}
## DISPLAY-REFERRED BUFFER (on by default wherever a RenderingDevice exists: Forward+ / Mobile). Every look material
## writes Inkbolt display values into the camera's colour buffer (as Inkbolt's own render target holds them) and
## InkPost converts to linear light at the very end. Multisample resolve and alpha / additive blending then work on
## display values exactly as in Inkbolt (ink line weight at edges, soft effects).
## Rules: (1) EVERY material drawn by such a camera must write display values (custom shaders: ink_out() of
## ink_lib.gdshaderinc, or just do not convert; a StandardMaterial3D does NOT qualify and comes out too dark);
## (2) every such camera needs an InkPost: install_post() does it, also on tiers without post (it then only decodes);
## the current camera of the window gets a decode-only one by itself (the ticker), a SubViewport camera of your own
## does not: call install_post(cam, "low") on it or write linear light there; (3) background colours go through
## make_environment() / buffer_color().
## Off (Compatibility renderer, headless, or set to false before any material is made): standard Godot, linear light
## in the buffer; multisampled ink edges are then slightly thinner than Inkbolt's.
static var display_buffer := false
## surface materials take sun shadows from Godot's DirectionalLight3D (the *_lit shader variants). Set BEFORE
## materials are made; needs exactly one DirectionalLight3D lighting those meshes.
static var sun_shadows := false

static var _shaders := {}
static var _mats: Array = []            # [WeakRef(ShaderMaterial), kind, uni]
static var _palette := {}
static var _family_mat := {}
static var _surf_tex := {}
static var _skin_tex := {}
static var _gun_mats := {}
static var _base_px: PackedByteArray
static var _surfaces: Dictionary
static var _flashes: Array = [{"t": 0.0, "life": 0.0, "i": 0.0}, {"t": 0.0, "life": 0.0, "i": 0.0}, {"t": 0.0, "life": 0.0, "i": 0.0}, {"t": 0.0, "life": 0.0, "i": 0.0}]
static var _vm := {"k": 1.0, "r": 1.0, "g": 1.0, "b": 1.0, "sun": 1.0}
static var _vm_views: Array = []        # [{sv: WeakRef, cam: WeakRef, post: WeakRef / null}]: viewmodel overlays
static var _main_post: WeakRef          # the graded InkPost of the window's world camera (follows camera switches)
static var _premult_mat: CanvasItemMaterial
static var _nothing_mat: ShaderMaterial


static func _static_init() -> void:
	display_buffer = RenderingServer.get_rendering_device() != null


# ------------------------------------------------------------------------------------------------ small helpers

## 0xRRGGBB (or "#RRGGBB" / Color) -> the display-value vector the shaders take
static func rgb(c: Variant) -> Vector3:
	if c is Vector3:
		return c
	if c is Color:
		return Vector3(c.r, c.g, c.b)
	if c is String:
		c = (c as String).trim_prefix("#").hex_to_int()
	var n: int = c
	return Vector3(((n >> 16) & 255) / 255.0, ((n >> 8) & 255) / 255.0, (n & 255) / 255.0)


## a PAL hex as a Godot Color for 2D / clear colours (Godot treats Color as sRGB: it lands on screen as written)
static func color(c: Variant) -> Color:
	var v := rgb(c)
	return Color(v.x, v.y, v.z)


## the Color to give Godot (Environment background, clear colour, an unshaded StandardMaterial3D) so that the
## display value `c` ends up on screen: plain color(c) normally; with display_buffer on Godot's own sRGB -> linear
## step is cancelled first.
static func buffer_color(c: Variant) -> Color:
	var v := rgb(c)
	if not display_buffer:
		return Color(v.x, v.y, v.z)
	return Color(v.x, v.y, v.z).linear_to_srgb()


static func shader(name: String) -> Shader:
	if not _shaders.has(name):
		_shaders[name] = load(SH_DIR + name + ".gdshader")
	return _shaders[name]


static func _v3(a: Variant) -> Vector3:
	if a is Vector3:
		return a
	var arr: Array = a
	return Vector3(float(arr[0]), float(arr[1]), float(arr[2]))


# ------------------------------------------------------------------------------------------------ textures

## the palette texture of a family ("weapons", "bots", "troopers", "common", "gear", "dress"; kits: register_palette)
static func palette(fam: String) -> Texture2D:
	if not _palette.has(fam):
		var p := "%sfps-%s_PAL_%s.png" % [MODEL_DIR, fam, fam]
		_palette[fam] = load(p) if ResourceLoader.exists(p) else null
	return _palette[fam]


## map kits loaded elsewhere: give their palette (64 x 64, 8 x 8 cells; import it lossless, no mipmaps)
static func register_palette(fam: String, tex: Texture2D) -> void:
	_palette[fam] = tex


## the family a GLB node tree belongs to, from its imported material's palette texture name (PAL_<family>)
static func family_of(root: Node) -> String:
	for m in root.find_children("*", "MeshInstance3D", true, false) + ([root] if root is MeshInstance3D else []):
		var mesh: Mesh = (m as MeshInstance3D).mesh
		if mesh == null or mesh.get_surface_count() == 0:
			continue
		var mat := mesh.surface_get_material(0)
		if mat != null and mat.resource_name.begins_with("PAL_"):
			return mat.resource_name.substr(4)
	return ""


static func _tex8(px: PackedByteArray) -> ImageTexture:
	return ImageTexture.create_from_image(Image.create_from_data(8, 8, false, Image.FORMAT_RGBA8, px))


static func surfaces() -> Dictionary:
	if _surfaces.is_empty():
		_surfaces = JSON.parse_string(FileAccess.get_file_as_string("res://scripts/look/data/surfaces.json"))
	return _surfaces


## surface.js S.texFor(fam): 8 x 8, R gloss, G metal, B class / 15, A 255 on emissive cells.
## Cell i sits at texel (i & 7, 7 - (i >> 3)) with row 0 at v = 0, as the palette.
static func surf_texture(fam: String) -> ImageTexture:
	var key := "fam:" + fam
	if _surf_tex.has(key):
		return _surf_tex[key]
	var S := surfaces()
	var classes: Array = S["classes"]
	var T: Variant = (S["families"] as Dictionary).get(fam)
	var px := PackedByteArray()
	px.resize(256)
	for i in 64:
		var c := 0
		if T != null and i < (T["cls"] as Array).size():
			c = int(T["cls"][i])
		var k: Dictionary = classes[c] if c < classes.size() else {"gloss": 0.3, "metal": 0.0}
		var o := ((7 - (i >> 3)) * 8 + (i & 7)) * 4
		px[o] = roundi(float(k["gloss"]) * 255.0)
		px[o + 1] = roundi(float(k["metal"]) * 255.0)
		px[o + 2] = roundi(c / 15.0 * 255.0)
		px[o + 3] = 255 if c == 15 else 0
	_surf_tex[key] = _tex8(px)
	return _surf_tex[key]


## surface.js S.surfAll(cls): every cell one class (robot light parts: all emissive = 15)
static func surf_all(cls: int) -> ImageTexture:
	var key := "all:%d" % cls
	if _surf_tex.has(key):
		return _surf_tex[key]
	var classes: Array = surfaces()["classes"]
	var k: Dictionary = classes[cls] if cls < classes.size() else {"gloss": 0.3, "metal": 0.0}
	var px := PackedByteArray()
	px.resize(256)
	for i in 64:
		px[i * 4] = roundi(float(k["gloss"]) * 255.0)
		px[i * 4 + 1] = roundi(float(k["metal"]) * 255.0)
		px[i * 4 + 2] = roundi(cls / 15.0 * 255.0)
		px[i * 4 + 3] = 255 if cls == 15 else 0
	_surf_tex[key] = _tex8(px)
	return _surf_tex[key]


## surface.js S.flat(cls, gloss): the surface vector of a material without a palette
static func surf_flat(cls: int, gloss: float) -> Vector4:
	return Vector4(gloss, 0.0, cls / 15.0, 0.0)


## gunskins.js surfTexture: R gloss, G metal per weapons-palette cell. surf: {cellName: [gloss, metal]}
static func gun_surf_texture(surf: Dictionary) -> ImageTexture:
	var px := PackedByteArray()
	px.resize(256)
	var cells: Array = InkGunSkins.CELLS
	for i in 64:
		var v: Array = InkGunSkins.SURF_DEF
		if i < cells.size() and surf.has(cells[i]):
			v = surf[cells[i]]
		var o := ((7 - (i >> 3)) * 8 + (i & 7)) * 4
		px[o] = roundi(float(v[0]) * 255.0)
		px[o + 1] = roundi(float(v[1]) * 255.0)
		px[o + 2] = 0
		px[o + 3] = 255
	return _tex8(px)


# gunskins.js basePixels: one texel per weapons-palette cell (the cell's centre pixel), alpha 255
static func _base_pixels() -> PackedByteArray:
	if not _base_px.is_empty():
		return _base_px
	var img := palette("weapons").get_image()
	img.convert(Image.FORMAT_RGBA8)
	if img.get_width() != 64 or img.get_height() != 64:
		img.resize(64, 64, Image.INTERPOLATE_NEAREST)
	var px := PackedByteArray()
	px.resize(256)
	for r in 8:
		for c in 8:
			var col := img.get_pixel(c * 8 + 3, r * 8 + 3)
			var o := (r * 8 + c) * 4
			px[o] = col.r8
			px[o + 1] = col.g8
			px[o + 2] = col.b8
			px[o + 3] = 255
	_base_px = px
	return px


## gunskins.js texture(skin): the 8 x 8 skin palette, cell flags in alpha
static func gun_skin_texture(skin: Dictionary) -> ImageTexture:
	var px := _base_pixels().duplicate()
	var cells: Array = InkGunSkins.CELLS
	var sc: Dictionary = skin["cells"]
	for n: String in sc.keys():
		var i := cells.find(n)
		if i < 0:
			continue
		var o := ((7 - (i >> 3)) * 8 + (i & 7)) * 4
		var c: Array = InkGunSkins.rgb(sc[n]["hex"])
		var f: Variant = sc[n].get("flag")
		px[o] = int(c[0])
		px[o + 1] = int(c[1])
		px[o + 2] = int(c[2])
		px[o + 3] = int(FLAG_A[f]) if f != null and FLAG_A.has(f) else 255
	return _tex8(px)


## trooperrig.js recolour(): every palette texel within 3/255 of a key colour takes the colourway's colour.
## keys / to: arrays of "#RRGGBB" of equal length.
static func recolour_palette(tex: Texture2D, to: Array, keys: Array) -> ImageTexture:
	var img := tex.get_image()
	img.convert(Image.FORMAT_RGBA8)
	var data := img.get_data()
	var from: Array = keys.map(func(h: String) -> Array: return InkGunSkins.rgb(h))
	var dst: Array = to.map(func(h: String) -> Array: return InkGunSkins.rgb(h))
	for i in range(0, data.size(), 4):
		for k in from.size():
			var f: Array = from[k]
			if absi(data[i] - int(f[0])) < 3 and absi(data[i + 1] - int(f[1])) < 3 and absi(data[i + 2] - int(f[2])) < 3:
				data[i] = int(dst[k][0])
				data[i + 1] = int(dst[k][1])
				data[i + 2] = int(dst[k][2])
				break
	return ImageTexture.create_from_image(Image.create_from_data(img.get_width(), img.get_height(), false, Image.FORMAT_RGBA8, data))


# ------------------------------------------------------------------------------------------------ materials

## false: InkLook.update(delta) is called by the game itself (tests, benches that freeze time)
static var auto_update := true
static var _ticker: Node


static func _ensure_ticker() -> void:
	if is_instance_valid(_ticker):
		return
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null or tree.root == null:
		return
	_ticker = (load("res://scripts/look/ink_look_ticker.gd") as GDScript).new()
	_ticker.name = "InkLookTicker"
	tree.root.add_child.call_deferred(_ticker)


static func _register(mat: ShaderMaterial, kind: String, uni: String) -> void:
	_ensure_ticker()
	mat.set_meta("ink_kind", kind)
	mat.set_meta("ink_uni", uni)
	_mats.append([weakref(mat), kind, uni])
	_push(mat, kind, uni)


static func _outline_of(uni: String) -> Dictionary:
	var w: Dictionary = outline["world"]
	if uni == "robot":
		return {"ink": outline["robot"]["ink"], "base": w["base"], "px": w["px"]}
	return outline[uni] if outline.has(uni) else w


# writes every shared uniform a material of that kind reads
static func _push(mat: ShaderMaterial, kind: String, uni: String) -> void:
	var o := _outline_of(uni)
	mat.set_shader_parameter("u_ink", rgb(o["ink"]))
	mat.set_shader_parameter("u_out_base", float(o["base"]))
	mat.set_shader_parameter("u_out_px", float(o["px"]))
	mat.set_shader_parameter("u_out_px_scale", px_scale)
	mat.set_shader_parameter("u_hull_k", robot_hull if uni == "robot" else 1.0)
	mat.set_shader_parameter("u_cloak", cloak)
	mat.set_shader_parameter("u_display_out", display_buffer)
	var world := uni != "vm"
	mat.set_shader_parameter("u_fog_on", world and bool(fog["on"]) and not mat.get_meta("ink_no_fog", false))
	mat.set_shader_parameter("u_fog_look", on)
	mat.set_shader_parameter("u_fog_color", rgb(fog["color"]))
	mat.set_shader_parameter("u_fog_near", float(fog["near"]))
	mat.set_shader_parameter("u_fog_far", float(fog["far"]))
	if kind == "surface":
		for k: String in U.keys():
			if U[k] != null:
				mat.set_shader_parameter(k, U[k])
	elif kind == "gun":
		mat.set_shader_parameter("u_time", gun_time)
		if world:
			# guns shown in the world keep the constant ambient; they take the world sun and the light volume
			mat.set_shader_parameter("u_view_light", false)
			mat.set_shader_parameter("u_light_dir", U["u_sun_dir_w"])
			mat.set_shader_parameter("u_light_color", U["u_sun_color"])
			if on and U["u_grid"] != null:
				for k: String in ["u_grid", "u_grid_o", "u_grid_y", "u_grid_i", "u_grid_on"]:
					mat.set_shader_parameter(k, U[k])
		else:
			mat.set_shader_parameter("u_view_light", true)
			mat.set_shader_parameter("u_light_dir", VM_SUN_DIR)
			mat.set_shader_parameter("u_light_color", vm_light["sun"])
			mat.set_shader_parameter("u_vm_amb_lo", vm_light["lo"])
			mat.set_shader_parameter("u_vm_amb_hi", vm_light["hi"])
			mat.set_shader_parameter("u_vm_flash", vm_light["flash"])
	else:   # classic toon
		mat.set_shader_parameter("u_view_light", not world)
		mat.set_shader_parameter("u_light_dir", U["u_sun_dir_w"] if world else VM_SUN_DIR)
		mat.set_shader_parameter("u_light_color", U["u_sun_color"] if world else vm_light["sun"])


## push the shared state (outline sets, look uniforms, fog, cloak, viewmodel light) to every live material.
## Call after changing InkLook.outline / U / fog / cloak / px_scale by hand; begin_level() and update() call it.
static func refresh(only_kind := "") -> void:
	var keep: Array = []
	for e: Array in _mats:
		var m: ShaderMaterial = (e[0] as WeakRef).get_ref()
		if m == null:
			continue
		keep.append(e)
		if only_kind == "" or only_kind == e[1]:
			_push(m, e[1], e[2])
	_mats = keep


static func _set_all(kind: String, uni: String, param: String, value: Variant) -> void:
	for e: Array in _mats:
		if (kind == "" or e[1] == kind) and (uni == "" or e[2] == uni):
			var m: ShaderMaterial = (e[0] as WeakRef).get_ref()
			if m != null:
				m.set_shader_parameter(param, value)


## one shared look uniform (look.js Look.U), e.g. set_u("u_grid", tex)
static func set_u(name: String, value: Variant) -> void:
	U[name] = value
	_set_all("surface", "", name, value)
	if name.begins_with("u_grid") or name == "u_sun_dir_w" or name == "u_sun_color":
		refresh("gun")
		refresh("toon")


## render.js toonMaterial(opts). opts (all optional, Inkbolt names in brackets):
##   uni         "world" (default) | "robot" | "vm"           outline set [uni: worldOutline / robotOutline / vmOutline]
##   color       0xRRGGBB / Vector3 display colour             [color]
##   map         Texture2D (palette: nearest)                  [map]
##   vertex_colors  bool, default true                         [vertexColors]
##   baked       shell thickness already in the mesh, metres   [baked]
##   out_max     outline width cap in mesh units, 0 = none     [outMax]
##   look        "none" (default) | "world" | "actor" | "decal"   the surface light model [look]; ignored when
##               InkLook.on is false, exactly as Inkbolt's ?look=classic
##   surf        Texture2D (surf_texture(fam) / surf_all(cls)) or Vector4 (surf_flat(cls, gloss))   [surf: {tex} | {flat}]
##   emissive    0xRRGGBB / Vector3                            [material.emissive]
##   key_tint    0 | 1 | 2   actor: recolour the 'plate' texels per instance (ai.js keyTintMaterial, 2 = dual)
##   hide_mask   bool        actor: clip vertices with colour alpha 0 (trooperrig.js hideGun)
##   linear_map  bool        look "none": the map is a filtered texture, not a palette
##   no_fog      bool        material.fog = false
## Per-instance values of actor materials (three: instanced attributes) are Godot instance uniforms, set on the
## MeshInstance3D: u_fx (Vector4 flash, ink, tint kind, tint amount; default (0,0,0,1)), u_tint, u_tint2,
## u_inst_color (Vector3), u_tr_fx (Vector3 flash, rogue, 0). Classic toon: u_fx (Vector2 flash, ink).
## The fx option of Inkbolt needs no flag here: the instance uniforms always exist.
static func toon_material(opts: Dictionary = {}) -> ShaderMaterial:
	var uni: String = opts.get("uni", "world")
	var look: String = opts.get("look", "none")
	if not on:
		look = "none"
	var mat := ShaderMaterial.new()
	var map: Texture2D = opts.get("map")
	var kind := "toon"
	if look == "none":
		mat.shader = shader("ink_toon_linear" if opts.get("linear_map", false) else "ink_toon")
		mat.set_shader_parameter("u_vc_mode", 0 if not opts.get("vertex_colors", true) else (2 if map != null else 1))
	else:
		kind = "surface"
		var lit := "_lit" if sun_shadows and look != "decal" else ""
		mat.shader = shader("ink_" + look + lit)
		mat.set_shader_parameter("u_has_map", map != null)
		mat.set_shader_parameter("u_vertex_colors", opts.get("vertex_colors", true))
		var surf: Variant = opts.get("surf")
		if surf is Texture2D:
			mat.set_shader_parameter("u_surf", surf)
		elif surf is Vector4:
			mat.set_shader_parameter("u_surf_flat", surf)
		else:
			mat.set_shader_parameter("u_surf", surf_texture(""))
		if look == "actor":
			mat.set_shader_parameter("u_key_tint", int(opts.get("key_tint", 0)))
			mat.set_shader_parameter("u_hide_mask", bool(opts.get("hide_mask", false)))
	if map != null:
		mat.set_shader_parameter("u_map", map)
	mat.set_shader_parameter("u_color", rgb(opts.get("color", 0xFFFFFF)))
	if opts.has("emissive"):
		mat.set_shader_parameter("u_emissive", rgb(opts["emissive"]))
	mat.set_shader_parameter("u_baked", float(opts.get("baked", 0.0)))
	var om: float = opts.get("out_max", 0.0)
	mat.set_shader_parameter("u_out_max", om if om > 0.0 else 1.0e6)
	if opts.get("no_fog", false):
		mat.set_meta("ink_no_fog", true)
	_register(mat, kind, uni)
	return mat


## assets.js A.mat[fam]: the family's material on its palette. World families ("common", "kit-*") take the surface
## light model; the others the classic toon ramp. Cached.
static func family_material(fam: String) -> ShaderMaterial:
	if _family_mat.has(fam) and is_instance_valid(_family_mat[fam]):
		return _family_mat[fam]
	var world := fam == "common" or fam.begins_with("kit-")
	var opts := {"map": palette(fam), "baked": BAKED.get(fam, 0.02), "look": "world" if world else "none"}
	if world:
		opts["surf"] = surf_texture(fam)
	_family_mat[fam] = toon_material(opts)
	return _family_mat[fam]


## the materials of ai.js / trooperrig.js / the many "actor" call sites:
##   actor_material("bots")                          AI.mat
##   actor_material("bots", {"light": true})         AI.lightMat (every cell emissive: bloom source)
##   actor_material("bots", {"key_tint": 1})         AI.keyMat   (2: AI.keyMat2)
##   actor_material("troopers", {"map": recoloured, "hide_mask": true})    trooperrig soldierMat
##   actor_material("weapons", {"uni": "world", "out_max": 0.02})          drops, pickups, launchers (uni "robot" for a trooper's launcher)
static func actor_material(fam: String, opts: Dictionary = {}) -> ShaderMaterial:
	var o := {"map": opts.get("map", palette(fam)), "baked": BAKED.get(fam, 0.0), "uni": opts.get("uni", "robot"), "look": "actor",
		"surf": surf_all(15) if opts.get("light", false) else surf_texture(fam)}
	for k: String in ["key_tint", "hide_mask", "out_max", "emissive", "color"]:
		if opts.has(k):
			o[k] = opts[k]
	return toon_material(o)


## gunskins.js GS.tactical(): the guns' tactical shading on a palette material without a skin (arms, melee weapons,
## held items, attachments). fam: palette family; surf: {cellName: [gloss, metal]} over InkGunSkins.SURF for a
## weapons-palette material (pass InkLook.ARM_SURF for the arms); null = one even surface (other palettes: gear).
static func tactical_material(fam := "weapons", uni := "vm", surf: Variant = null, baked := -1.0) -> ShaderMaterial:
	var mat := ShaderMaterial.new()
	mat.shader = shader("ink_gun")
	mat.set_shader_parameter("u_map", palette(fam))
	mat.set_shader_parameter("u_flags", false)
	var all := {}
	if surf != null:
		for k: String in InkGunSkins.SURF.keys():
			all[k] = InkGunSkins.SURF[k]
		for k: String in (surf as Dictionary).keys():
			all[k] = surf[k]
	mat.set_shader_parameter("u_surf", gun_surf_texture(all))
	mat.set_shader_parameter("u_baked", baked if baked >= 0.0 else float(BAKED.get(fam, 0.0)))
	_register(mat, "gun", uni)
	return mat


## gunskins.js GS.material(gunId, tier, uni, outMax, rim): the skin material of a gun at a rarity tier. Cached per
## (gun, tier, uni, out_max); a rim ({"color": Vector3, "amount": float}, the loot glow) always makes a new material.
static func gun_material(gun_id: String, tier := "gray", uni := "world", out_max := 0.0, rim: Variant = null) -> ShaderMaterial:
	var key := "%s|%s|%s|%s" % [gun_id, tier, uni, out_max]
	if rim == null and _gun_mats.has(key) and is_instance_valid(_gun_mats[key]):
		return _gun_mats[key]
	var sk := InkGunSkins.skin(gun_id, tier)
	var tk := gun_id + "|" + tier
	if not _skin_tex.has(tk):
		_skin_tex[tk] = {"map": gun_skin_texture(sk), "surf": gun_surf_texture(sk["surf"])}
	var mat := ShaderMaterial.new()
	mat.shader = shader("ink_gun")
	mat.set_shader_parameter("u_map", _skin_tex[tk]["map"])
	mat.set_shader_parameter("u_surf", _skin_tex[tk]["surf"])
	mat.set_shader_parameter("u_flags", true)
	mat.set_shader_parameter("u_baked", float(BAKED["weapons"]))
	mat.set_shader_parameter("u_out_max", out_max if out_max > 0.0 else 1.0e6)
	var pat: Dictionary = sk["pat"]
	mat.set_shader_parameter("u_pat", float(InkGunSkins.PATTERNS.get(pat["type"], 0)))
	mat.set_shader_parameter("u_pat_s", float(pat["scale"]))
	mat.set_shader_parameter("u_pat_c", rgb(pat["col"]))
	mat.set_shader_parameter("u_glow_c", rgb(sk["glow"]))
	mat.set_shader_parameter("u_shim", float(sk["shimmer"]))
	mat.set_shader_parameter("u_shim_c", rgb(sk["shimCol"] if sk.get("shimCol") != null else "#FFEBB3"))
	mat.set_shader_parameter("u_pat_glow", float(sk["patGlow"]))
	var grad: Variant = sk.get("grad")
	mat.set_shader_parameter("u_grad_c", rgb(grad["from"] if grad != null else "#FFFFFF"))
	mat.set_shader_parameter("u_grad_y", Vector2(float(grad["y0"]), float(grad["y1"])) if grad != null else Vector2(0, 1))
	if rim != null:
		mat.set_shader_parameter("u_rim_c", rgb(rim["color"]))
		mat.set_shader_parameter("u_rim_a", float(rim["amount"]))
	mat.set_meta("ink_skin", sk)
	_register(mat, "gun", uni)
	if rim == null:
		_gun_mats[key] = mat
	return mat


# ------------------------------------------------------------------------------------------------ GLB conversion

## gunskins.js GS.layerOn(name, tier): rarity layer meshes are named *_L<tiers> (digits 1 Standard .. 5 Legendary)
static func layer_on(name: String, tier: String) -> bool:
	var i := name.rfind("_L")
	if i < 0:
		return true
	var digits := name.substr(i + 2)
	if digits.is_empty() or not digits.is_valid_int():
		return true
	return digits.contains(TIER_N.get(tier, "1"))


static func _meshes(root: Node) -> Array:
	var out: Array = root.find_children("*", "MeshInstance3D", true, false)
	if root is MeshInstance3D:
		out.push_front(root)
	return out


static func _set_mat(mi: MeshInstance3D, mat: Material) -> void:
	mi.material_override = mat
	# the shell is pushed outward in the vertex shader and skinned meshes move with their bones: three.js draws these
	# with frustumCulled = false
	mi.extra_cull_margin = 0.5


## Convert an imported Inkbolt GLB subtree the way Inkbolt's loader and its callers dress it:
##   "world"      assets.js: the family material (surface light model on "common" / "kit-*").
##                opts: family (else read from the GLB material name), palette (Texture2D of a kit not in assets/models)
##   "actor"      ai.js AI.mat on the family palette: robot outline set, surface light model 'actor'.
##                opts: family; light_names (Array of node names that take AI.lightMat); key_tint_names ({name: 1 | 2})
##   "viewmodel"  weapons.js W.vmMat / W.vmSkinMat: tactical shading with the arm surfaces, viewmodel outline set, no
##                shadow casting. Guns then take their skin with skin_weapon().
## Returns the main material (shared by the subtree).
static func convert(root: Node, kind: String, opts: Dictionary = {}) -> ShaderMaterial:
	var fam: String = opts.get("family", family_of(root))
	if opts.has("palette"):
		register_palette(fam, opts["palette"])
	var mat: ShaderMaterial
	match kind:
		"world":
			mat = family_material(fam)
			for m: MeshInstance3D in _meshes(root):
				_set_mat(m, mat)
		"actor":
			mat = actor_material(fam, {"uni": opts.get("uni", "robot")})
			var lights: Array = opts.get("light_names", [])
			var keys: Dictionary = opts.get("key_tint_names", {})
			var light_mat: ShaderMaterial = null
			var key_mats := {}
			for m: MeshInstance3D in _meshes(root):
				var n := String(m.name)
				if lights.has(n):
					if light_mat == null:
						light_mat = actor_material(fam, {"light": true})
					_set_mat(m, light_mat)
				elif keys.has(n):
					var kt: int = keys[n]
					if not key_mats.has(kt):
						key_mats[kt] = actor_material(fam, {"key_tint": kt})
					_set_mat(m, key_mats[kt])
				else:
					_set_mat(m, mat)
		"viewmodel":
			mat = tactical_material("weapons" if fam == "" else fam, "vm", ARM_SURF if fam in ["", "weapons"] else null)
			for m: MeshInstance3D in _meshes(root):
				_set_mat(m, mat)
				m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_:
			push_error("InkLook.convert: unknown kind '%s' (world, actor, viewmodel)" % kind)
	return mat


## game/gunskins.js GS.dress + weapons.js skinModel: put the gun's skin material (core/gunskins.js colourway of that
## rarity tier) on WPN_<ID> and WPN_<ID>_Mag and on their rarity layer meshes (*_L<tiers>), and show only the layers of
## that tier. root: any ancestor of the gun nodes (they may have been reparented onto bones). uni "vm" for the gun in
## the hands, "world" for a gun shown in the level. Returns the skin material (null when the gun is not under root).
static func skin_weapon(root: Node, weapon_id: String, tier := "gray", uni := "vm", out_max := 0.0) -> ShaderMaterial:
	var key := "WPN_" + weapon_id.to_upper()
	var mat := gun_material(weapon_id, tier, uni, out_max)
	var found := false
	for n: String in [key, key + "_Mag"]:
		var node: Node = root if String(root.name) == n else root.find_child(n, true, false)
		if node == null:
			continue
		found = true
		if node is MeshInstance3D:
			_set_mat(node, mat)
			(node as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if uni == "vm" else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		for c in node.get_children():
			if c is MeshInstance3D:
				_set_mat(c, mat)
				(c as MeshInstance3D).visible = layer_on(String(c.name), tier)
				(c as MeshInstance3D).cast_shadow = (node as MeshInstance3D).cast_shadow if node is MeshInstance3D else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mat if found else null


# ------------------------------------------------------------------------------------------------ level look

## look.js Look.begin(level): resolve the look of a theme (InkLooks: defaults <- family <- theme) and write every
## shared uniform, the ink sets and the fog. env is the theme's env ({sky, sun, sunColor, fog: {color, near, far},
## clear, far}); post (optional InkPost or Array of them) takes the level's grade. Returns the resolved look.
static func begin_level(theme_id: String, env: Dictionary = {}, post: Variant = null) -> Dictionary:
	var L := InkLooks.resolve(theme_id, env)
	cur = L
	var efog: Dictionary = env.get("fog", {})
	# render.js applyEnv
	fog["on"] = true
	fog["color"] = efog.get("color", "#FFF0DC")
	fog["near"] = float(efog.get("near", 45.0))
	fog["far"] = float(efog.get("far", 120.0))
	var s: Variant = env.get("sun", [0.42, 0.82, 0.38])
	U["u_sun_dir_w"] = _v3(s).normalized()
	U["u_sun_color"] = rgb(env.get("sunColor", "#FFFFFF"))
	if not on:
		outline["world"] = {"ink": PAL["ink"], "base": 0.012, "px": 3.2}
		outline["vm"]["px"] = 2.2
		refresh()
		return L
	U["u_sun_i"] = float(L["sunI"])
	U["u_amb_sky"] = _v3(L["ambSky"])
	U["u_amb_ground"] = _v3(L["ambGround"])
	U["u_amb_i"] = float(L["ambI"])
	U["u_amb_floor"] = float(L["ambFloor"])
	U["u_indoor_amb"] = float(L["indoorAmb"])
	U["u_alb_sat"] = float(L["albSat"])
	U["u_alb_gain"] = float(L["albGain"])
	U["u_alb_ceil"] = float(L["albCeil"])
	U["u_indoor"] = 0.0 if env.get("sky") != null else 1.0
	U["u_sun_fog"] = _v3(L["fog"]["sunGlow"])
	U["u_ink_fade"] = Vector2(float(L["ink"]["fade"][0]), float(L["ink"]["fade"][1]))
	if L.get("sunColor") != null:
		U["u_sun_color"] = rgb(L["sunColor"])
	# fog: near carries the haze length (atmo.js), far stays the theme's wall distance
	fog["near"] = float(L["fog"]["length"])
	if L["fog"].get("color") != null:
		fog["color"] = L["fog"]["color"]
	if L["fog"].get("far") != null:
		fog["far"] = float(L["fog"]["far"])
	# ink: thin, near-black, fading with distance
	outline["world"] = {"ink": L["ink"]["color"], "base": float(L["ink"]["base"]), "px": float(L["ink"]["px"])}
	outline["vm"]["px"] = float(L["ink"]["vmPx"])
	var W: Dictionary = L["water"]
	U["u_water_body"] = float(W["body"])
	U["u_water_flat"] = float(W["flat"])
	U["u_water_col"] = _v3(W["color"])
	U["u_water_refl"] = _v3(W["tint"]) * float(W["refl"])
	U["u_wet"] = float(L.get("wet", 0.0))
	U["u_caustic"] = 1.0 if theme_id == "seabase" else 0.0
	U["u_g_expo"] = float(L["exposure"])
	U["u_g_sat"] = float(L["grade"]["sat"])
	U["u_g_con"] = float(L["grade"]["contrast"])
	U["u_g_lo"] = _v3(L["grade"]["lo"])
	U["u_g_hi"] = _v3(L["grade"]["hi"])
	refresh()
	var seen: Array = []
	var mp: InkPost = _main_post.get_ref() if _main_post != null else null
	for p: Variant in ((post if post is Array else [post]) + [mp]):
		if p != null and not seen.has(p):
			seen.append(p)
			if (p as InkPost).get_meta("ink_graded", true):
				(p as InkPost).apply_look(L, (p as InkPost).get_meta("ink_tier", "high"))
	return L


## look.js Look.end()
static func end_level() -> void:
	cur = {}
	var mp: InkPost = _main_post.get_ref() if _main_post != null else null
	if mp != null:
		mp.apply_look({})
	for f: Dictionary in _flashes:
		f["i"] = 0.0
	U["u_flash_c"] = [Vector4(), Vector4(), Vector4(), Vector4()]
	set_u("u_grid_on", 0.0)


## look.js Look.flash(): a muzzle flash / blast lights the world for a moment (4 slots, linear decay)
static func flash(pos: Vector3, col: Variant = 0xFFB45A, radius := 6.0, life := 0.08, intensity := 1.0, slots := 4) -> void:
	if not on or cur.is_empty():
		return
	var k := 0
	for i in slots:
		if float(_flashes[i]["i"]) <= 0.0:
			k = i
			break
		if float(_flashes[i]["t"]) / float(_flashes[i]["life"]) > float(_flashes[k]["t"]) / float(_flashes[k]["life"]):
			k = i
	var f: Dictionary = _flashes[k]
	f["t"] = 0.0
	f["life"] = life
	f["i"] = intensity
	var c := rgb(col)
	(U["u_flash_p"] as Array)[k] = Vector4(pos.x, pos.y, pos.z, radius)
	(U["u_flash_c"] as Array)[k] = Vector4(c.x, c.y, c.z, intensity)
	_set_all("surface", "", "u_flash_p", U["u_flash_p"])
	_set_all("surface", "", "u_flash_c", U["u_flash_c"])


## every frame (look.js Look.update + GunSkins.tick): time uniforms and flash decay
static func update(dt: float) -> void:
	gun_time += dt
	_set_all("gun", "", "u_time", gun_time)
	if not on:
		return
	U["u_time"] = float(U["u_time"]) + dt
	_set_all("surface", "", "u_time", U["u_time"])
	var dirty := false
	for i in 4:
		var f: Dictionary = _flashes[i]
		if float(f["i"]) <= 0.0:
			continue
		f["t"] = float(f["t"]) + dt
		var a := 1.0 - float(f["t"]) / float(f["life"])
		var c: Vector4 = (U["u_flash_c"] as Array)[i]
		if a <= 0.0:
			f["i"] = 0.0
			c.w = 0.0
		else:
			c.w = float(f["i"]) * a
		(U["u_flash_c"] as Array)[i] = c
		dirty = true
	if dirty:
		_set_all("surface", "", "u_flash_c", U["u_flash_c"])


## the viewmodel light values as they are (gunskins.js VM_LIGHT, R.vmSun.color)
static func set_viewmodel_light(lo: Vector3, hi: Vector3, flash_rgb: Vector3, sun: Vector3) -> void:
	vm_light = {"lo": lo, "hi": hi, "flash": flash_rgb, "sun": sun}
	_set_all("gun", "vm", "u_vm_amb_lo", lo)
	_set_all("gun", "vm", "u_vm_amb_hi", hi)
	_set_all("gun", "vm", "u_vm_flash", flash_rgb)
	_set_all("gun", "vm", "u_light_color", sun)
	_set_all("toon", "vm", "u_light_color", sun)


## look.js updateViewmodel: the viewmodel light link. sample = the light volume where the player stands:
##   {"sky": 0..1 sky visibility, "local": [r, g, b] lamp light, "sun_los": bool clear sight line toward the sun}
## cam_pos: the world camera position (the nearest live flash lights the gun too). Smoothed over 0.15 s.
static func update_viewmodel(dt: float, sample: Dictionary, cam_pos: Vector3) -> void:
	if cur.is_empty() or sample.is_empty():   # look.js: no light volume (yet) -> the light stays as it is
		return
	var sky: float = sample.get("sky", 1.0)
	var loc: Array = sample.get("local", [0.0, 0.0, 0.0])
	var sun_vis := sky * 0.3
	if sky > 0.5:
		sun_vis = sky if sample.get("sun_los", true) else sky * 0.3
	var lum: float = (0.2126 * float(loc[0]) + 0.7152 * float(loc[1]) + 0.0722 * float(loc[2])) * float(cur["grid"]["intensity"])
	var amb: float = float(cur["ambI"]) * (sky + (1.0 - sky) * float(cur["indoorAmb"]))
	var k := minf(1.0, 0.16 + amb * 0.75 + lum * 0.55 + sun_vis * 0.45)
	var tr := 1.0
	var tg := 1.0
	var tb := 1.0
	if lum > 0.02:
		var m := maxf(float(loc[0]), maxf(float(loc[1]), float(loc[2])))
		if m == 0.0:
			m = 1.0
		var w := minf(0.5, lum)
		tr = 1.0 - w + w * float(loc[0]) / m
		tg = 1.0 - w + w * float(loc[1]) / m
		tb = 1.0 - w + w * float(loc[2]) / m
	var a := minf(1.0, dt / 0.15)
	_vm["k"] += (k - float(_vm["k"])) * a
	_vm["r"] += (tr - float(_vm["r"])) * a
	_vm["g"] += (tg - float(_vm["g"])) * a
	_vm["b"] += (tb - float(_vm["b"])) * a
	_vm["sun"] += (sun_vis - float(_vm["sun"])) * a
	var vk: float = _vm["k"]
	var lo := Vector3(0.90 * vk * float(_vm["r"]), 0.82 * vk * float(_vm["g"]), 0.80 * vk * float(_vm["b"]))
	var hi := Vector3(0.95 * vk * float(_vm["r"]), 1.0 * vk * float(_vm["g"]), 1.07 * vk * float(_vm["b"]))
	var sk := 0.55 + 0.45 * float(_vm["sun"])
	var sc: Vector3 = U["u_sun_color"]
	var best := 0.0
	var fl := Vector3.ZERO
	for i in 4:
		var C: Vector4 = (U["u_flash_c"] as Array)[i]
		if C.w <= 0.0:
			continue
		var P: Vector4 = (U["u_flash_p"] as Array)[i]
		var d := Vector3(P.x, P.y, P.z) - cam_pos
		var I := C.w * 1.2 / (1.0 + d.length_squared())
		if I > best:
			best = I
			fl = Vector3(C.x, C.y, C.z) * I
	set_viewmodel_light(lo, hi, fl, sc * sk)


## the smoothed light level around the player (look.js vm.k), for effects that follow it
static func viewmodel_light_level() -> float:
	return _vm["k"]


## look.js Look.lightAt(): light multipliers [r, g, b] 0..1 for unlit things placed in the world (bullet holes,
## splats). sample as update_viewmodel.
static func light_at(sample: Dictionary) -> Vector3:
	if cur.is_empty():
		return Vector3.ONE
	var sky: float = sample.get("sky", 1.0)
	var loc: Array = sample.get("local", [0.0, 0.0, 0.0])
	var sun_vis := sky * 0.3
	if sky > 0.5:
		sun_vis = sky if sample.get("sun_los", true) else sky * 0.3
	var gi: float = cur["grid"]["intensity"]
	var lum := (0.2126 * float(loc[0]) + 0.7152 * float(loc[1]) + 0.0722 * float(loc[2])) * gi
	var amb: float = float(cur["ambI"]) * (sky + (1.0 - sky) * float(cur["indoorAmb"]))
	var k := minf(1.0, 0.12 + amb * 0.8 + lum * 0.6 + sun_vis * 0.5)
	var t := Vector3.ONE
	if lum > 0.02:
		var m := maxf(float(loc[0]), maxf(float(loc[1]), float(loc[2])))
		if m == 0.0:
			m = 1.0
		var w := minf(0.5, lum)
		t = Vector3(1.0 - w + w * float(loc[0]) / m, 1.0 - w + w * float(loc[1]) / m, 1.0 - w + w * float(loc[2]) / m)
	return t * k


## render.js cloak / robotHull (Undercover)
static func set_cloak(amount: float, hull_k := 1.0) -> void:
	cloak = amount
	robot_hull = hull_k
	_set_all("", "", "u_cloak", amount)
	_set_all("", "robot", "u_hull_k", hull_k)


# ------------------------------------------------------------------------------------------------ view set-up

## An Environment that leaves the shaders' output alone: clear colour background, Linear tonemapper, no glow, no fog,
## no ambient light, no adjustments. Use it (or the same settings) on every camera that draws look materials.
static func make_environment(clear: Variant = 0x15121C) -> Environment:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = buffer_color(clear)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color.BLACK
	env.ambient_light_energy = 0.0
	env.reflected_light_source = Environment.REFLECTION_SOURCE_DISABLED
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.tonemap_exposure = 1.0
	env.tonemap_white = 1.0
	env.glow_enabled = false
	env.fog_enabled = false
	env.volumetric_fog_enabled = false
	env.ssao_enabled = false
	env.ssil_enabled = false
	env.sdfgi_enabled = false
	env.adjustment_enabled = false
	env.set_meta("ink_env", true)
	return env


## the vertical FOV of the viewmodel camera for a viewport aspect (render.js applyFov: 58 deg in landscape)
static func viewmodel_fov(aspect: float) -> float:
	return VM_FOV if aspect >= 1.0 else minf(88.0, VM_FOV / sqrt(aspect))


## Inkbolt's viewmodel scene (render.js R.vmScene / R.vmCam / R.vmSun) for a SubViewport overlay:
## camera 58 deg vertical, near 0.01, far 10; transparent background; an Environment that changes nothing.
## The scene's only light is R.vmSun at (0.3, 0.9, 0.5) in CAMERA space: the viewmodel shaders take it as a uniform
## (their light does not turn with the world), so the viewport needs no Light3D and no ambient light.
## tier: "high" 4x MSAA, "medium" 2x, else none (post.js SAMPLES).
##
## HOW IT REACHES THE SCREEN (post.js: the viewmodel is drawn into the world's target after a depth clear, then ONE
## bloom + grade runs on the finished frame). The SubViewport must sit in a SubViewportContainer of the viewport whose
## camera draws the world. The InkPost of that world camera lays the viewmodel picture over the world before its
## passes (InkPost.set_viewmodel); the container then draws nothing. InkLook links the two by itself and keeps the
## link when the world camera changes. Where no InkPost runs (no RenderingDevice, or a tier without post with
## display_buffer off) the container shows the viewport with premultiplied-alpha blending instead.
static func setup_viewmodel_view(sv: SubViewport, cam: Camera3D, tier := "high") -> void:
	sv.transparent_bg = true
	sv.msaa_3d = Viewport.MSAA_4X if tier == "high" else (Viewport.MSAA_2X if tier == "medium" else Viewport.MSAA_DISABLED)
	sv.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	sv.use_taa = false
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	var size := sv.size
	cam.fov = viewmodel_fov(float(size.x) / maxf(1.0, float(size.y)))
	cam.near = VM_NEAR
	cam.far = VM_FAR
	var env := make_environment(0x000000)
	env.background_mode = Environment.BG_CLEAR_COLOR
	cam.environment = env
	# the viewmodel camera never has a post of its own
	cam.set_meta("ink_no_post", true)
	if cam.compositor != null:
		var keep: Array[CompositorEffect] = []
		for e: CompositorEffect in cam.compositor.compositor_effects:
			if not (e is InkPost):
				keep.append(e)
		cam.compositor.compositor_effects = keep
	var known := false
	for v: Dictionary in _vm_views:
		if (v["sv"] as WeakRef).get_ref() == sv:
			v["cam"] = weakref(cam)
			known = true
	if not known:
		_vm_views.append({"sv": weakref(sv), "cam": weakref(cam), "post": null})
	# a scene that is not ported (see _foreign_env): decide now, before the viewmodel's materials are made
	if sv.is_inside_tree() and sv.get_parent() != null:
		var wcam := sv.get_parent().get_viewport().get_camera_3d()
		if wcam != null and wcam != cam and post_of(wcam) == null and _foreign_env(wcam):
			_leave_display_mode(wcam)
	_ensure_ticker()
	_link_views()


## the world view: MSAA of the tier (post.js SAMPLES: high 4, medium 2), no engine AA / TAA, and the clear colour.
## Inkbolt's world camera: near 0.1, far 420 (env.far overrides), horizontal FOV 100 (render.js vfov()).
static func setup_world_view(vp: Viewport, cam: Camera3D = null, tier := "high", clear: Variant = 0x15121C) -> void:
	vp.msaa_3d = Viewport.MSAA_4X if tier == "high" else (Viewport.MSAA_2X if tier == "medium" else Viewport.MSAA_DISABLED)
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	vp.use_taa = false
	if cam != null:
		cam.environment = make_environment(clear)
	_ensure_ticker()


## render.js R.vfov(): the horizontal FOV setting -> the camera's vertical FOV (portrait keeps the setting)
static func vfov(hfov_deg: float, aspect: float) -> float:
	var h := deg_to_rad(hfov_deg)
	var v := 2.0 * atan(tan(h / 2.0) / maxf(aspect, 1e-3))
	return minf(rad_to_deg(v), hfov_deg)


## the InkPost on a camera, or null
static func post_of(cam: Camera3D) -> InkPost:
	if cam == null or cam.compositor == null:
		return null
	for e: CompositorEffect in cam.compositor.compositor_effects:
		if e is InkPost:
			return e
	return null


static func _attach_post(cam: Camera3D, post: InkPost) -> void:
	var comp := cam.compositor if cam.compositor != null else Compositor.new()
	var fx: Array[CompositorEffect] = []
	for e: CompositorEffect in comp.compositor_effects:
		if not (e is InkPost):
			fx.append(e)
	fx.append(post)
	comp.compositor_effects = fx
	cam.compositor = comp


## post.js: attach the look's post stack (bloom, exposure, saturation, split tone, contrast, shoulder, vignette,
## grain, dither) to the WORLD camera. The viewmodel SubViewport set up with setup_viewmodel_view() is laid into the
## same frame before the passes (one bloom and one grade for world + gun, as Inkbolt); the HUD is 2D and is never
## graded. Returns the InkPost; begin_level(theme, env, post) applies the level's grade (it is applied here already
## when a level is running). Calling it again on the same camera returns the same InkPost with the new tier.
## tier: "high" (5 bloom levels) | "medium" (3); "low" / "potato" have no post in Inkbolt: the in-material grade is
## turned on and null is returned (with display_buffer on, a decode-only InkPost is attached and returned instead).
## overlay = true (kept for older call sites): cam is a viewmodel camera; it gets no post of its own, the world
## camera's InkPost is returned (made if needed).
static func install_post(cam: Camera3D, tier := "high", overlay := false) -> InkPost:
	_ensure_ticker()
	if overlay:
		var sv := cam.get_viewport() as SubViewport
		var host: Viewport = sv.get_parent().get_viewport() if sv != null and sv.get_parent() != null else null
		var wcam: Camera3D = host.get_camera_3d() if host != null else null
		if wcam == null or wcam == cam:
			return InkPost.new()   # not in the tree yet: the link is made by the ticker; this one is never drawn
		var wp := install_post(wcam, tier)
		_link_views()
		return wp if wp != null else InkPost.new()
	var graded := on and (tier == "high" or tier == "medium")
	if not graded:
		set_u("u_grade_in_material", on)
		if not display_buffer or RenderingServer.get_rendering_device() == null:
			return null
	var post := post_of(cam)
	if post == null:
		if cam.is_inside_tree() and _foreign_env(cam):
			_leave_display_mode(cam)
		post = InkPost.new()
		_attach_post(cam, post)
	post.levels = 5 if tier == "high" else 3
	post.display_buffer = display_buffer
	post.set_meta("ink_auto", false)
	post.set_meta("ink_tier", tier)
	post.set_meta("ink_graded", graded)
	# no level look yet (post.js P.applyLook(null)): the picture goes through unchanged; low tiers with a
	# display-referred buffer: the effect only decodes
	post.identity = true
	if graded:
		set_u("u_grade_in_material", false)
		if not cur.is_empty():
			post.apply_look(cur, tier)
	if cam.is_inside_tree() and cam.get_viewport() == cam.get_tree().root:
		_main_post = weakref(post)
	_link_views()
	return post


## ONE CALL for the player's cameras (render.js R.init + post.js): the world camera of the window and the viewmodel
## overlay. world_cam: the player's Camera3D; sv / vm_cam: the viewmodel SubViewport (child of a full-rect
## SubViewportContainer, stretch on) and its camera. Sets MSAA, the viewmodel lens and neutral Environment, and
## installs the post stack with the viewmodel merged into the frame. clear: the world clear colour (display value) for
## a fresh make_environment() on the world camera; null keeps the world's Environment as it is (it must then be a
## make_environment() one: Linear tonemapper, no glow / fog / ambient). Returns the InkPost (null on tiers without
## post when display_buffer is off). Safe to call again (a tier change, a new camera).
static func attach_player_view(world_cam: Camera3D, sv: SubViewport = null, vm_cam: Camera3D = null, tier := "high", clear: Variant = null) -> InkPost:
	var vp := world_cam.get_viewport()
	if vp != null:
		setup_world_view(vp, world_cam if clear != null else null, tier, clear if clear != null else 0x15121C)
	else:   # not in the tree yet: call again from _ready for the MSAA setting; the Environment and post can be set now
		if clear != null:
			world_cam.environment = make_environment(clear)
	if sv != null and vm_cam != null:
		setup_viewmodel_view(sv, vm_cam, tier)
	var post := install_post(world_cam, tier)
	_link_views()
	return post


## Called by scripts/weapons/viewmodel.gd when it enters the tree: if the viewmodel sits in a SubViewport overlay
## that nobody has set up yet (attach_player_view / setup_viewmodel_view), do it now, so the arms and gun always get
## Inkbolt's lens, light and the shared bloom + grade. The world's Environment is left alone (a world without any
## gets the neutral one). Does nothing when already set up or when the viewmodel is not in a SubViewport overlay.
static func adopt_viewmodel(node: Node, tier := "high") -> void:
	var sv := node.get_viewport() as SubViewport
	if sv == null or not (sv.get_parent() is SubViewportContainer):
		return
	var vm_cam := sv.get_camera_3d()
	if vm_cam == null:
		return
	for v: Dictionary in _vm_views:
		if (v["sv"] as WeakRef).get_ref() == sv:
			return
	var host := sv.get_parent().get_viewport()
	var wcam: Camera3D = host.get_camera_3d() if host != null else null
	if wcam == null or wcam == vm_cam:
		setup_viewmodel_view(sv, vm_cam, tier)
		return
	var bare := wcam.environment == null and (wcam.get_world_3d() == null or wcam.get_world_3d().environment == null)
	if not bare and _foreign_env(wcam) and post_of(wcam) == null:
		_leave_display_mode(wcam)
	attach_player_view(wcam, sv, vm_cam, tier, 0x15121C if bare else null)


# A camera whose Environment was not made by make_environment() and that nobody gave a post: a scene that does not
# follow the look's colour rule (StandardMaterial3D world, engine tonemapping / fog / glow).
static func _foreign_env(cam: Camera3D) -> bool:
	var env: Environment = cam.environment if cam.environment != null else (cam.get_world_3d().environment if cam.get_world_3d() != null else null)
	return env != null and not env.has_meta("ink_env")


# Such a scene cannot use a display-referred buffer (its own materials would come out too dark): fall back to linear
# light for the whole run. Look materials follow (refresh); the ink edges are then resolved in linear light.
static func _leave_display_mode(cam: Camera3D) -> void:
	if not display_buffer:
		return
	display_buffer = false
	refresh()
	for p: InkPost in [post_of(cam), _main_post.get_ref() if _main_post != null else null]:
		if p != null:
			p.display_buffer = false
	push_warning("InkLook: camera '%s' draws with an Environment that was not made by InkLook.make_environment(): the scene is treated as not ported (StandardMaterial3D world) and InkLook.display_buffer is switched off for this run. A ported level calls InkLook.attach_player_view(cam, sv, vm_cam, tier, clear_colour) or InkLook.setup_world_view() first." % cam.name)


# keeps every viewmodel overlay linked to the InkPost of the camera that draws the world under it, and the window's
# current camera decoded / graded. Runs when views are set up and once a frame from the ticker (cheap: a few lookups).
static func _link_views() -> void:
	var tree := Engine.get_main_loop() as SceneTree
	if tree == null or tree.root == null:
		return
	var has_rd := RenderingServer.get_rendering_device() != null
	# the window's current camera: the graded post follows it; with a display-referred buffer it must at least decode
	var rcam := tree.root.get_camera_3d()
	if has_rd and rcam != null and not rcam.get_meta("ink_no_post", false):
		var rp := post_of(rcam)
		var mp: InkPost = _main_post.get_ref() if _main_post != null else null
		if rp == null or (rp != mp and rp.get_meta("ink_auto", false)):
			if mp != null:
				_attach_post(rcam, mp)
			elif rp == null and display_buffer:
				if _foreign_env(rcam):
					_leave_display_mode(rcam)
					return _link_views()
				var ap := InkPost.new()
				ap.identity = true
				ap.display_buffer = true
				ap.set_meta("ink_auto", true)
				_attach_post(rcam, ap)
	var keep: Array = []
	for v: Dictionary in _vm_views:
		var sv: SubViewport = (v["sv"] as WeakRef).get_ref()
		var prev: InkPost = (v["post"] as WeakRef).get_ref() if v["post"] != null else null
		if sv == null or not is_instance_valid(sv):
			if prev != null:
				prev.set_viewmodel(null)
			continue
		keep.append(v)
		if not sv.is_inside_tree():
			continue
		var box := sv.get_parent() as SubViewportContainer
		var host: Viewport = sv.get_parent().get_viewport() if sv.get_parent() != null else null
		var wcam: Camera3D = host.get_camera_3d() if host != null else null
		var post: InkPost = post_of(wcam) if has_rd and wcam != null else null
		if post != prev:
			if prev != null:
				prev.set_viewmodel(null)
			if post != null:
				post.set_viewmodel(sv)
			v["post"] = weakref(post) if post != null else null
		elif post != null and post.vm_viewport != sv.get_viewport_rid():
			post.set_viewmodel(sv)
		# 16-bit float target: keeps the headroom above 1.0 the bloom needs and skips Godot's own encode
		var hdr := post != null or display_buffer
		if sv.use_hdr_2d != hdr:
			sv.use_hdr_2d = hdr
		if box != null:
			if post != null:
				if _nothing_mat == null:
					_nothing_mat = ShaderMaterial.new()
					var sh := Shader.new()
					sh.code = "shader_type canvas_item;\nrender_mode blend_premul_alpha;\nvoid fragment() { COLOR = vec4(0.0); }\n"
					_nothing_mat.shader = sh
				if box.material != _nothing_mat:
					box.material = _nothing_mat
			else:
				# the overlay holds premultiplied colour (multisample edges of a transparent target)
				if _premult_mat == null:
					_premult_mat = CanvasItemMaterial.new()
					_premult_mat.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
				if box.material != _premult_mat:
					box.material = _premult_mat
	_vm_views = keep


# ------------------------------------------------------------------------------------------------ code-built hulls

## render.js Geo.boxHull(): the inverted ink shell of an axis-aligned box, appended to SurfaceTool-style arrays.
## Shell vertices: NORMAL = unit corner direction, UV2.x = its length (sqrt(3) * hull_scale), reversed winding.
static func add_box_hull(verts: PackedVector3Array, normals: PackedVector3Array, uv2: PackedVector2Array, indices: PackedInt32Array, centre: Vector3, size: Vector3, hull_scale := 1.0) -> void:
	var b := verts.size()
	var h := size * 0.5
	for i in 8:
		var d := Vector3(1.0 if (i & 1) else -1.0, 1.0 if (i & 2) else -1.0, 1.0 if (i & 4) else -1.0)
		verts.append(centre + d * h)
		normals.append(d.normalized())
		uv2.append(Vector2(d.length() * hull_scale, 0.0))
	var q := [[1, 3, 7, 5], [0, 4, 6, 2], [2, 6, 7, 3], [0, 1, 5, 4], [4, 5, 7, 6], [0, 2, 3, 1]]
	for Q: Array in q:
		# three.js order (b+Q0, b+Q2, b+Q1), (b+Q0, b+Q3, b+Q2) is counter-clockwise from inside; Godot's front faces
		# are clockwise, so the same triangles are emitted with two indices swapped
		indices.append_array(PackedInt32Array([b + Q[0], b + Q[1], b + Q[2], b + Q[0], b + Q[2], b + Q[3]]))
