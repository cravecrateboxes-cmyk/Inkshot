class_name ZoneLook
extends Node3D
## The MAP LOOK: everything Inkbolt's tactical look does to a level when it starts and while it runs.
## Port of look.js Look.begin / Look.update (the level part) with:
##   atmo.js       sky dome (gradient, sun glow and disc, soft clouds), dust motes, lamp cones  (the haze itself is
##                 in the look shaders: InkLook fog uniforms, near = haze length)
##   surface.js    the detail texture array of every 'world' surface (S.loadDetail), the floor class of code-built floors
##   lightgrid.js  the light volume: emitters found in the map's own lamps, baked cells, sky visibility; CPU sample
##   dress.js      decals on floors and walls, clutter pieces
##   shadows.js    the sun shadow map (ZoneShadows)
##
## WHERE THE DATA COMES FROM. The light volume and the dressing are made by Inkbolt's own lightgrid.js and dress.js,
## run unmodified on the built level by tools/world/export_look.js, and stored in data/inkbolt/world/look/<plan>.json
## (checked against the real game in a browser by tools/world/compare_look.js). Both are fixed once a level is built
## (the volume is baked once per level in Inkbolt too), so nothing is lost by baking them ahead; this file turns them
## into textures and meshes. Sky, shadows, haze, dust and cones run live.
##
## USE (ZoneWorld.begin_look() does all of it):
##   var look := ZoneLook.new(); zone_world.add_child(look); look.begin(zone_world, post)
##   look.update(delta, camera, player_feet)        # every frame, before drawing
##   cam.environment = InkLook.make_environment(look.clear_color())
##   look.sample_at(x, y, z)                        # light volume on the CPU: { local: [r, g, b], sky }

const LOOK_DIR := "res://data/inkbolt/world/look/"
const TEX_DIR := "res://assets/textures/world/"
const SH_DIR := "res://shaders/world/"
const SLICE_DY := 2.6
const BOX := 14.0
## atmo.js DUST
const DUST := {
	"wind": {"n": 1.0, "col": [1.0, 0.92, 0.80], "size": 0.05, "fall": 0.02, "drift": 0.35}, "beams": {"n": 0.8, "col": [1.0, 0.95, 0.85], "size": 0.04, "fall": 0.01, "drift": 0.08},
	"heavy": {"n": 1.0, "col": [0.95, 0.92, 0.88], "size": 0.045, "fall": 0.02, "drift": 0.06}, "motes": {"n": 0.7, "col": [1.0, 0.94, 0.80], "size": 0.035, "fall": 0.005, "drift": 0.05},
	"pollen": {"n": 0.6, "col": [1.0, 0.97, 0.75], "size": 0.05, "fall": 0.03, "drift": 0.25}, "snow": {"n": 1.2, "col": [1.0, 1.0, 1.0], "size": 0.08, "fall": 0.7, "drift": 0.3},
	"embers": {"n": 0.5, "col": [1.0, 0.55, 0.2], "size": 0.06, "fall": -0.4, "drift": 0.2}}

## game.js TIERS: the fog wall cap per graphics tier (m)
const TIER_FOG := {"high": 120.0, "medium": 100.0, "low": 80.0, "potato": 60.0}

## graphics tier (looks.js LOOKS.tiers): shadow map size and type, detail projections, dust, dressing density
static var tier := "high"
## where look files are read from
static var look_dir := LOOK_DIR

var zw: ZoneWorld
var look := {}                 # the resolved look (InkLook.cur)
var data := {}                 # the look file
var shadows: ZoneShadows
var sky: MeshInstance3D
var grid := {}                 # { ox, oz, W, H, n, y0, data: PackedFloat32Array (rgb light, sky), tex }
var lights: Array = []         # emitters [x, y, z, s, r, g, b, ny, lamp] (lightgrid.js V.lights)
var dress_meshes: Array = []
var dust: MeshInstance3D
var cones: MultiMeshInstance3D
var report := {}               # what begin() built (counts, ms)

