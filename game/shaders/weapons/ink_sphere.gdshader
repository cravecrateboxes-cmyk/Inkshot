// projectiles.js inkSphere / inkMaterial: an unlit sphere in its instance colour with an inverted-hull ink outline.
// Hull vertices (UV2.x > 0.5) are pushed out in view space by max(0.022, 0.0032 * depth) and painted ink.
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled, fog_disabled, skip_vertex_transform;
#include "res://shaders/ink_lib.gdshaderinc"
varying float v_hull;
void vertex() {
	vec4 mv = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	v_hull = 0.0;
	if (UV2.x > 0.5) {
		vec3 hd = (MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
		float L = length(hd);
		if (L > 1e-5) mv.xyz += hd / L * max(0.022, 0.0032 * -mv.z);
		v_hull = 1.0;
	}
	VERTEX = mv.xyz;
	NORMAL = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	ALBEDO = ink_out(v_hull > 0.5 ? u_ink : COLOR.rgb);
}
