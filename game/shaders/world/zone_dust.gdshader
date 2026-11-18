// atmo.js dust motes (dustMat): additive points in a 14 m box that wraps round the camera. three draws gl.POINTS of
// gl_PointSize = uSize * uScale / depth pixels; here every mote is a camera-facing quad of that many pixels.
// Vertex data: VERTEX = the mote's base position in the box (all four corners), UV = corner, UV2.x = seed.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_disabled, fog_disabled, shadows_disabled, blend_add, depth_draw_never;
#include "res://shaders/ink_lib.gdshaderinc"
uniform vec3 u_col = vec3(1.0);
uniform float u_size = 0.05;
uniform float u_scale = 432.0;      // R.height * pixelRatio * 0.6
uniform float u_t = 0.0;
uniform float u_fall = 0.0;
uniform float u_drift = 0.0;
const float BOX = 14.0;
varying float v_a;
void vertex() {
	float seed = UV2.x;
	vec3 cam = INV_VIEW_MATRIX[3].xyz;
	vec3 p = VERTEX + vec3(sin(u_t * 0.3 + seed * 6.28) * u_drift * 2.0 + u_t * u_drift, -u_t * u_fall, cos(u_t * 0.23 + seed * 4.1) * u_drift * 2.0);
	p = cam + mod(p - cam + BOX / 2.0, BOX) - BOX / 2.0;
	vec4 mv = VIEW_MATRIX * vec4(p, 1.0);
	float d = -mv.z;
	v_a = smoothstep(0.4, 1.5, d) * (1.0 - smoothstep(5.0, 7.0, d)) * (0.55 + 0.45 * sin(u_t * 1.7 + seed * 40.0));
	float px = u_size * u_scale / max(d, 0.1);
	// one pixel at depth d is 2 d / (|P11| * viewport height) metres
	float half_m = 0.5 * px * 2.0 * d / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	mv.xy += (UV - 0.5) * 2.0 * half_m;
	VERTEX = mv.xyz;
}
void fragment() {
	vec2 q = UV - 0.5;
	float a = smoothstep(0.25, 0.0, dot(q, q)) * v_a;
	if (a < 0.01) discard;
	ALBEDO = ink_out(u_col * a);
	ALPHA = a;
}
