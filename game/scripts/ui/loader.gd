class_name InkLoader
extends CanvasLayer
## Port of Inkbolt src/ui/loader.js (IB.Loader) + loader.css: the between-levels loader. A black screen with one real
## 3D gear (16 teeth, five spokes) and a meshing pinion (9 teeth) turning slowly and rocking in space; toon-metal
## shading (three hard diffuse bands, studio reflection bands, a specular glint, a fresnel rim running teal -> amber),
## additive neon edges and two additive halo sprites; the caption (level, name, line, hairline progress bar) is
## Inkbolt's captured DOM (assets/ui/layout/loader.json) painted by InkDom.
##   show_loader({level, name, line})   progress(0..1)   hide_loader(ms = 320, cb)   visible_now()   elapsed()
## Differences: the gear outline is extruded without three.js's bevel (bevelThickness depth * 0.22, bevelSize rp * 0.025),
## so the rounded edge highlights of the bevel are missing.

const N1 := 16
const N2 := 9

var sc: InkScreen
var vp: SubViewport
var cam: Camera3D
var rig: Node3D
var big: Node3D
var pin: Node3D
var halo: MeshInstance3D
var halo2: MeshInstance3D
var mats: Array = []          ## ShaderMaterial of big, pin, boss
var edge_mats: Array = []     ## [material, base opacity] big, pin
var on := false
var t := 0.0
var fade_ms := -1.0
var fade_t := 0.0
var prog := 0.0
var _cb := Callable()
var _built := false
## bench: freeze the clock at this time (s); < 0 runs live
var fixed_t := -1.0

const FS := """
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_opaque;
uniform vec3 uBase; uniform vec3 uDeep; uniform vec3 uRimA; uniform vec3 uRimB; uniform vec3 uL; uniform float uT; uniform float uR; uniform float uFade;
varying vec3 vO;
void vertex() { vO = VERTEX; }
void fragment() {
	vec3 N = normalize(NORMAL); vec3 V = normalize(-VERTEX); vec3 Lr = normalize(uL);
	// three.js flips back-facing normals (DoubleSide); here: every visible face of the closed gear faces the eye
	if (dot(N, V) < 0.0) N = -N;
	float ndl = dot(N, Lr);
	float d = ndl > 0.55 ? 1.0 : ndl > 0.05 ? 0.6 : 0.28;
	vec3 c = mix(uDeep, uBase, d);
	vec3 Rv = reflect(-V, N);
	float band = smoothstep(0.30, 0.34, Rv.y) - smoothstep(0.52, 0.56, Rv.y);
	band += 0.55 * (smoothstep(-0.62, -0.58, Rv.y) - smoothstep(-0.44, -0.40, Rv.y));
	c += band * mix(uBase, uRimA, 0.25) * 0.6;
	vec3 H = normalize(Lr + V);
	float sp = pow(max(dot(N, H), 0.0), 70.0);
	c += smoothstep(0.45, 0.55, sp) * vec3(1.0, 0.97, 0.9) * 0.9;
	float fr = 1.0 - max(dot(N, V), 0.0);
	float ang = atan(vO.y, vO.x) + uT * 0.35;
	vec3 rc = mix(uRimA, uRimB, 0.5 + 0.5 * sin(ang));
	c += rc * (pow(fr, 2.4) * 1.6 + smoothstep(0.62, 0.7, fr) * 0.9);
	float rr = length(vO.xy) / uR;
	c += rc * smoothstep(0.95, 1.1, rr) * 0.45;
	c *= mix(0.55, 1.0, smoothstep(0.1, 0.35, rr));
	// three.js r128 writes these display values straight to the canvas (LinearEncoding, no tone mapping)
	c = clamp(c * uFade, 0.0, 1.0);
	ALBEDO = mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}
"""
const LINE_FS := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, cull_disabled;
uniform float op;
void fragment() {
	vec3 c = COLOR.rgb * op;
	ALBEDO = mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}
