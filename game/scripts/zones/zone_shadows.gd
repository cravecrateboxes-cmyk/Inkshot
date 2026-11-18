class_name ZoneShadows
extends Node
## Sun shadows of the tactical look: port of Inkbolt src/game/shadows.js on three.js r128's directional shadow map.
##
## ONE orthographic shadow map, rendered only when needed: at level start, when the player's snapped box centre moves,
## and on frames where a gate, a door or a lift moved. The box is centred on the player (snapped to an 8 m grid and to
## whole shadow texels in light space), 2 * span metres wide, with the light 220 m back along the theme's sun
## direction, near 1, far 520. Receivers (every look material of the level, zone_shadow.gdshaderinc) read it with
## three's PCFSoftShadowMap filter, shadowBias -0.0006, shadowNormalBias 0.03, and fade it out over the box's last 8 m.
##
## HOW IT IS DRAWN HERE. A SubViewport with a world of its own holds one hidden twin per caster (the same Mesh
## resource, no copy of the geometry) under zone_caster.gdshader: back faces only, outline shells thrown away, the
## light's linear depth written to a half-float picture. Twins follow their source's transform and visibility each
## time the map is redrawn. No other camera ever sees them, and Godot's own shadow system is not used: the map costs
## nothing on frames where it is not redrawn.
## Casters, as shadows.js begin(): every mesh of the level with a look material ("world" kinds and the can lids),
## except the zone floors (nothing is below them), the puff clouds, decals and clutter, and meshes flagged noShadow by
## their builder (the far scenery of IB.Horizon, a theme's own large props).
## Not ported: the caster proxies and the two-frame split redraw (performance devices of the JavaScript renderer that
## leave the map unchanged) and the dropping of loose parts under 0.1 m (tinyMaskOf).

const NEAR := 1.0
const FAR := 520.0
const BACK := 220.0
const BIAS := -0.0006
const NORMAL_BIAS := 0.03

var on := false
var span := 70.0
var map_size := 4096
var renders := 0
var sun_dir := Vector3(0.42, 0.82, 0.38).normalized()
## three's shadow.matrix of the last fit (world -> u, v, depth), for tests
var matrix := Projection.IDENTITY
var target := Vector3.ZERO

var _zw: ZoneWorld
var _vp: SubViewport
var _cam: Camera3D
var _twins: Array = []          # [[source GeometryInstance3D, twin GeometryInstance3D]]
var _center: Variant = null     # Vector3 of the snapped box centre, null before the first fit
var _sig := -1.0
var _mat: ShaderMaterial
var _sun := PackedFloat64Array([0.42, 0.82, 0.38])


## level start (after the look's materials exist). tier: InkLooks.tier(name) (shadow = map size, 0 = none; shadowSpan)
func begin(zw: ZoneWorld, tier: Dictionary, player_pos := Vector3.ZERO) -> void:
	end()
	_zw = zw
	var env: Dictionary = zw.theme.get("env", {})
	on = InkLook.on and not InkLook.cur.is_empty() and env.get("sky") != null and int(tier.get("shadow", 0)) > 0
	_center = null
	_sig = -1.0
	renders = 0
	if not on:
		InkLook.set_u("u_sh_on", 0.0)
		return
	map_size = int(tier["shadow"])
	span = float(tier.get("shadowSpan", 70.0))
	sun_dir = (InkLook.U["u_sun_dir_w"] as Vector3).normalized()
	# look.js Look.sunDir: the theme's sun direction, normalized in 64 bits
	var es: Array = env.get("sun", [0.42, 0.82, 0.38])
	var sl := sqrt(float(es[0]) * float(es[0]) + float(es[1]) * float(es[1]) + float(es[2]) * float(es[2]))
	_sun = PackedFloat64Array([float(es[0]) / sl, float(es[1]) / sl, float(es[2]) / sl])
	_vp = SubViewport.new()
	_vp.name = "SunShadowMap"
	_vp.size = Vector2i(map_size, map_size)
	_vp.own_world_3d = true
	_vp.world_3d = World3D.new()
	_vp.use_hdr_2d = true                      # the picture stays linear half-float: the two depth channels arrive as written
	_vp.msaa_3d = Viewport.MSAA_DISABLED
	_vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	_vp.use_taa = false
	_vp.use_debanding = false
	_vp.positional_shadow_atlas_size = 0
	_vp.disable_3d = false
	_vp.gui_disable_input = true
	_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	add_child(_vp)
	_cam = Camera3D.new()
	_cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	_cam.keep_aspect = Camera3D.KEEP_HEIGHT
	_cam.size = 2.0 * span
	_cam.near = NEAR
	_cam.far = FAR
	var e := Environment.new()
	e.background_mode = Environment.BG_COLOR
	e.background_color = Color(1.0, 1.0, 0.0)   # depth 1 + 1 / 1024: beyond the far plane (three clears its map to 1)
	e.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	_cam.environment = e
	_vp.add_child(_cam)
	_cam.make_current()
	_mat = ShaderMaterial.new()
	_mat.shader = load("res://shaders/world/zone_caster.gdshader")
	_mat.set_shader_parameter("u_near", NEAR)
	_mat.set_shader_parameter("u_far", FAR)
	_collect()
	InkLook.set_u("u_sh_map", _vp.get_texture())
	InkLook.set_u("u_sh_size", Vector2(map_size, map_size))
	InkLook.set_u("u_sh_bias", BIAS)
	InkLook.set_u("u_sh_normal_bias", NORMAL_BIAS)
	InkLook.set_u("u_sh_edge", 8.0 / (2.0 * span))
	InkLook.set_u("u_sh_on", 1.0)
	refit(player_pos, true)