var _t := 0.0
var _cone_last := -1.0
var _cone_list: Array = []
var _dust_def := {}
static var _detail: TextureLayered
static var _decal_mat: ShaderMaterial


# ------------------------------------------------------------------------------------------------ materials

## A look material of InkLook ('world', 'decal' or 'actor' kind) moved onto the map shaders: the same uniforms and
## maths plus the sun shadow map. The map's own materials come through here; robots, troopers, drops and pickups
## receive the sun shadow as in Inkbolt (shadows.js markActors) once their material does too:
##   mat = ZoneLook.with_shadow(InkLook.actor_material("bots"))
## Other materials (classic toon, guns) are returned unchanged.
static func with_shadow(mat: ShaderMaterial) -> ShaderMaterial:
	if mat == null or mat.shader == null:
		return mat
	var p := mat.shader.resource_path
	if p.ends_with("/ink_world.gdshader"):
		mat.shader = load(SH_DIR + "zone_world.gdshader")
	elif p.ends_with("/ink_decal.gdshader"):
		mat.shader = load(SH_DIR + "zone_decal.gdshader")
	elif p.ends_with("/ink_actor.gdshader"):
		mat.shader = load(SH_DIR + "zone_actor.gdshader")
	return mat


## dress.js material(): look 'decal' on the decal atlas, flat surface class 1 gloss 0.12, alpha blended, no depth write
static func decal_material() -> ShaderMaterial:
	if _decal_mat != null and is_instance_valid(_decal_mat):
		return _decal_mat
	_decal_mat = with_shadow(InkLook.toon_material({"look": "decal", "map": load(TEX_DIR + "decals.webp"), "surf": InkLook.surf_flat(1, 0.12)}))
	# surface.js: a material WITH a map reads its surface from uSurf, and S.patch gives a material without a family
	# texture S.texFor('') (every cell class 0): the flat vector above is never read for decals, exactly as in Inkbolt
	_decal_mat.set_shader_parameter("u_surf", InkLook.surf_texture(""))
	_decal_mat.render_priority = 2   # three: renderOrder 2
	return _decal_mat


## surface.js S.loadDetail: R albedo, G gloss, B / A normal x / y; repeat, trilinear, anisotropy (sampler hints)
static func detail_texture() -> TextureLayered:
	if _detail == null:
		_detail = load(TEX_DIR + "detail.png") as TextureLayered
	return _detail


# ------------------------------------------------------------------------------------------------ level start

