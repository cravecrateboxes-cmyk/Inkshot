// fx.js atlasMaterial(tex, { transparent: true }): the blob shadows (alpha test 0.01, blended, no depth write).
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never, blend_premul_alpha, skip_vertex_transform;
#include "res://shaders/ink_lib.gdshaderinc"
#include "res://shaders/fx/fx_blend.gdshaderinc"
uniform sampler2D u_map : filter_linear_mipmap, repeat_disable;
uniform vec3 u_color = vec3(1.0);
uniform float u_opacity = 1.0;
uniform float u_pull = 0.0;
varying vec2 v_uv;
varying float v_wy;

void vertex() {
	v_uv = vec2(UV.x * 0.25 + INSTANCE_CUSTOM.x * 0.25, (INSTANCE_CUSTOM.y + 1.0) * 0.25 - UV.y * 0.25);
	v_wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
	VERTEX = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz * (1.0 - u_pull);
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec4 t = texture(u_map, v_uv);
	float a = t.a * u_opacity;
	if (a < 0.01) discard;
	vec3 c = t.rgb * u_color;
	if (u_fog_on) c = mix(c, u_fog_color, ink_fog_factor(-VERTEX.z, v_wy));
	vec4 o = fx_over(c, a, SCREEN_UV);
	ALBEDO = o.rgb;
	ALPHA = o.a;
}