"""
const HALO_FS := """
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, depth_test_disabled, cull_disabled;
uniform sampler2D tex : filter_linear;
uniform float op;
void vertex() {
	// THREE.Sprite: faces the camera, keeps its scale
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(INV_VIEW_MATRIX[0], INV_VIEW_MATRIX[1], INV_VIEW_MATRIX[2], MODEL_MATRIX[3]);
	MODELVIEW_MATRIX = MODELVIEW_MATRIX * mat4(vec4(length(MODEL_MATRIX[0].xyz), 0, 0, 0), vec4(0, length(MODEL_MATRIX[1].xyz), 0, 0), vec4(0, 0, 1, 0), vec4(0, 0, 0, 1));
}
void fragment() {
	vec4 s = texture(tex, UV);
	vec3 c = s.rgb * s.a * op;
	ALBEDO = mix(pow((c + 0.055) / 1.055, vec3(2.4)), c / 12.92, lessThan(c, vec3(0.04045)));
}
"""


func _ready() -> void:
	layer = 90
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false


func visible_now() -> bool:
	return visible


func elapsed() -> float:
	return t * 1000.0 if on else 0.0


func show_loader(d: Dictionary = {}) -> void:
	if not _built:
		_build()
	visible = true
	on = true
	t = 0.0
	fade_ms = -1.0
	sc.show_layout("loader")
	for e: Dictionary in sc.dom.els:
		if int(e.get("p", -1)) == -1 and String(e.get("id", "")) != "loading":
			e["hide"] = true
	var cv := sc.q(".ldr-cv")
	cv["custom"] = true
	sc.dom.set_doc(sc.dom.els)
	sc.set_text(sc.q("b", sc.q(".ldr-lv")), "%02d" % int(d.get("level", 1)), "left")
	sc.set_text(sc.q(".ldr-name"), String(d.get("name", "")).to_upper() if true else "", "centre")
	var line := sc.q(".ldr-line")
	sc.hide_el(line, String(d.get("line", "")) == "")
	sc.set_text(line, String(d.get("line", "")), "centre")
	progress(0.0)


func progress(f: float) -> void:
	if not on:
		return
	prog = clampf(f, 0.0, 1.0)
	var fill := sc.q("#ldFill")
	if not fill.is_empty():
		fill["tf"] = "matrix(%f, 0, 0, 1, 0, 0)" % prog
		fill.erase("_m")
		sc.dom._prepare(fill)
	sc.set_text(sc.q("#ldPct"), "%d%%" % roundi(prog * 100.0), "centre")
	sc.dom.refresh()


func hide_loader(ms := 320.0, cb := Callable()) -> void:
	if not on:
		if cb.is_valid():
			cb.call()
		return
	progress(1.0)
	fade_ms = ms
	fade_t = 0.0
	_cb = cb


func _process(dt: float) -> void:
	if not on:
		return
	t = fixed_t if fixed_t >= 0.0 else t + minf(dt, 0.1)
	var f := 1.0
	if fade_ms > 0.0:
		fade_t += dt * 1000.0
		f = maxf(0.0, 1.0 - fade_t / fade_ms)
		sc.modulate.a = f
		if fade_t >= fade_ms + 20.0:
			on = false
			visible = false
			sc.modulate.a = 1.0
			if _cb.is_valid():
				_cb.call()
			return
	_frame(t, f)
	var cv := sc.q(".ldr-cv")
	if not cv.is_empty():
		sc.dom.refresh_el(cv)


func _frame(tt: float, f: float) -> void:
	var spin := tt * 0.55
	big.rotation = Vector3(0, 0, -spin)
	var th: float = pin.get_meta("th")
	pin.rotation = Vector3(0, 0, th + PI - PI / N2 + (th + spin) * N1 / N2)
	rig.basis = Basis.from_euler(Vector3(-0.42 + sin(tt * 0.7) * 0.16, 0.5 + sin(tt * 0.45 + 0.6) * 0.34, sin(tt * 0.33) * 0.05), EULER_ORDER_XYZ)
	var k := minf(1.0, tt / 0.6)
	k = k * k * (3.0 - 2.0 * k)
	var a := k * f
	rig.scale = Vector3.ONE * (0.86 + 0.14 * k)
	for m: ShaderMaterial in mats:
		m.set_shader_parameter("uT", tt)
		m.set_shader_parameter("uFade", a)
	(edge_mats[0][0] as ShaderMaterial).set_shader_parameter("op", float(edge_mats[0][1]) * a * (0.8 + 0.2 * sin(tt * 2.1)))
	(edge_mats[1][0] as ShaderMaterial).set_shader_parameter("op", float(edge_mats[1][1]) * a)
	(halo.material_override as ShaderMaterial).set_shader_parameter("op", (0.75 + sin(tt * 1.7) * 0.12) * a * 0.9)
	(halo2.material_override as ShaderMaterial).set_shader_parameter("op", (0.5 + sin(tt * 2.3 + 1.0) * 0.15) * a * 0.7)
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE


# ------------------------------------------------------------------------------------------------ scene

func _build() -> void:
	_built = true
	sc = InkScreen.new()
	sc.name = "Loader"
	add_child(sc)
	sc.dom.custom_paint = _paint_canvas
	vp = SubViewport.new()
	vp.size = Vector2i(1066, 1066)
	vp.own_world_3d = true
	vp.transparent_bg = false
	vp.msaa_3d = Viewport.MSAA_4X
	vp.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(vp)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color.BLACK
	env.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	env.ambient_light_source = Environment.AMBIENT_SOURCE_DISABLED
	var we := WorldEnvironment.new()
	we.environment = env
	vp.add_child(we)
	cam = Camera3D.new()
	cam.fov = 30.0
	cam.near = 0.1
	cam.far = 50.0
	cam.position = Vector3(0, 0, 8.2)
	vp.add_child(cam)
	rig = Node3D.new()
	vp.add_child(rig)
	var rp1 := 1.25
	var rp2 := rp1 * N2 / N1
	var m1 := _metal("#43357F", "#0A0716", "#29F0DE", "#FFB21E", rp1)
	var m2 := _metal("#C8852A", "#1E0F05", "#8A6CFF", "#29F0DE", rp2)
	var m3 := _metal("#6B5BC0", "#0B0818", "#FFB21E", "#29F0DE", rp1 * 0.3)
	var g1 := _gear_mesh(N1, rp1, 0.34, 5, 0.17)
	var g2 := _gear_mesh(N2, rp2, 0.26, 0, 0.26)
	big = _mesh_node(g1, m1)
	pin = _mesh_node(g2, m2)
	# hub boss: a six-sided cylinder through the big gear (three.js CylinderGeometry(r, r, 0.46, 6) turned onto Z)
	var cyl := CylinderMesh.new()
	cyl.top_radius = rp1 * 0.3
	cyl.bottom_radius = rp1 * 0.3
	cyl.height = 0.46
	cyl.radial_segments = 6
	cyl.rings = 1
	var boss := MeshInstance3D.new()
	boss.mesh = cyl
	boss.material_override = m3
	boss.rotation = Vector3(PI / 2.0, 0, 0)
	big.add_child(boss)
	var e1 := _edges(g1, "#29F0DE", "#FFB21E", 0.5)
	var e2 := _edges(g2, "#8A6CFF", "#29F0DE", 0.45)
	big.add_child(e1[0])
	pin.add_child(e2[0])
	edge_mats = [[e1[1], 0.5], [e2[1], 0.45]]
	var dist := rp1 + rp2
	var th := -0.72
	pin.position = Vector3(cos(th) * dist, sin(th) * dist, -0.04)
	pin.set_meta("th", th)
	var grp := Node3D.new()
	grp.position = Vector3(-0.5, 0.44, 0)
	grp.add_child(big)
	grp.add_child(pin)
	rig.add_child(grp)
	halo = _sprite([[0.0, Color(120 / 255.0, 90 / 255.0, 1, 0.6)], [0.35, Color(60 / 255.0, 40 / 255.0, 160 / 255.0, 0.24)], [0.9, Color(0, 0, 0, 0)]], 4.2)
	halo2 = _sprite([[0.0, Color(41 / 255.0, 240 / 255.0, 222 / 255.0, 0.55)], [0.4, Color(18 / 255.0, 120 / 255.0, 130 / 255.0, 0.16)], [0.9, Color(0, 0, 0, 0)]], 2.4)
	halo.position = Vector3(0, 0, -1.5)
	halo2.position = Vector3(0.9, -0.6, -1)
	vp.add_child(halo)
	vp.add_child(halo2)
	mats = [m1, m2, m3]


func _metal(base: String, deep: String, ra: String, rb: String, rp: float) -> ShaderMaterial:
	var sh := Shader.new()
	sh.code = FS
	var m := ShaderMaterial.new()
	m.shader = sh
	for kv: Array in [["uBase", base], ["uDeep", deep], ["uRimA", ra], ["uRimB", rb]]:
		var c := Color(String(kv[1]))
		m.set_shader_parameter(kv[0], Vector3(c.r, c.g, c.b))
	m.set_shader_parameter("uL", Vector3(-0.45, 0.75, 0.6))
	m.set_shader_parameter("uT", 0.0)
	m.set_shader_parameter("uR", rp)
	m.set_shader_parameter("uFade", 1.0)
	return m


func _mesh_node(mesh: ArrayMesh, m: ShaderMaterial) -> Node3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = m
	return mi


## loader.js gearShape(): n teeth on pitch radius rp, the bore, `spokes` rounded annular sector holes
static func _outline(n: int, rp: float) -> PackedVector2Array:
	var add := rp * 0.115
	var ded := rp * 0.13
	var ro := rp + add
	var ri := rp - ded
	var step := TAU / n
	var out := PackedVector2Array()
	for i in n:
		var a := i * step
		for p: Vector2 in [Vector2(ri, a - step * 0.5), Vector2(ri, a - step * 0.27), Vector2(ro, a - step * 0.15), Vector2(ro, a + step * 0.15), Vector2(ri, a + step * 0.27)]:
			out.append(Vector2(cos(p.y), sin(p.y)) * p.x)
	return out


static func _holes(n: int, rp: float, spokes: int, hub: float) -> Array:
	var ri := rp - rp * 0.13
	var out: Array = []
	var bore := PackedVector2Array()
	for i in 56:   # curveSegments 14 per quarter
		var a := -float(i) / 56.0 * TAU
		bore.append(Vector2(cos(a), sin(a)) * rp * hub)
	out.append(bore)
	if spokes > 0:
		var r0 := rp * 0.36
		var r1 := ri - rp * 0.15
		var span := TAU / spokes
		var web := 0.34
		for k in spokes:
			var a0 := k * span + span * web / 2.0
			var a1 := (k + 1) * span - span * web / 2.0
			var h := PackedVector2Array()
			for i2 in 15:
				var a := lerpf(a0, a1, i2 / 14.0)
				h.append(Vector2(cos(a), sin(a)) * r1)
			for i3 in 15:
				var a2 := lerpf(a1, a0, i3 / 14.0)
				h.append(Vector2(cos(a2), sin(a2)) * r0)
			out.append(h)
	return out


## an extruded gear (front / back caps + side walls of the outline and every hole), depth centred on z = 0
static func _gear_mesh(n: int, rp: float, depth: float, spokes: int, hub: float) -> ArrayMesh:
	var outer := _outline(n, rp)
	var holes := _holes(n, rp, spokes, hub)
	# caps: the ring with holes split into simple polygons (angular wedges cut through every hole), then triangulated
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var z0 := -depth / 2.0
	var z1 := depth / 2.0
	var cap_pieces := _split_caps(outer, holes)
	for pc3: PackedVector2Array in cap_pieces:
		var tri := Geometry2D.triangulate_polygon(pc3)
		for i in range(0, tri.size(), 3):
			var a := pc3[tri[i]]
			var b := pc3[tri[i + 1]]
			var c := pc3[tri[i + 2]]
			for v: Vector2 in [a, b, c]:
				st.set_normal(Vector3(0, 0, 1))
				st.add_vertex(Vector3(v.x, v.y, z1))
			for v2: Vector2 in [a, c, b]:
				st.set_normal(Vector3(0, 0, -1))
				st.add_vertex(Vector3(v2.x, v2.y, z0))
	# side walls (flat normals per segment)
	var rings: Array = [outer] + holes
	for ri in rings.size():
		var ring: PackedVector2Array = rings[ri]
		var cen := Vector2.ZERO
		for v0 in ring:
			cen += v0
		cen /= ring.size()
		for i in ring.size():
			var p := ring[i]
			var q := ring[(i + 1) % ring.size()]
			var nrm := Vector3(q.y - p.y, -(q.x - p.x), 0).normalized()
			# the outline's walls face out, a hole's walls face into the hole
			var away := Vector2(nrm.x, nrm.y).dot((p + q) * 0.5 - (Vector2.ZERO if ri == 0 else cen))
			if (ri == 0 and away < 0.0) or (ri > 0 and away > 0.0):
				nrm = -nrm
			var quad := [Vector3(p.x, p.y, z0), Vector3(q.x, q.y, z0), Vector3(q.x, q.y, z1), Vector3(p.x, p.y, z1)]
			for idx: int in [0, 1, 2, 0, 2, 3]:
				st.set_normal(nrm)
				st.add_vertex(quad[idx])
	return st.commit()


## a ring with holes as simple polygons: cut the ring along rays through each hole (angular sectors)
static func _split_caps(outer: PackedVector2Array, holes: Array) -> Array:
	var out: Array = []
	var nsec := 12
	for k in nsec:
		var a0 := float(k) / nsec * TAU
		var a1 := float(k + 1) / nsec * TAU
		var wedge := PackedVector2Array([Vector2.ZERO])
		for i in 9:
			var a := lerpf(a0, a1, i / 8.0)
			wedge.append(Vector2(cos(a), sin(a)) * 10.0)
		var parts: Array = Geometry2D.intersect_polygons(wedge, outer)
		for h: PackedVector2Array in holes:
			var nx: Array = []
			for pc: PackedVector2Array in parts:
				for r: PackedVector2Array in Geometry2D.clip_polygons(pc, h):
					nx.append(r)
			parts = nx
		out.append_array(parts)
	return out


## THREE.EdgesGeometry(g, 28): edges between faces more than 28 degrees apart, coloured teal -> amber round the gear
static func _edges(mesh: ArrayMesh, ca: String, cb: String, _op: float) -> Array:
	var arr := mesh.surface_get_arrays(0)
	var verts: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
	var edges := {}
	var q := func(v: Vector3) -> Vector3i: return Vector3i(roundi(v.x * 1e4), roundi(v.y * 1e4), roundi(v.z * 1e4))
	for i in range(0, verts.size(), 3):
		var a := verts[i]
		var b := verts[i + 1]
		var c := verts[i + 2]
		var n := (b - a).cross(c - a)
		if n.length() < 1e-9:
			continue
		n = n.normalized()
		for e: Array in [[a, b], [b, c], [c, a]]:
			var ka: Vector3i = q.call(e[0])
			var kb: Vector3i = q.call(e[1])
			var key := [ka, kb] if (ka.x < kb.x or (ka.x == kb.x and (ka.y < kb.y or (ka.y == kb.y and ka.z <= kb.z)))) else [kb, ka]
			var ks := str(key)
			if edges.has(ks):
				(edges[ks]["n"] as Array).append(n)
			else:
				edges[ks] = {"a": e[0], "b": e[1], "n": [n]}
	var cos_t := cos(deg_to_rad(28.0))
	var A := Color(ca)
	var B := Color(cb)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_LINES)
	for ks2: String in edges.keys():
		var ed: Dictionary = edges[ks2]
		var ns: Array = ed["n"]
		if ns.size() == 2 and (ns[0] as Vector3).dot(ns[1]) > cos_t:
			continue
		for v: Vector3 in [ed["a"], ed["b"]]:
			st.set_color(A.lerp(B, 0.5 + 0.5 * sin(atan2(v.y, v.x))))
			st.add_vertex(v)
	var lm := st.commit()
	var mi := MeshInstance3D.new()
	mi.mesh = lm
	var sh := Shader.new()
	sh.code = LINE_FS
	var m := ShaderMaterial.new()
	m.shader = sh
	mi.material_override = m
	return [mi, m]


func _sprite(stops: Array, size: float) -> MeshInstance3D:
	var g := Gradient.new()
	var offs := PackedFloat32Array()
	var cols := PackedColorArray()
	for s2: Array in stops:
		offs.append(float(s2[0]))
		cols.append(s2[1])
	offs.append(1.0)
	cols.append(Color(0, 0, 0, 0))
	g.offsets = offs
	g.colors = cols
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.5)
	tex.fill_to = Vector2(1.0, 0.5)
	tex.width = 128
	tex.height = 128
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	var mi := MeshInstance3D.new()
	mi.mesh = q
	var sh := Shader.new()
	sh.code = HALO_FS
	var m := ShaderMaterial.new()
	m.shader = sh
	m.set_shader_parameter("tex", tex)
	m.render_priority = -1
	mi.material_override = m
	return mi


## the canvas element: the 3D picture with loader.css's mask (transparent -> black at 6 % and 94 % of the width)
func _paint_canvas(ci: CanvasItem, e: Dictionary, r: Rect2, alpha: float) -> void:
	if String(e.get("cls", "")).contains("ldr-cv"):
		var tex := vp.get_texture()
		var n := 32
		for i in n:
			var u0 := float(i) / n
			var u1 := float(i + 1) / n
			var m0 := clampf(minf(u0 / 0.06, (1.0 - u0) / 0.06), 0.0, 1.0)
			ci.draw_texture_rect_region(tex, Rect2(r.position.x + r.size.x * u0, r.position.y, r.size.x / n + 0.3, r.size.y), Rect2(vp.size.x * u0, 0, vp.size.x / float(n), vp.size.y), Color(1, 1, 1, alpha * m0))
