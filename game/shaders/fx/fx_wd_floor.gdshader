// wdrops.js FLOOR_V / FLOOR_F: the weapon loot floor glow (pool of light, inked rings, ripple). Same per-drop data
// as the beam. Plane of 2 x 2 on the floor (VERTEX.xz in -1..1).
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never, blend_premul_alpha, skip_vertex_transform;
#include "res://shaders/ink_lib.gdshaderinc"
#include "res://shaders/fx/fx_blend.gdshaderinc"
uniform float u_t = 0.0;
varying vec2 v_q;
varying vec3 v_col;
varying float v_a;
varying float v_rank;
varying float v_r;
varying float v_br;
varying float v_seed;

float band(float r, float c, float w) { float k = (r - c) / w; return exp(-k * k); }

void vertex() {
	vec4 aP = vec4(MODEL_MATRIX[3].xyz, MODEL_MATRIX[0][0]);
	vec4 aC = COLOR; vec4 aE = INSTANCE_CUSTOM;
	float life = aE.x, rank = aC.w;
	v_r = (1.3 + 0.12 * rank) * (0.55 + 0.45 * life);
	vec3 p = aP.xyz + vec3(VERTEX.x * v_r, 0.05, VERTEX.z * v_r);
	v_q = VERTEX.xz; v_col = aC.rgb; v_rank = rank; v_br = aE.y; v_seed = aE.w; v_a = life * aE.z;
	VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz * (1.0 - 0.0003);
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	float q = length(v_q), r = q * v_r, edge = 1.0 - smoothstep(0.8, 1.0, q);
	float pool = exp(-r * r * 1.9) * (0.3 + 0.08 * v_br);
	float r0 = 0.6 + 0.035 * v_br, ring = band(r, r0, 0.045), ink = band(r, r0 + 0.075, 0.03);
	float ang = atan(v_q.y, v_q.x), dash = smoothstep(0.15, 0.6, 0.5 + 0.5 * cos(ang * 9.0 - u_t * 0.5 + v_seed * 6.0));
	float r1 = r0 + 0.27, r2 = r0 + 0.5;
	float ring1 = step(1.5, v_rank) * band(r, r1, 0.03) * (v_rank > 2.5 && v_rank < 3.5 ? dash : 1.0);
	float ring2 = step(3.5, v_rank) * band(r, r2, 0.028) * dash;
	float ink1 = step(1.5, v_rank) * band(r, r1 + 0.06, 0.022) + step(3.5, v_rank) * band(r, r2 + 0.055, 0.02);
	float ph = fract(u_t * 0.4 + v_seed), rip = step(1.5, v_rank) * band(r, 0.55 + ph * (v_r * 0.78 - 0.55), 0.07) * pow(sin(3.14159 * ph), 2.0) * 0.55;
	float lit = ring * (0.85 + 0.15 * v_br) + ring1 * 0.75 + ring2 * 0.65;
	float I = 0.8 + 0.07 * v_rank;
	vec3 e = v_col * (pool + rip + lit) * I;
	float cover = min(1.0, lit * 0.8 + rip * 0.5 + ink * 0.55 + ink1 * 0.45 + pool * 0.3);
	float m = v_a * edge;
	vec4 o = fx_glow(e * m, cover * m, SCREEN_UV);
	ALBEDO = o.rgb;
	ALPHA = o.a;
}