## look.js Look.begin(level). post: an InkPost or an Array of them (they take the level's grade). player: the feet
## position the shadow box starts on. Returns the resolved look.
func begin(world: ZoneWorld, post: Variant = null, player := Vector3.ZERO) -> Dictionary:
	end()
	zw = world
	var t0 := Time.get_ticks_msec()
	var env: Dictionary = zw.theme.get("env", {})
	# sun, ambient, albedo grade, fog (near = haze length), ink widths, water, grade: InkLook.begin_level
	look = InkLook.begin_level(zw.theme_id, env, post)
	_apply_fog_far(env)
	report = {"look": InkLook.on, "decals": 0, "clutter": 0, "lights": 0, "grid": "", "shadows": false, "dust": "", "cones": 0}
	if not InkLook.on:
		_sky_install(env)   # ?look=classic: the five-band sky, puff clouds stay, nothing else
		return look
	var T := InkLooks.tier(tier)
	# the code-built floors / walls / roofs: the theme's floor class
	if look.get("floor") is Dictionary:
		var gm := ZoneMesher.material({"k": "ground"}) as ShaderMaterial
		if gm != null:
			gm.set_shader_parameter("u_surf_flat", InkLook.surf_flat(int(look["floor"]["cls"]), float(look["floor"]["gloss"])))
	# the detail array (surface.js: uDetailOn once the textures are in)
	if int(T.get("detail", 0)) > 0 and detail_texture() != null:
		InkLook.set_u("u_detail", detail_texture())
		InkLook.set_u("u_detail_on", 1.0)
	else:
		InkLook.set_u("u_detail_on", 0.0)
	# sky and the comic puff clouds (kept for classic only)
	_sky_install(env)
	var seen := {}
	for cl in zw.clouds:
		var m := cl.get("mesh") as Node3D
		if m != null and not seen.has(m):
			seen[m] = true
			m.visible = false
	# the look file: decals + clutter (before shadows and the light volume, as Look.begin), then the volume
	var v: Variant = ZoneData.read_json(look_dir + zw.plan_id + ".json")
	data = v if v is Dictionary and int((v as Dictionary).get("format", 0)) == 1 else {}
	if data.is_empty():
		push_warning("ZoneLook: no look file for '%s' (node tools/world/export_look.js --plans %s): no light volume, no dressing" % [zw.plan_id, zw.plan_id])
	else:
		_dress_build(float(T.get("density", 1.0)))
	shadows = ZoneShadows.new()
	shadows.name = "Shadows"
	add_child(shadows)
	shadows.begin(zw, T, player)
	report["shadows"] = shadows.on
	if not data.is_empty():
		_grid_begin()
	_extras_begin(T)
	report["ms"] = Time.get_ticks_msec() - t0
	return look


## render.js applyFogFar: the fog wall distance is the theme's, capped by the graphics tier (game.js TIERS: 120 m on
## high); a theme with fog.tierScale scales its own distance by the tier instead (high = x1). With the look on, the
## fog start carries the haze length; classic keeps the theme's start, at most 55 % of the end.
func _apply_fog_far(env: Dictionary) -> void:
	var efog: Dictionary = env.get("fog", {})
	var t: float = TIER_FOG.get(tier, 120.0)
	var e := float(efog.get("far", 120.0))
	if InkLook.on and look.get("fog") is Dictionary and look["fog"].get("far") != null:
		e = float(look["fog"]["far"])
	var far := e * t / 120.0 if efog.get("tierScale", false) else minf(e, t)
	InkLook.fog["far"] = far
	if not InkLook.on:
		InkLook.fog["near"] = minf(float(efog.get("near", 45.0)), far * 0.55)
	InkLook.refresh()


## render.js applyEnv: the background colour behind the sky dome (indoor themes have no dome)
func clear_color() -> Variant:
	var env: Dictionary = zw.theme.get("env", {}) if zw != null else {}
	var fog: Dictionary = env.get("fog", {})
	return env.get("clear", fog.get("color", "#15121C"))


## render.js applyEnv: env.far, else 420
func camera_far() -> float:
	return float(zw.theme.get("env", {}).get("far", 420.0)) if zw != null else 420.0


# atmo.js skyInstall / skyApply on render.js makeSky's dome
func _sky_install(env: Dictionary) -> void:
	var s: Variant = env.get("sky")
	if not (s is Array):
		return   # indoors: no dome (R.sky.visible = false), the clear colour shows
	var sm := SphereMesh.new()
	sm.radius = 300.0
	sm.height = 600.0
	sm.radial_segments = 24
	sm.rings = 11      # three: SphereGeometry(300, 24, 12)
	sky = MeshInstance3D.new()
	sky.name = "Sky"
	sky.mesh = sm
	sky.top_level = true
	sky.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sky.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))   # frustumCulled = false
	var mat := ShaderMaterial.new()
	mat.shader = load(SH_DIR + "zone_sky.gdshader")
	mat.set_shader_parameter("top", InkLook.rgb((s as Array)[0]))
	mat.set_shader_parameter("horizon", InkLook.rgb((s as Array)[1]))
	var ls: Dictionary = look.get("sky", {})
	mat.set_shader_parameter("u_classic", not InkLook.on)
	mat.set_shader_parameter("u_clouds", float(ls.get("clouds", 0.5)))
	mat.set_shader_parameter("u_disc", 1.0 if ls.get("sunDisc", true) else 0.0)
	mat.render_priority = -10
	InkLook._register(mat, "surface", "world")   # sun direction, sun glow colour, cloak, display buffer switch
	sky.material_override = mat
	add_child(sky)
	sky.global_transform = Transform3D.IDENTITY


