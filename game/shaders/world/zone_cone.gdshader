// atmo.js lamp cones (coneMat): soft additive cones under downward-facing lamps, one instanced draw.
// Per instance: transform = lamp position, scale (0.45 h, h, 0.45 h); INSTANCE_CUSTOM.rgb = colour.
// Mesh: three's CylinderGeometry(0.12, 1, 1, 16, 1, open) moved down by 0.5; UV.y = 1 at the lamp, 0 at the floor.
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, shadows_disabled, blend_add, depth_draw_never;
#include "res://shaders/ink_lib.gdshaderinc"
uniform float u_i = 0.18;
varying vec3 v_col;
varying float v_f;
varying float v_y;
void vertex() {
	v_col = INSTANCE_CUSTOM.rgb;
	v_y = UV.y;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 n = normalize(mat3(MODEL_MATRIX) * NORMAL);
	vec3 v = normalize(CAMERA_POSITION_WORLD - w);
	v_f = pow(abs(dot(n, v)), 1.5);
}
void fragment() {
	float a = v_f * smoothstep(0.0, 0.35, v_y) * (0.25 + 0.75 * v_y) * u_i;
	ALBEDO = ink_out(v_col * a);
	ALPHA = a;
}
