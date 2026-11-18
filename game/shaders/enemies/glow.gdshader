// jets.js rocket exhaust glow: MeshBasicMaterial(white) x instanceColor, opaque, fogged.
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled;
#include "res://shaders/ink_lib.gdshaderinc"
varying float v_wy;
void vertex() {
	v_wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}
void fragment() {
	vec3 c = COLOR.rgb;
	if (u_fog_on) c = mix(c, u_fog_color, ink_fog_factor(-VERTEX.z, v_wy));
	ALBEDO = ink_out(c);
}