# ------------------------------------------------------------------------------------------------ dressing (dress.js)

func _dress_build(density: float) -> void:
	var rules: Variant = look.get("dress")
	if not (rules is Dictionary) or (rules as Dictionary).get("off", false) or density <= 0.0:
		return
	var names: Array = data.get("pieces", [])
	var zl: Array = data.get("zones", [])
	for i in mini(zl.size(), zw.zones.size()):
		var Zd: Dictionary = zl[i]
		var group := zw.zones[i].group
		if Zd.get("decals") is Dictionary:
			var D: Dictionary = Zd["decals"]
			var arr := []
			arr.resize(Mesh.ARRAY_MAX)
			var P := ZoneData.vec3s(D["p"])
			arr[Mesh.ARRAY_VERTEX] = P
			arr[Mesh.ARRAY_NORMAL] = ZoneData.vec3s(D["n"])
			arr[Mesh.ARRAY_COLOR] = ZoneData.colors(D["c"])        # tint rgb, strength in alpha
			var uv := ZoneData.vec2s(D["uv"])
			for k in uv.size():
				uv[k].y = 1.0 - uv[k].y                              # three loads the atlas flipped (flipY): v = 1 is the top row
			arr[Mesh.ARRAY_TEX_UV] = uv
			var uv2 := PackedVector2Array()
			uv2.resize(P.size())                                    # no outline shell (aHull = 0)
			arr[Mesh.ARRAY_TEX_UV2] = uv2
			var I := ZoneData.i32(D["idx"])
			for t in range(0, I.size() - 2, 3):                     # three front faces are counter-clockwise
				var b := I[t + 1]
				I[t + 1] = I[t + 2]
				I[t + 2] = b
			arr[Mesh.ARRAY_INDEX] = I
			var am := ArrayMesh.new()
			am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			var mi := MeshInstance3D.new()
			mi.name = "Decals%d" % i
			mi.mesh = am
			mi.material_override = decal_material()
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.set_meta("dress", true)
			mi.set_meta("noShadow", true)
			group.add_child(mi)
			dress_meshes.append(mi)
			report["decals"] += int(D["t"]) / 2
		if Zd.get("clutter") is Dictionary and ZoneKits.load_family("dress"):
			var R := ZoneMesher.merge(Zd["clutter"], names)
			if R["mesh"] != null:
				var cm := MeshInstance3D.new()
				cm.name = "Clutter%d" % i
				cm.mesh = R["mesh"]
				cm.material_override = InkLook.family_material("dress")   # assets.js A.mat.dress: not a 'world' family (classic toon ramp)
				cm.set_meta("dress", true)
				group.add_child(cm)
				dress_meshes.append(cm)
				report["clutter"] += int(Zd["clutter"]["n"])


# ------------------------------------------------------------------------------------------------ light volume (lightgrid.js)

