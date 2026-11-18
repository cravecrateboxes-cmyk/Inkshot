// Sky dome. Tactical look: atmo.js SKY_V / SKY_F (smooth gradient, sun glow and disc, a soft cloud layer); classic
// look (u_classic): render.js makeSky's five-band sky. Both on render.js makeSky's sphere (radius 300, 24 x 12 segments, back side, no depth write, no fog, drawn first).
// The dome is centred on the camera in the vertex shader (render.js copies the camera position every frame) and is
// put on the far plane, so it never hides anything, exactly as a first-drawn mesh without depth write.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_front, fog_disabled, depth_draw_never, shadows_disabled;
#include "res://shaders/ink_lib.gdshaderinc"
uniform vec3 top = vec3(0.55686, 0.82353, 1.0);
uniform vec3 horizon = vec3(1.0, 0.94510, 0.83922);
uniform vec3 u_sun_dir_w = vec3(0.42, 0.82, 0.38);   // IB.Look.U.uSunDirW
uniform vec3 u_sun_fog = vec3(1.0, 0.86, 0.66);      // uSunC = IB.Look.U.uSunFog
uniform float u_clouds = 0.5;
uniform float u_disc = 1.0;
uniform bool u_classic = false;                      // ?look=classic: render.js makeSky's own 5-band sky
varying vec3 v_d;

// The cloud layout comes from the hash fract(sin(x) * 43758.5453) with x in the thousands, which hangs on the last
// bits of sin(). atmo.js h3 / n3 are the same functions as gunskins.js ibH / ibN, so the sky uses ink_lib's ib_h /
// ib_n: with ink_lib's reference sin() the clouds sit where the reference pictures have them, on every GPU; with
// IB_NATIVE_SIN defined there they follow the GPU's own sin(), as Inkbolt does in a browser.
void vertex() {
	v_d = normalize(VERTEX);
	vec3 mv = mat3(VIEW_MATRIX) * VERTEX;   // rotation only: the dome travels with the camera
	VERTEX = mv;
	vec4 clip = PROJECTION_MATRIX * vec4(mv, 1.0);
	POSITION = vec4(clip.xy, 0.0, clip.w);  // far plane (reversed depth): behind everything
}

void fragment() {
	vec3 d = normalize(v_d);
	if (u_classic) {
		// render.js makeSky: vY = normalize(position).y per vertex, five flat bands
		float tb = smoothstep(0.0, 0.32, v_d.y);
		tb = floor(tb * 5.0 + 0.5) / 5.0;
		vec3 cb = mix(horizon, top, tb);
		float lb = dot(cb, vec3(0.299, 0.587, 0.114));
		ALBEDO = ink_out(mix(cb, vec3(lb * 0.32 + 0.03), u_cloak));
	} else {
	float t = pow(smoothstep(-0.02, 0.62, d.y), 0.62);
	vec3 c = mix(horizon * 0.96, top * 0.82, t);
	float s = max(dot(d, normalize(u_sun_dir_w)), 0.0);
	c += u_sun_fog * (pow(s, 420.0) * 2.4 * u_disc + pow(s, 14.0) * 0.30 + pow(s, 3.0) * 0.10);
	if (u_clouds > 0.0) {
		vec2 q = d.xz / max(d.y + 0.12, 0.05);
		float cl = ib_n(vec3(q * 1.3, 1.0)) * 0.55 + ib_n(vec3(q * 3.1, 4.0)) * 0.3 + ib_n(vec3(q * 7.0, 9.0)) * 0.15;
		float cm = smoothstep(0.52, 0.78, cl) * smoothstep(0.0, 0.22, d.y) * u_clouds;
		c = mix(c, mix(horizon, vec3(1.0), 0.55) * (0.82 + 0.3 * s), cm * 1.5);
	}
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	ALBEDO = ink_out(mix(c, vec3(l * 0.32 + 0.03), u_cloak));
	}
}
