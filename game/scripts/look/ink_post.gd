class_name InkPost
extends CompositorEffect
## The look's post stack: port of Inkbolt src/game/post.js (BRIGHT, DOWN, UP, COMP) as a compositor effect.
##
## Inkbolt renders the world and the viewmodel into one offscreen target and runs, on DISPLAY values:
##   bright pass (above 1.0 with a soft knee) -> dual-filter down / up chain (5 levels high, 3 medium) ->
##   composite: exposure, + bloom, saturation, split tone, contrast, highlight shoulder, vignette, grain, dither.
## Here the same passes run as compute shaders on the camera's colour buffer after the transparent pass and before
## Godot's tonemap step. The buffer holds linear light, so every pass converts with the same sRGB functions the
## materials use (shaders/ink_lib.gdshaderinc): the numbers the passes work on are Inkbolt's display values.
## The Environment must use the Linear tonemapper with glow off (InkLook.make_environment()).
##
## Attach with InkLook.install_post(camera); set the level's grade with apply_look(resolved_look) (post.js applyLook).
## Runs on the Forward+ and Mobile renderers (needs a RenderingDevice); on Compatibility it does nothing: use the
## in-material grade there (InkLook.set_u("u_grade_in_material", true)), as Inkbolt's low tiers do.
##
## THE VIEWMODEL. post.js draws the viewmodel scene into the same target after a depth clear, so ONE bright pass,
## bloom chain and composite see the finished frame (a glowing gun blooms over the world, a bright world spot blooms
## over the gun, the grade runs once). Here the viewmodel keeps its own SubViewport (transparent, multisampled, 16-bit
## float: InkLook.setup_viewmodel_view) and this effect, on the WORLD camera, lays that picture over the world's
## colour buffer first (premultiplied: the multisample resolve of a transparent target) and then runs the stack once.
## The viewmodel camera has no InkPost and its SubViewportContainer draws nothing (InkLook links the two).
##
## Known differences from post.js (see the look notes): the FXAA fallback of the non-multisampled modes is not ported
## (use MSAA: InkLook.setup_world_view).

## composite uniforms (post.js M.comp); identity = true writes the scene through unchanged
var identity := false
var exposure := 1.0
var bloom := 0.5
var saturation := 0.98
var contrast := 0.20
var vignette := 0.35
var grain := 0.028
var lo := Vector3(0.96, 1.0, 1.06)
var hi := Vector3(1.05, 1.0, 0.94)
## bright pass (post.js M.bright)
var threshold := 1.0
var knee := 0.35
## bloom chain length (post.js LEVELS: high 5, medium 3)
var levels := 5
## false: no grain / dither / vignette noise (screenshots that must repeat)
var noise := true
## the colour buffer already holds display values (InkLook.display_buffer): passes read it as it is and the composite
## converts to linear light at the end; with identity the effect then only decodes
var display_buffer := false
## the viewmodel SubViewport laid over this camera's picture before the stack runs (set_viewmodel(); InkLook links it)
var vm_viewport := RID()
var _vm_id := 0
## overrides the grain clock (post.js uTime = performance.now() % 4096 / 1000); < 0 = run from the engine clock
var fixed_time := -1.0

var _rd: RenderingDevice
var _shaders := {}
var _pipes := {}
var _linear: RID
var _mutex := Mutex.new()

const _HEAD := """#version 450
layout(local_size_x = 8, local_size_y = 8, local_size_z = 1) in;
vec3 to_display(vec3 c) { c = max(c, vec3(0.0)); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0 / 2.4)) - 0.055, step(vec3(0.0031308), c)); }
vec3 to_linear(vec3 c) { c = max(c, vec3(0.0)); return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(vec3(0.04045), c)); }
"""