func _grid_begin() -> void:
	var G: Dictionary = data.get("grid", {})
	if G.is_empty():
		return
	var W := int(G["W"])
	var H := int(G["H"])
	var n := int(G["n"])
	var bytes := ZoneData.u8(G["bytes"])
	if bytes.size() != W * H * n * 4:
		push_error("ZoneLook: light volume size mismatch in the look file of " + zw.plan_id)
		return
	# lightgrid.js: a 2D atlas of the Y slices, RGBA8 (rgb = sqrt(light / 4), a = sky visibility), bilinear, clamped
	var img := Image.create_from_data(W, H * n, false, Image.FORMAT_RGBA8, bytes)
	var tex := ImageTexture.create_from_image(img)
	grid = {"ox": float(G["ox"]), "oz": float(G["oz"]), "W": W, "H": H, "n": n, "y0": float(G["y0"]), "data": ZoneData.f32(G["data"]), "tex": tex}
	lights = data.get("lights", [])
	InkLook.set_u("u_grid", tex)
	InkLook.set_u("u_grid_o", Vector4(float(G["ox"]), float(G["oz"]), 1.0 / W, 1.0 / H))
	InkLook.set_u("u_grid_y", Vector4(float(G["y0"]), SLICE_DY, float(n), 0.5 / H))
	InkLook.set_u("u_grid_i", float(look["grid"]["intensity"]))
	InkLook.set_u("u_grid_on", 1.0)
	report["grid"] = "%dx%dx%d" % [W, H, n]
	report["lights"] = lights.size()


## lightgrid.js LG.sampleAt: the volume on the CPU. Returns { local: [r, g, b] linear lamp light, sky: 0..1 }
## ({} when the level has no volume).
func sample_at(x: float, y: float, z: float) -> Dictionary:
	if grid.is_empty():
		return {}
	var W: int = grid["W"]
	var H: int = grid["H"]
	var n: int = grid["n"]
	var d: PackedFloat32Array = grid["data"]
	var fx: float = x - float(grid["ox"]) - 0.5
	var fz: float = z - float(grid["oz"]) - 0.5
	var fy := clampf((y - float(grid["y0"])) / SLICE_DY, 0.0, float(n - 1))
	var i0 := clampi(floori(fx), 0, W - 1)
	var j0 := clampi(floori(fz), 0, H - 1)
	var s0 := floori(fy)
	var i1 := mini(W - 1, i0 + 1)
	var j1 := mini(H - 1, j0 + 1)
	var s1 := mini(n - 1, s0 + 1)
	var tx := clampf(fx - i0, 0.0, 1.0)
	var tz := clampf(fz - j0, 0.0, 1.0)
	var ty := fy - s0
	var out := [0.0, 0.0, 0.0, 0.0]
	for ch in 4:
		var v := 0.0
		for S: Array in [[s0, 1.0 - ty], [s1, ty]]:
			var b: int = int(S[0]) * W * H
			var a0 := d[(b + j0 * W + i0) * 4 + ch] * (1.0 - tx) + d[(b + j0 * W + i1) * 4 + ch] * tx
			var a1 := d[(b + j1 * W + i0) * 4 + ch] * (1.0 - tx) + d[(b + j1 * W + i1) * 4 + ch] * tx
			v += (a0 * (1.0 - tz) + a1 * tz) * float(S[1])
		out[ch] = v
	return {"local": [out[0], out[1], out[2]], "sky": out[3]}


## look.js updateViewmodel's sample: the volume 0.4 m below the eye plus one sight line toward the sun, in the form
## InkLook.update_viewmodel() takes
func viewmodel_sample(eye: Vector3) -> Dictionary:
	var s := sample_at(eye.x, eye.y - 0.4, eye.z)
	if s.is_empty():
		return {}
	var d: Vector3 = InkLook.U["u_sun_dir_w"]
	s["sun_los"] = zw.world.los(eye.x, eye.y, eye.z, eye.x + d.x * 60.0, eye.y + d.y * 60.0, eye.z + d.z * 60.0) if float(s["sky"]) > 0.5 else false
	return s


## look.js Look.lightAt: the light level for unlit things placed in the world (bullet holes, scorch marks): rgb
## multipliers 0..1 (Vector3.ONE without a volume)
func light_at(x: float, y: float, z: float) -> Vector3:
	var s := sample_at(x, y, z)
	if s.is_empty():
		return Vector3.ONE
	var d: Vector3 = InkLook.U["u_sun_dir_w"]
	s["sun_los"] = float(s["sky"]) > 0.5 and zw.world.los(x + d.x * 0.3, y + d.y * 0.3, z + d.z * 0.3, x + d.x * 60.0, y + d.y * 60.0, z + d.z * 60.0)
	return InkLook.light_at(s)


