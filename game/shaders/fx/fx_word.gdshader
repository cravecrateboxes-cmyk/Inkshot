// boom.js cardMaterial(tex, true): onomatopoeia words. Full colour atlas (2 x 6 cells of 512 x 170), no depth test,
// no fog. Drawn in an overlay viewport after the post stack (post.js overlay): u_premul makes the buffer hold
// premultiplied display values so the overlay composites exactly as Inkbolt blends it.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, depth_test_disabled, blend_mix, fog_disabled;
#include "res://shaders/ink_lib.gdshaderinc"
uniform sampler2D u_map : filter_linear_mipmap, repeat_disable;
uniform bool u_premul = false;
varying float v_a;
varying vec2 v_uv;

void vertex() {
	float cell = floor(INSTANCE_CUSTOM.x + 0.5);
	vec2 r0 = vec2(mod(cell, 2.0) * 0.5 + 0.002, 1.0 - ((floor(cell / 2.0) + 1.0) * 170.0) / 1024.0 + 0.002);
	vec2 uv3 = r0 + UV * vec2(0.496, 166.0 / 1024.0);
	v_uv = vec2(uv3.x, 1.0 - uv3.y);
	v_a = INSTANCE_CUSTOM.y;
}

void fragment() {
	vec4 t = texture(u_map, v_uv);
	float a = t.a * v_a;
	if (a < 0.02) discard;
	if (u_premul) ALBEDO = ink_to_linear(t.rgb * a) / a;
	else ALBEDO = ink_out(t.rgb);
	ALPHA = a;
}
