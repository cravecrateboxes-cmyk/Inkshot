// three.js MeshBasicMaterial({ color }) (+ vertexColors / instance colour), opaque: scrap chunks, tracers, the loot
// pod's light ring, plain bench props. Display colour straight to the screen, scene fog on request.
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled;
#include "res://shaders/ink_lib.gdshaderinc"
uniform vec3 u_color = vec3(1.0);
uniform bool u_vcol = false;
varying float v_wy;
varying vec3 v_col;

void vertex() {
	v_col = u_vcol ? COLOR.rgb : vec3(1.0);
	v_wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
}

void fragment() {
	vec3 c = u_color * v_col;
	if (u_fog_on) c = mix(c, u_fog_color, ink_fog_factor(-VERTEX.z, v_wy));
	ALBEDO = ink_out(c);
}