# ------------------------------------------------------------------------------------------------ impacts by material (surface.js Stage 12)

static var _piece_cls := {}
var _wall_cls := -1

## surface.js S.pieceClass(name): the surface class (data/surfaces: 0 painted metal .. 15 emissive) covering most of a
## kit piece's area (palette cell of each triangle, outline shell skipped). Cached per piece; 1 when unknown.
static func piece_class(name: String) -> int:
	if _piece_cls.has(name):
		return _piece_cls[name]
	var P := ZoneKits.piece(name)
	var T: Variant = (InkLook.surfaces()["families"] as Dictionary).get(ZoneKits.family_of(name)) if not P.is_empty() else null
	if P.is_empty() or T == null:
		_piece_cls[name] = 1
		return 1
	var cls: Array = T["cls"]
	var V: PackedVector3Array = P["v"]
	var UV: PackedVector2Array = P["uv"]
	var H: PackedVector2Array = P["uv2"]
	var I: PackedInt32Array = P["idx"]
	var area := {}
	for t in range(0, I.size() - 2, 3):
		var a := I[t]
		if H[a].x > 0.0:
			continue
		var ar := (V[I[t + 1]] - V[a]).cross(V[I[t + 2]] - V[a]).length()
		var cell := mini(7, floori(UV[a].x * 8.0)) + mini(7, floori((1.0 - UV[a].y) * 8.0)) * 8
		var k := int(cls[cell]) if cell < cls.size() else 0
		area[k] = float(area.get(k, 0.0)) + ar
	var best := 1
	var bv := -1.0
	for k: int in area:
		if float(area[k]) > bv:
			bv = area[k]
			best = k
	_piece_cls[name] = best
	return best


## surface.js S.hitClass(box): the surface class a bullet hit. box_id: ZoneBoxWorld box id, -1 = the ground (the look's
## floor class). Kit pieces answer their own class, gates are metal (2), wall boxes the class of the level's wall
## modules, anything else concrete (1).
func hit_class(box_id: int) -> int:
	if zw == null:
		return 1
	if box_id < 0:
		return int(look["floor"]["cls"]) if look.get("floor") is Dictionary else 1
	var W := zw.world
	var pi := int(W.piece[box_id])
	if pi >= 0:
		return piece_class(zw.piece_names[pi])
	var kind: String = W.kinds[W.kind[box_id]]
	if kind == "gate":
		return 2
	if _wall_cls < 0:
		_wall_cls = 1
		var mods: Array = zw.zones[0].wall_mods if not zw.zones.is_empty() else []
		var cnt := {}
		for i in mini(40, mods.size()):
			var k := piece_class(String(mods[i]["name"]))
			cnt[k] = int(cnt.get(k, 0)) + 1
		var bv := -1
		for k: int in cnt:
			if int(cnt[k]) > bv:
				bv = cnt[k]
				_wall_cls = k
	return _wall_cls if kind == "wall" else 1


# ------------------------------------------------------------------------------------------------ dust, lamp cones (atmo.js)

