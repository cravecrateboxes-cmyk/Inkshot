// three.js PointsMaterial({ map, size, sizeAttenuation, transparent, depthWrite: false, AdditiveBlending, fog: false }):
// the motes of a gear drop beam. One quad per point (MultiMesh), sized in pixels as gl_PointSize would be:
// size * (viewport height / 2) / depth.
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never, blend_premul_alpha, skip_vertex_transform;
#include "res://shaders/ink_lib.gdshaderinc"
#include "res://shaders/fx/fx_blend.gdshaderinc"
uniform sampler2D u_map : filter_linear_mipmap, repeat_disable;
uniform vec3 u_color = vec3(1.0);
uniform float u_opacity = 1.0;
uniform float u_size = 0.13;
varying vec2 v_uv;

void vertex() {
	vec4 mv = VIEW_MATRIX * vec4(MODEL_MATRIX[3].xyz, 1.0);
	float px = u_size * (VIEWPORT_SIZE.y * 0.5) / max(-mv.z, 1e-4);
	vec4 clip = PROJECTION_MATRIX * mv;
	clip.xy += VERTEX.xy * px / VIEWPORT_SIZE * 2.0 * clip.w;
	POSITION = clip;
	v_uv = vec2(UV.x, 1.0 - UV.y);
}

void fragment() {
	vec4 t = texture(u_map, v_uv);
	// three's additive blending: src * alpha + dst
	vec4 o = fx_glow(u_color * t.rgb * (t.a * u_opacity), 0.0, SCREEN_UV);
	ALBEDO = o.rgb;
	ALPHA = o.a;
}