static func _is_look_material(m: Material) -> bool:
	var sm := m as ShaderMaterial
	if sm == null or sm.shader == null or String(sm.get_meta("ink_kind", "")) != "surface":
		return false
	return not sm.shader.resource_path.ends_with("decal.gdshader")   # transparent: neither casts nor is marked here


func _collect() -> void:
	_twins = []
	var skip := {}
	for z in _zw.zones:
		if z.ground != null:
			skip[z.ground] = true
	for cl in _zw.clouds:
		if cl.get("mesh") != null:
			skip[cl["mesh"]] = true
	var stack: Array[Node] = [_zw.root]
	while not stack.is_empty():
		var nd: Node = stack.pop_back()
		for c in nd.get_children():
			stack.append(c)
		var gi := nd as GeometryInstance3D
		if gi == null or skip.has(gi) or bool(gi.get_meta("noShadow", false)) or gi.has_meta("dress"):
			continue
		var twin: GeometryInstance3D = null
		if gi is MeshInstance3D:
			var mi := gi as MeshInstance3D
			if mi.mesh == null or not _is_look_material(mi.material_override):
				continue
			var t := MeshInstance3D.new()
			t.mesh = mi.mesh
			twin = t
		elif gi is MultiMeshInstance3D:
			var mm := gi as MultiMeshInstance3D
			if mm.multimesh == null or not _is_look_material(mm.material_override):
				continue
			var t2 := MultiMeshInstance3D.new()
			t2.multimesh = mm.multimesh
			twin = t2
		else:
			continue
		twin.material_override = _mat
		twin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		twin.extra_cull_margin = 0.5
		_vp.add_child(twin)
		_twins.append([gi, twin])