func _extras_begin(T: Dictionary) -> void:
	if float(T.get("dust", 0)) <= 0.0:
		return
	var kind: Variant = look.get("dust")
	if zw.theme_id in ["mountains", "arctic", "seabase"]:
		kind = null   # own snow / marine snow: do not double
	if zw.theme_id == "foundry":
		kind = "embers"
	report["dust"] = String(kind) if kind != null else ""
	if kind != null and DUST.has(kind) and float(T["dust"]) >= 1.0:
		_dust_def = DUST[kind]
		var n := roundi((400.0 if tier == "high" else 150.0) * float(_dust_def["n"]))
		var V := PackedVector3Array()
		var UV := PackedVector2Array()
		var UV2 := PackedVector2Array()
		var I := PackedInt32Array()
		var rng := RandomNumberGenerator.new()
		rng.seed = 4
		for i in n:
			var p := Vector3(rng.randf() * BOX, rng.randf() * BOX, rng.randf() * BOX)
			var sd := rng.randf()
			for c: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]:
				V.append(p); UV.append(c); UV2.append(Vector2(sd, 0.0))
			I.append_array(PackedInt32Array([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3]))
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = V
		arr[Mesh.ARRAY_TEX_UV] = UV
		arr[Mesh.ARRAY_TEX_UV2] = UV2
		arr[Mesh.ARRAY_INDEX] = I
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		dust = MeshInstance3D.new()
		dust.name = "Dust"
		dust.mesh = am
		dust.top_level = true
		dust.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		dust.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))
		var m := ShaderMaterial.new()
		m.shader = load(SH_DIR + "zone_dust.gdshader")
		m.set_shader_parameter("u_size", float(_dust_def["size"]))
		m.set_shader_parameter("u_fall", float(_dust_def["fall"]))
		m.set_shader_parameter("u_drift", float(_dust_def["drift"]))
		m.render_priority = 8
		InkLook._register(m, "toon", "world")
		dust.material_override = m
		add_child(dust)
		dust.global_transform = Transform3D.IDENTITY
	# lamp cones from downward-facing lamp emitters
	_cone_list = []
	for L: Array in lights:
		if float(L[7]) < -0.6 and float(L[8]) > 0.3 and float(L[3]) > 0.25:
			_cone_list.append(L)
	if not _cone_list.is_empty() and float(T["dust"]) >= 1.0:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = _cone_mesh()
		mm.instance_count = 32
		mm.visible_instance_count = 0
		cones = MultiMeshInstance3D.new()
		cones.name = "LampCones"
		cones.multimesh = mm
		cones.top_level = true
		cones.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		cones.custom_aabb = AABB(Vector3(-1e5, -1e5, -1e5), Vector3(2e5, 2e5, 2e5))
		var cm := ShaderMaterial.new()
		cm.shader = load(SH_DIR + "zone_cone.gdshader")
		cm.render_priority = 7
		InkLook._register(cm, "toon", "world")
		cones.material_override = cm
		add_child(cones)
		cones.global_transform = Transform3D.IDENTITY
		_cone_last = -1.0
	report["cones"] = _cone_list.size()


# three: CylinderGeometry(0.12, 1, 1, 16, 1, true) moved down by 0.5 (apex at the lamp, unit height downward)
static func _cone_mesh() -> ArrayMesh:
	var V := PackedVector3Array()
	var N := PackedVector3Array()
	var UV := PackedVector2Array()
	var I := PackedInt32Array()
	var slope := (1.0 - 0.12) / 1.0
	for y in 2:
		var r := 0.12 if y == 0 else 1.0
		for x in 17:
			var th := float(x) / 16.0 * TAU
			V.append(Vector3(r * sin(th), -float(y), r * cos(th)))
			N.append(Vector3(sin(th), slope, cos(th)).normalized())
			UV.append(Vector2(float(x) / 16.0, 1.0 - float(y)))
	for x in 16:
		var a := x
		var b := 17 + x
		var c := 17 + x + 1
		var d := x + 1
		I.append_array(PackedInt32Array([a, d, b, b, d, c]))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = V
	arr[Mesh.ARRAY_NORMAL] = N
	arr[Mesh.ARRAY_TEX_UV] = UV
	arr[Mesh.ARRAY_INDEX] = I
	var am := ArrayMesh.new()
	am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	return am


# ------------------------------------------------------------------------------------------------ per frame

