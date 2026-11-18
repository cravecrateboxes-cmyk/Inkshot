// three.js MeshBasicMaterial({ transparent, depthWrite: false, side: DoubleSide, fog: false, map, alphaMap, color,
// opacity }): the gear drop beams (halo, wisps, floor disc, rings). u_uv_xform = texture repeat (xy) and offset (zw);
// as in three.js r128 the alpha map is read with the map's uv transform (the fade scrolls with the wisps).
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never, blend_premul_alpha;
#include "res://shaders/ink_lib.gdshaderinc"
#include "res://shaders/fx/fx_blend.gdshaderinc"
uniform sampler2D u_map : filter_linear_mipmap, repeat_enable;
uniform sampler2D u_alpha_map : filter_linear_mipmap, repeat_disable;
uniform bool u_has_map = false;
uniform bool u_has_alpha_map = false;
uniform vec3 u_color = vec3(1.0);
uniform float u_opacity = 1.0;
uniform vec4 u_uv_xform = vec4(1.0, 1.0, 0.0, 0.0);

void fragment() {
	// UV carries three.js uv (v up)
	vec4 c = vec4(u_color, u_opacity);
	if (u_has_map) {
		vec2 uv3 = UV * u_uv_xform.xy + u_uv_xform.zw;
		c *= texture(u_map, vec2(uv3.x, 1.0 - uv3.y));
	}
	if (u_has_alpha_map) {
		vec2 uv3 = UV * u_uv_xform.xy + u_uv_xform.zw;
		c.a *= texture(u_alpha_map, vec2(uv3.x, 1.0 - uv3.y)).g;
	}
	vec4 o = fx_over(c.rgb, c.a, SCREEN_UV);
	ALBEDO = o.rgb;
	ALPHA = o.a;
}