# bright pass: the scene (linear) is read as display values; 4 taps = the bilinear fetch of a half-size target
const _BRIGHT := """
layout(set = 0, binding = 0) uniform sampler2D src;
layout(rgba16f, set = 0, binding = 1) uniform restrict writeonly image2D dst;
layout(push_constant, std430) uniform Params { vec4 a; vec4 b; } p;   // a: thr, knee, src w, src h   b: dst w, dst h, display-referred
void main() {
	ivec2 px = ivec2(gl_GlobalInvocationID.xy);
	if (px.x >= int(p.b.x) || px.y >= int(p.b.y)) return;
	vec2 uv = (vec2(px) + 0.5) / p.b.xy, h = 0.5 / p.a.zw;
	vec3 c;
	if (p.b.z > 0.5) c = textureLod(src, uv, 0.0).rgb;   // display-referred buffer: one bilinear fetch, as post.js
	else c = (to_display(textureLod(src, uv + vec2(-h.x, -h.y), 0.0).rgb) + to_display(textureLod(src, uv + vec2(h.x, -h.y), 0.0).rgb)
		+ to_display(textureLod(src, uv + vec2(-h.x, h.y), 0.0).rgb) + to_display(textureLod(src, uv + h, 0.0).rgb)) * 0.25;
	float uThr = p.a.x, uKnee = p.a.y;
	float m = max(c.r, max(c.g, c.b)), s = clamp(m - uThr + uKnee, 0.0, 2.0 * uKnee);
	s = s * s / (4.0 * uKnee + 1e-4);
	imageStore(dst, px, vec4(c * max(s, m - uThr) / max(m, 1e-4), 1.0));
}
"""

const _DOWN := """
layout(set = 0, binding = 0) uniform sampler2D t;
layout(rgba16f, set = 0, binding = 1) uniform restrict writeonly image2D dst;
layout(push_constant, std430) uniform Params { vec4 a; vec4 b; } p;   // a: uPx.x, uPx.y   b: dst w, dst h
void main() {
	ivec2 px = ivec2(gl_GlobalInvocationID.xy);
	if (px.x >= int(p.b.x) || px.y >= int(p.b.y)) return;
	vec2 vUv = (vec2(px) + 0.5) / p.b.xy, uPx = p.a.xy;
	vec3 c = textureLod(t, vUv, 0.0).rgb * 4.0;
	c += textureLod(t, vUv + vec2(-uPx.x, -uPx.y), 0.0).rgb + textureLod(t, vUv + vec2(uPx.x, -uPx.y), 0.0).rgb + textureLod(t, vUv + vec2(-uPx.x, uPx.y), 0.0).rgb + textureLod(t, vUv + uPx, 0.0).rgb;
	imageStore(dst, px, vec4(c / 8.0, 1.0));
}
"""

const _UP := """
layout(set = 0, binding = 0) uniform sampler2D t;
layout(set = 0, binding = 1) uniform sampler2D tAdd;
layout(rgba16f, set = 0, binding = 2) uniform restrict writeonly image2D dst;
layout(push_constant, std430) uniform Params { vec4 a; vec4 b; } p;   // a: uPx.x, uPx.y   b: dst w, dst h
void main() {
	ivec2 px = ivec2(gl_GlobalInvocationID.xy);
	if (px.x >= int(p.b.x) || px.y >= int(p.b.y)) return;
	vec2 vUv = (vec2(px) + 0.5) / p.b.xy, h = p.a.xy;
	vec3 c = textureLod(t, vUv + vec2(-h.x * 2.0, 0.0), 0.0).rgb + textureLod(t, vUv + vec2(h.x * 2.0, 0.0), 0.0).rgb + textureLod(t, vUv + vec2(0.0, -h.y * 2.0), 0.0).rgb + textureLod(t, vUv + vec2(0.0, h.y * 2.0), 0.0).rgb;
	c += (textureLod(t, vUv + vec2(-h.x, h.y), 0.0).rgb + textureLod(t, vUv + vec2(h.x, h.y), 0.0).rgb + textureLod(t, vUv + vec2(-h.x, -h.y), 0.0).rgb + textureLod(t, vUv + vec2(h.x, -h.y), 0.0).rgb) * 2.0;
	imageStore(dst, px, vec4(c / 12.0 + textureLod(tAdd, vUv, 0.0).rgb, 1.0));
}
"""

# viewmodel over world (post.js: r.clearDepth(); r.render(R.vmScene, R.vmCam) into the same target). The viewmodel
# texture is the resolve of a transparent multisampled target: colour already weighted by coverage.
const _MERGE := """
layout(rgba16f, set = 0, binding = 0) uniform image2D color_image;
layout(set = 0, binding = 1) uniform sampler2D tVm;
layout(push_constant, std430) uniform Params { vec4 res; } p;
void main() {
	ivec2 px = ivec2(gl_GlobalInvocationID.xy);
	if (px.x >= int(p.res.x) || px.y >= int(p.res.y)) return;
	vec4 v = textureLod(tVm, (vec2(px) + 0.5) / p.res.xy, 0.0);
	if (v.a <= 0.0 && v.rgb == vec3(0.0)) return;
	vec4 c = imageLoad(color_image, px);
	imageStore(color_image, px, vec4(c.rgb * (1.0 - clamp(v.a, 0.0, 1.0)) + v.rgb, c.a));
}
"""

