// ai.js corpse material: MeshBasicMaterial(PAL.ink, transparent, depthWrite) with a per-instance opacity (aOp).
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled, blend_mix, depth_draw_always;
#include "res://shaders/ink_lib.gdshaderinc"
instance uniform float u_op = 1.0;
varying float v_wy;
void vertex() {
	v_wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}
void fragment() {
	vec3 c = u_ink;
	if (u_fog_on) c = mix(c, u_fog_color, ink_fog_factor(-VERTEX.z, v_wy));
	ALBEDO = ink_out(c);
	ALPHA = u_op;
}
