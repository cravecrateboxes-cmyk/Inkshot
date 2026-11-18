// wdrops.js MOTE_V / MOTE_F: slow sparks rising round a weapon loot beam (three: Points). One quad per spark:
// origin = aP.xyz, basis[0] = (aP.w, aM.x, aM.y), basis[1] = aS.xyz, basis[2].x = aS.w, COLOR = aC.
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never, blend_premul_alpha, skip_vertex_transform;
#include "res://shaders/ink_lib.gdshaderinc"
#include "res://shaders/fx/fx_blend.gdshaderinc"
uniform float u_t = 0.0;
uniform float u_size = 0.15;
varying vec3 v_col;
varying float v_a;
varying vec2 v_pc;

void vertex() {
	vec4 aP = vec4(MODEL_MATRIX[3].xyz, MODEL_MATRIX[0][0]);
	vec2 aM = vec2(MODEL_MATRIX[0][1], MODEL_MATRIX[0][2]);
	vec4 aS = vec4(MODEL_MATRIX[1].xyz, MODEL_MATRIX[2][0]);
	vec4 aC = COLOR;
	float ph = fract(aS.z + u_t * 0.085 * aS.w), ang = aS.x + u_t * (0.25 + 0.2 * aS.w), rr = aS.y * (1.0 - 0.45 * ph);
	vec3 p = aP.xyz + vec3(cos(ang) * rr, 0.25 + ph * aP.w * 0.7 * (0.3 + 0.7 * aM.x), sin(ang) * rr);
	vec4 mv = VIEW_MATRIX * vec4(p, 1.0);
	// uScale = render height / 2 (wdrops.js update)
	float dz = max(-mv.z, 0.1), px = u_size * (VIEWPORT_SIZE.y * 0.5) / dz;
	float ps = max(px, 1.6);
	v_a = aM.x * pow(sin(3.14159 * ph), 1.5) * min(1.0, px / 1.6) * (0.8 + 0.2 * aM.y);
	v_col = mix(aC.rgb, vec3(1.0), 0.3);
	vec4 clip = PROJECTION_MATRIX * mv;
	clip.xy += VERTEX.xy * ps / VIEWPORT_SIZE * 2.0 * clip.w;
	POSITION = clip;
	v_pc = UV;
}

void fragment() {
	vec2 q = v_pc - 0.5;
	float a = (1.0 - smoothstep(0.02, 0.25, dot(q, q))) * v_a;
	if (a < 0.004) discard;
	vec4 o = fx_glow(v_col * a, a * 0.3, SCREEN_UV);
	ALBEDO = o.rgb;
	ALPHA = o.a;
}
