// boom.js cardMaterial(tex, false): the flat comic cards. One atlas, channel coded (red = paper, green = tint,
// black = ink); the instance colour is the tint, INSTANCE_CUSTOM.x the atlas cell, .y the alpha.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_premul_alpha, fog_disabled;
#include "res://shaders/ink_lib.gdshaderinc"
#include "res://shaders/fx/fx_blend.gdshaderinc"
uniform sampler2D u_map : filter_linear_mipmap, repeat_disable;
uniform vec3 u_card_ink = vec3(0.08235, 0.07059, 0.10980);
uniform vec3 u_card_paper = vec3(1.0, 0.99216, 0.96863);
varying vec3 v_tint;
varying float v_a;
varying float v_wy;
varying vec2 v_uv;

void vertex() {
	float cell = floor(INSTANCE_CUSTOM.x + 0.5);
	// boom.js RECT (three.js uv, v up): UV carries three's plane uv
	vec2 r0 = vec2(mod(cell, 4.0) * 0.25 + 0.003, 1.0 - (floor(cell / 4.0) + 1.0) * 0.25 + 0.003);
	vec2 uv3 = r0 + UV * 0.244;
	v_uv = vec2(uv3.x, 1.0 - uv3.y);
	v_tint = COLOR.rgb;
	v_a = INSTANCE_CUSTOM.y;
	v_wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}

void fragment() {
	vec4 t = texture(u_map, v_uv);
	float k = max(0.0, 1.0 - t.r - t.g);
	vec3 c = u_card_ink * k + v_tint * t.g + u_card_paper * t.r;
	float a = t.a * v_a;
	if (a < 0.02) discard;
	if (u_fog_on) c = mix(c, u_fog_color, ink_fog_factor(-VERTEX.z, v_wy));
	vec4 o = fx_over(c, a, SCREEN_UV);
	ALBEDO = o.rgb;
	ALPHA = o.a;
}
