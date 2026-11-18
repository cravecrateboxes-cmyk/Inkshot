// Unlit display-colour mesh, alpha blended, no depth write (troops.js grenade rings, jets.js lock rings and beams:
// MeshBasicMaterial transparent, depthWrite false). Per-instance colour through COLOR (MultiMesh colours).
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, fog_disabled, blend_mix, depth_draw_never;
#include "res://shaders/ink_lib.gdshaderinc"
uniform vec3 u_color = vec3(0.941, 0.267, 0.227);
uniform float u_alpha = 0.6;
uniform bool u_cull_back = false;
varying float v_wy;
void vertex() {
	v_wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}
void fragment() {
	if (u_cull_back && !FRONT_FACING) discard;
	vec3 c = u_color;
	if (u_fog_on) c = mix(c, u_fog_color, ink_fog_factor(-VERTEX.z, v_wy));
	ALBEDO = ink_out(c);
	ALPHA = u_alpha;
}