# composite, in place on the camera's colour buffer (alpha kept: thumbnail viewports are transparent)
const _COMP := """
layout(rgba16f, set = 0, binding = 0) uniform image2D color_image;
layout(set = 0, binding = 1) uniform sampler2D tBloom;
layout(push_constant, std430) uniform Params { vec4 res; vec4 a; vec4 b; vec4 lo; vec4 hi; } p;
// res: w, h, uTime, identity   a: uExpo, uBloom, uSat, uCon   b: uVig, uGrain, dither on, display-referred buffer
float ibH(vec2 q) { return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
void main() {
	ivec2 px = ivec2(gl_GlobalInvocationID.xy);
	if (px.x >= int(p.res.x) || px.y >= int(p.res.y)) return;
	vec4 src = imageLoad(color_image, px);
	bool disp = p.b.w > 0.5;
	if (p.res.w > 0.5) { if (disp) imageStore(color_image, px, vec4(to_linear(src.rgb), src.a)); return; }
	vec2 uRes = p.res.xy;
	float uTime = p.res.z, uExpo = p.a.x, uBloom = p.a.y, uSat = p.a.z, uCon = p.a.w, uVig = p.b.x, uGrain = p.b.y;
	vec2 uv = (vec2(px) + 0.5) / uRes;
	vec2 vUv = vec2(uv.x, 1.0 - uv.y);   // three.js screen uv: y up
	vec3 c = disp ? src.rgb : to_display(src.rgb);
	c *= uExpo;
	if (uBloom > 0.0) c += textureLod(tBloom, uv, 0.0).rgb * uBloom;
	float l = dot(c, vec3(0.2126, 0.7152, 0.0722));
	c = mix(vec3(l), c, uSat);
	c *= mix(p.lo.rgb, p.hi.rgb, smoothstep(0.05, 0.85, l));
	vec3 k = clamp(c, 0.0, 1.0); c = mix(c, k * k * (3.0 - 2.0 * k) + max(c - 1.0, 0.0), uCon);
	c = c / (1.0 + max(c - 0.82, 0.0) * 0.9);   // shoulder, identity below 0.82
	vec2 q = vUv - 0.5; c *= 1.0 - uVig * smoothstep(0.28, 0.95, dot(q, q) * 2.0);
	float lg = dot(clamp(c, 0.0, 1.0), vec3(0.2126, 0.7152, 0.0722));
	c += (ibH(vUv * uRes + uTime) - 0.5) * uGrain * mix(1.0, 0.45, lg);
	c += (ibH(vUv * uRes + uTime + 17.3) - ibH(vUv * uRes - uTime + 3.1)) / 255.0 * p.b.z;   // triangular dither
	imageStore(color_image, px, vec4(to_linear(c), src.a));
}
"""


func _init() -> void:
	effect_callback_type = EFFECT_CALLBACK_TYPE_POST_TRANSPARENT
	RenderingServer.call_on_render_thread(_setup)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE and _rd != null:
		for k: String in _shaders.keys():
			if (_shaders[k] as RID).is_valid():
				_rd.free_rid(_shaders[k])
		if _linear.is_valid():
			_rd.free_rid(_linear)


## Lay this SubViewport (the viewmodel: transparent, use_hdr_2d) over the camera's picture before bloom and grade.
## null unlinks. InkLook.setup_viewmodel_view() / install_post() call it; nothing else needs to.
func set_viewmodel(sv: SubViewport) -> void:
	_mutex.lock()
	vm_viewport = sv.get_viewport_rid() if sv != null else RID()
	_vm_id = sv.get_instance_id() if sv != null else 0
	_mutex.unlock()