## centre the box on the player; redraw when the snapped centre changed (or force). shadows.js Sh.refit.
## Worked in 64-bit scalars as JavaScript does (Godot's Vector3 is 32-bit): the texel snap must land on the same
## texel grid as Inkbolt's.
func refit(p: Vector3, force := false) -> void:
	if not on:
		return
	var cx := roundf(p.x / 8.0) * 8.0
	var cy := roundf(p.y / 8.0) * 8.0
	var cz := roundf(p.z / 8.0) * 8.0
	if not force and _center != null and (_center as Vector3) == Vector3(cx, cy, cz):
		return
	_center = Vector3(cx, cy, cz)
	var dx := _sun[0]
	var dy := _sun[1]
	var dz := _sun[2]
	# r = normalize(UP x dir), u = normalize(dir x r)
	var rx := dz
	var ry := 0.0
	var rz := -dx
	if rx * rx + rz * rz < 1e-6:
		rx = 1.0; rz = 0.0
	var rl := sqrt(rx * rx + ry * ry + rz * rz)
	rx /= rl; rz /= rl
	var ux := dy * rz - dz * ry
	var uy := dz * rx - dx * rz
	var uz := dx * ry - dy * rx
	var ul := sqrt(ux * ux + uy * uy + uz * uz)
	ux /= ul; uy /= ul; uz /= ul
	# snap to whole texels in light space so a refit never makes the edges swim
	var tex := 2.0 * span / float(map_size)
	var a := roundf((cx * rx + cy * ry + cz * rz) / tex) * tex
	var b := roundf((cx * ux + cy * uy + cz * uz) / tex) * tex
	var d := cx * dx + cy * dy + cz * dz
	var tx := rx * a + ux * b + dx * d
	var ty := ry * a + uy * b + dy * d
	var tz := rz * a + uz * b + dz * d
	target = Vector3(tx, ty, tz)
	var px := tx + dx * BACK
	var py := ty + dy * BACK
	var pz := tz + dz * BACK
	# three: the shadow camera sits at the light, looks at the target, up (0, 1, 0): right = r, up = u, back = dir
	_cam.global_transform = Transform3D(Basis(Vector3(rx, ry, rz), Vector3(ux, uy, uz), Vector3(dx, dy, dz)), Vector3(px, py, pz))
	# three: shadow.matrix = bias(0.5, 0.5) * orthographic(-span .. span, near, far) * inverse(camera world)
	#   u = (p - pos) . r / (2 span) + 0.5, v = (p - pos) . u / (2 span) + 0.5, depth = ((pos - p) . dir - near) / (far - near)
	var k := 1.0 / (2.0 * span)
	var kd := 1.0 / (FAR - NEAR)
	matrix = Projection(
		Vector4(rx * k, ux * k, -dx * kd, 0.0),
		Vector4(ry * k, uy * k, -dy * kd, 0.0),
		Vector4(rz * k, uz * k, -dz * kd, 0.0),
		Vector4(0.5 - (px * rx + py * ry + pz * rz) * k, 0.5 - (px * ux + py * uy + pz * uz) * k, ((px * dx + py * dy + pz * dz) - NEAR) * kd, 1.0))
	InkLook.set_u("u_sh_mat", matrix)
	dirty()


## the map is redrawn with this frame (before the main view: a SubViewport draws ahead of the viewport it is in)
func dirty() -> void:
	if not on:
		return
	renders += 1
	for e: Array in _twins:
		var src := e[0] as GeometryInstance3D
		var twin := e[1] as GeometryInstance3D
		if not is_instance_valid(src):
			twin.visible = false
			continue
		# a portal-culled static mesh still casts (shadows.js proxies live in the zone group, not in the mesh)
		var shown := src.is_visible_in_tree()
		if not shown and src.has_meta("viewCulled") and src.get_parent() is Node3D:
			shown = (src.get_parent() as Node3D).is_visible_in_tree()
		twin.visible = shown
		if shown:
			twin.global_transform = src.global_transform
	_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


## per frame (look.js Look.update -> Sh.update): follow the player; redraw while gates, doors or lifts move
func update(p: Vector3) -> void:
	if not on:
		return
	refit(p, false)
	var v := 0.0
	for i in _zw.zones.size():
		var z := _zw.zones[i]
		if not z.exit_gate.is_empty():
			v += float(z.exit_gate["open"]) * (i + 1)
		if not z.entry_gate.is_empty():
			v += float(z.entry_gate["open"]) * (i + 7)
		for j in z.doors.size():
			var dr: Dictionary = z.doors[j]
			v += (3.0 if dr.get("broken", false) else 0.0) + float(dr.get("open", 0.0)) * (j + 1) * 0.37
	for j in _zw.elevators.size():
		var L: Dictionary = _zw.elevators[j]
		var g := (L.get("group") if L.get("group") != null else L.get("mesh")) as Node3D
		v += float(L.get("open", 0.0)) * 0.11 * (j + 1) + (g.position.y * 0.013 if g != null else 0.0)
	if _sig >= 0.0 and absf(v - _sig) > 1e-4:
		dirty()
	_sig = v


func end() -> void:
	if _vp != null:
		_vp.queue_free()
		_vp = null
	_twins = []
	_cam = null
	_center = null
	_sig = -1.0
	if on:
		InkLook.set_u("u_sh_on", 0.0)
		InkLook.set_u("u_sh_map", null)   # the viewport's texture goes with the viewport
	on = false


## the shadow picture (debug / tests)
func texture() -> Texture2D:
	return _vp.get_texture() if _vp != null else null