## look.js Look.update (level part), every frame after the level's own update and before drawing.
## cam: the world camera; player: the player's feet position (the shadow box follows it); view_h: the viewport height
## in Inkbolt CSS pixels (dust size). The time uniforms and flash decay tick in InkLook.update (its own ticker).
func update(dt: float, cam: Camera3D, player: Variant = null, view_h := 720.0) -> void:
	if zw == null or not InkLook.on or look.is_empty():
		return
	var eye := cam.global_position if cam != null else Vector3.ZERO
	var feet: Vector3 = player if player is Vector3 else eye - Vector3(0, ZoneWorld.EYE, 0)
	# viewmodel light link
	if not grid.is_empty() and cam != null:
		_guard_flash_arrays()
		InkLook.update_viewmodel(dt, viewmodel_sample(eye), eye)
	if shadows != null:
		shadows.update(feet)
	_t += dt
	if dust != null:
		var k := minf(1.2, 0.15 + float(InkLook._vm["k"])) * 0.55
		var m := dust.material_override as ShaderMaterial
		var c: Array = _dust_def["col"]
		m.set_shader_parameter("u_t", _t)
		m.set_shader_parameter("u_scale", view_h * 0.6)
		m.set_shader_parameter("u_col", Vector3(float(c[0]) * k, float(c[1]) * k, float(c[2]) * k))
	if cones != null and _t - _cone_last > 0.5:   # re-pick the 32 nearest lamps twice a second
		_cone_last = _t
		var list := _cone_list.duplicate()
		list.sort_custom(func(a: Array, b: Array) -> bool:
			return (float(a[0]) - eye.x) ** 2 + (float(a[2]) - eye.z) ** 2 < (float(b[0]) - eye.x) ** 2 + (float(b[2]) - eye.z) ** 2)
		var n := mini(32, list.size())
		var mm := cones.multimesh
		for i in n:
			var L: Array = list[i]
			var fy := zw.floor_at(float(L[0]), float(L[2]), float(L[1]) - 0.2)
			var h := clampf(float(L[1]) - fy, 0.5, 12.0)
			mm.set_instance_transform(i, Transform3D(Basis.from_scale(Vector3(h * 0.45, h, h * 0.45)), Vector3(float(L[0]), float(L[1]), float(L[2]))))
			var g := minf(1.0, float(L[3]) / 1.5)
			mm.set_instance_custom_data(i, Color(float(L[4]) * g, float(L[5]) * g, float(L[6]) * g, 1.0))
		mm.visible_instance_count = n


# WORKAROUND (reported to the look stage): InkLook hands its U["u_flash_p"] / U["u_flash_c"] Array objects themselves
# to every surface material; when the materials of an unloaded level are freed the engine empties those shared
# arrays, and InkLook.update_viewmodel() / flash() then index an empty array. Seen on every second level load.
static func _guard_flash_arrays() -> void:
	if (InkLook.U["u_flash_p"] as Array).size() != 4:
		InkLook.U["u_flash_p"] = [Vector4(0, -999, 0, 1), Vector4(0, -999, 0, 1), Vector4(0, -999, 0, 1), Vector4(0, -999, 0, 1)]
	if (InkLook.U["u_flash_c"] as Array).size() != 4:
		InkLook.U["u_flash_c"] = [Vector4(), Vector4(), Vector4(), Vector4()]


## look.js Look.end
func end() -> void:
	for m: Variant in dress_meshes:
		if is_instance_valid(m):
			(m as Node).queue_free()
	dress_meshes = []
	if shadows != null:
		shadows.end()
		shadows.queue_free()
		shadows = null
	for nd: Variant in [sky, dust, cones]:
		if nd != null and is_instance_valid(nd):
			(nd as Node).queue_free()
	sky = null; dust = null; cones = null
	if not grid.is_empty():
		InkLook.set_u("u_grid_on", 0.0)
	grid = {}; lights = []; data = {}; look = {}; _cone_list = []; _t = 0.0; _wall_cls = -1
	zw = null