## post.js P.applyLook(L): the level's grade from a resolved look (InkLooks.resolve / InkLook.begin_level).
## tier "high" / "medium" keep vignette and grain (LOOKS.tiers[tier].vignette).
func apply_look(L: Dictionary, tier := "high") -> void:
	_mutex.lock()
	if L.is_empty():
		identity = true
	else:
		identity = false
		exposure = float(L["exposure"])
		bloom = float(L["bloom"]["amount"])
		saturation = float(L["grade"]["sat"])
		contrast = float(L["grade"]["contrast"])
		var g_lo: Array = L["grade"]["lo"]
		var g_hi: Array = L["grade"]["hi"]
		lo = Vector3(float(g_lo[0]), float(g_lo[1]), float(g_lo[2]))
		hi = Vector3(float(g_hi[0]), float(g_hi[1]), float(g_hi[2]))
		var vg: bool = InkLooks.tier(tier)["vignette"]
		vignette = float(L["vignette"]) if vg else 0.0
		grain = float(L["grain"]) if vg else 0.0
		knee = float(L["bloom"]["knee"])
	_mutex.unlock()


func _setup() -> void:
	_rd = RenderingServer.get_rendering_device()
	if _rd == null:
		return
	for e: Array in [["bright", _BRIGHT], ["down", _DOWN], ["up", _UP], ["comp", _COMP], ["merge", _MERGE]]:
		var src := RDShaderSource.new()
		src.language = RenderingDevice.SHADER_LANGUAGE_GLSL
		src.source_compute = _HEAD + String(e[1])
		var spirv := _rd.shader_compile_spirv_from_source(src)
		if spirv.compile_error_compute != "":
			push_error("InkPost: shader '%s' failed to compile: %s" % [e[0], spirv.compile_error_compute])
			continue
		var sh := _rd.shader_create_from_spirv(spirv)
		_shaders[e[0]] = sh
		_pipes[e[0]] = _rd.compute_pipeline_create(sh)
	var ss := RDSamplerState.new()
	ss.min_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	ss.mag_filter = RenderingDevice.SAMPLER_FILTER_LINEAR
	ss.repeat_u = RenderingDevice.SAMPLER_REPEAT_MODE_CLAMP_TO_EDGE
	ss.repeat_v = RenderingDevice.SAMPLER_REPEAT_MODE_CLAMP_TO_EDGE
	_linear = _rd.sampler_create(ss)


func _tex_uniform(binding: int, tex: RID) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = RenderingDevice.UNIFORM_TYPE_SAMPLER_WITH_TEXTURE
	u.binding = binding
	u.add_id(_linear)
	u.add_id(tex)
	return u


func _img_uniform(binding: int, tex: RID) -> RDUniform:
	var u := RDUniform.new()
	u.uniform_type = RenderingDevice.UNIFORM_TYPE_IMAGE
	u.binding = binding
	u.add_id(tex)
	return u


func _run(name: String, uniforms: Array, push: PackedFloat32Array, size: Vector2i) -> void:
	var set_rid := UniformSetCacheRD.get_cache(_shaders[name], 0, uniforms)
	var bytes := push.to_byte_array()
	var cl := _rd.compute_list_begin()
	_rd.compute_list_bind_compute_pipeline(cl, _pipes[name])
	_rd.compute_list_bind_uniform_set(cl, set_rid, 0)
	_rd.compute_list_set_push_constant(cl, bytes, bytes.size())
	_rd.compute_list_dispatch(cl, (size.x + 7) / 8, (size.y + 7) / 8, 1)
	_rd.compute_list_end()


