// throwables.js blast-reach ring: MeshBasicMaterial red, transparent, opacity 0.55, no depth write.
shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, blend_mix, shadows_disabled, fog_disabled;
#include "res://shaders/ink_lib.gdshaderinc"
uniform vec3 u_color = vec3(0.941, 0.267, 0.227);
uniform float u_alpha = 0.55;
void fragment() {
	ALBEDO = ink_out(u_color);
	ALPHA = u_alpha;
}