func _render_callback(type: int, render_data: RenderData) -> void:
	if _rd == null or type != EFFECT_CALLBACK_TYPE_POST_TRANSPARENT or _shaders.size() < 5:
		return
	var rsb := render_data.get_render_scene_buffers() as RenderSceneBuffersRD
	if rsb == null:
		return
	var size := rsb.get_internal_size()
	if size.x <= 0 or size.y <= 0:
		return
	_mutex.lock()
	var ident := identity
	var p_a := [exposure, bloom, saturation, contrast]
	var disp := 1.0 if display_buffer else 0.0
	var p_b := [vignette, grain if noise else 0.0, 1.0 if noise else 0.0, disp]
	var p_lo := lo
	var p_hi := hi
	var thr := threshold
	var kn := knee
	var n := clampi(levels, 1, 8)
	var vm_rid := vm_viewport if _vm_id != 0 and is_instance_id_valid(_vm_id) else RID()
	_mutex.unlock()
	var vm_tex := RID()
	if vm_rid.is_valid():
		var vt := RenderingServer.viewport_get_texture(vm_rid)
		if vt.is_valid():
			vm_tex = RenderingServer.texture_get_rd_texture(vt)
	if ident and not display_buffer and not vm_tex.is_valid():
		return
	var time := fixed_time if fixed_time >= 0.0 else fmod(float(Time.get_ticks_msec()), 4096.0) / 1000.0
	var usage := RenderingDevice.TEXTURE_USAGE_SAMPLING_BIT | RenderingDevice.TEXTURE_USAGE_STORAGE_BIT
	for view in rsb.get_view_count():
		var color := rsb.get_color_layer(view)
		var bloom_tex := color
		var bloom_amt := 0.0
		if vm_tex.is_valid():
			_run("merge", [_img_uniform(0, color), _tex_uniform(1, vm_tex)], PackedFloat32Array([size.x, size.y, 0.0, 0.0]), size)
			if ident and not display_buffer:
				continue
		if ident:
			# decode only: the composite needs a second texture bound; a 1 x 1 chain texture serves
			bloom_tex = rsb.create_texture(&"ink_post", StringName("none_%d" % view), RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, usage, RenderingDevice.TEXTURE_SAMPLES_1, Vector2i(1, 1), 1, 1, true, false)
		elif p_a[1] <= 0.0:
			bloom_tex = rsb.create_texture(&"ink_post", StringName("none_%d" % view), RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, usage, RenderingDevice.TEXTURE_SAMPLES_1, Vector2i(1, 1), 1, 1, true, false)
		else:
			# the chain: n down targets (the first holds the bright pass), n - 1 up targets
			var down: Array = []
			var up: Array = []
			var sizes: Array = []
			var bw := size.x
			var bh := size.y
			for i in n:
				bw = maxi(1, bw >> 1)
				bh = maxi(1, bh >> 1)
				sizes.append(Vector2i(bw, bh))
				down.append(rsb.create_texture(&"ink_post", StringName("down%d_%d" % [i, view]), RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, usage, RenderingDevice.TEXTURE_SAMPLES_1, Vector2i(bw, bh), 1, 1, true, false))
				if i < n - 1:
					up.append(rsb.create_texture(&"ink_post", StringName("up%d_%d" % [i, view]), RenderingDevice.DATA_FORMAT_R16G16B16A16_SFLOAT, usage, RenderingDevice.TEXTURE_SAMPLES_1, Vector2i(bw, bh), 1, 1, true, false))
			var s0: Vector2i = sizes[0]
			_run("bright", [_tex_uniform(0, color), _img_uniform(1, down[0])], PackedFloat32Array([thr, kn, size.x, size.y, s0.x, s0.y, disp, 0.0]), s0)
			for i in range(1, n):
				var ps: Vector2i = sizes[i - 1]
				var ds: Vector2i = sizes[i]
				_run("down", [_tex_uniform(0, down[i - 1]), _img_uniform(1, down[i])], PackedFloat32Array([0.5 / ps.x, 0.5 / ps.y, 0.0, 0.0, ds.x, ds.y, 0.0, 0.0]), ds)
			var src: RID = down[n - 1]
			var src_size: Vector2i = sizes[n - 1]
			for i in range(n - 2, -1, -1):
				var ds2: Vector2i = sizes[i]
				_run("up", [_tex_uniform(0, src), _tex_uniform(1, down[i]), _img_uniform(2, up[i])], PackedFloat32Array([0.5 / src_size.x, 0.5 / src_size.y, 0.0, 0.0, ds2.x, ds2.y, 0.0, 0.0]), ds2)
				src = up[i]
				src_size = ds2
			bloom_tex = src
			bloom_amt = p_a[1]
		var push := PackedFloat32Array([size.x, size.y, time, 1.0 if ident else 0.0, p_a[0], bloom_amt, p_a[2], p_a[3], p_b[0], p_b[1], p_b[2], p_b[3],
			p_lo.x, p_lo.y, p_lo.z, 0.0, p_hi.x, p_hi.y, p_hi.z, 0.0])
		_run("comp", [_img_uniform(0, color), _tex_uniform(1, bloom_tex)], push, size)
