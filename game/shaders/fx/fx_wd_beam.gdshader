// wdrops.js BEAM_V / BEAM_F: the weapon loot beam, one camera-facing card per drop. Premultiplied glow
// (three: CustomBlending One / OneMinusSrcAlpha). Per drop: transform origin = aP.xyz, basis[0][0] = aP.w (beam
// height), COLOR = aC (tier colour, rank), INSTANCE_CUSTOM = aE (life, breath, fade, seed).
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never, blend_premul_alpha, skip_vertex_transform;
#include "res://shaders/ink_lib.gdshaderinc"
#include "res://shaders/fx/fx_blend.gdshaderinc"
uniform float u_t = 0.0;
varying vec2 v_uv;
varying vec3 v_col;
varying float v_a;
varying float v_rank;
varying float v_h;
varying float v_seed;

void vertex() {
	vec4 aP = vec4(MODEL_MATRIX[3].xyz, MODEL_MATRIX[0][0]);
	vec4 aC = COLOR; vec4 aE = INSTANCE_CUSTOM;
	vec3 cam = INV_VIEW_MATRIX[3].xyz;
	float life = aE.x, rank = aC.w;
	vec2 d = cam.xz - aP.xz; float L = length(d);
	vec2 f = L > 1e-3 ? d / L : vec2(0.0, 1.0);
	vec3 right = vec3(f.y, 0.0, -f.x);
	float H = aP.w * (0.3 + 0.7 * life), w = (1.3 + 0.12 * rank) * (0.45 + 0.55 * life);
	vec3 p = aP.xyz + right * (VERTEX.x * w) + vec3(0.0, VERTEX.y * H, 0.0);
	vec3 v = normalize(cam - p);
	float near_f = mix(0.3, 1.0, smoothstep(0.35, 2.4, L)), steep = mix(0.2, 1.0, 1.0 - smoothstep(0.7, 0.95, abs(v.y)));
	v_a = life * aE.z * near_f * steep * (0.86 + 0.14 * aE.y);
	v_uv = UV; v_col = aC.rgb; v_rank = rank; v_h = H; v_seed = aE.w;
	VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	float x = v_uv.x * 2.0 - 1.0, y = v_uv.y, x2 = x * x;
	float halo = exp(-x2 * 4.0) * (1.0 - x2), core = exp(-x2 * (40.0 - v_rank * 3.0));
	float vert = (1.0 - 0.6 * y) * (1.0 - smoothstep(0.4, 1.0, y)) * smoothstep(0.0, 0.03, y);
	float s = sin((y * v_h * 0.8 - u_t * (0.55 + 0.08 * v_rank) + x * 0.9 + v_seed * 7.0) * 6.2832);
	float band = 1.0 + smoothstep(0.3, 1.0, s) * (0.12 + 0.06 * v_rank) * (1.0 - x2);
	vec3 hot = mix(v_col, vec3(1.0), 0.15);
	float I = 0.68 + 0.06 * v_rank;
	vec3 e = (v_col * halo * 0.8 + hot * core * 0.9) * vert * band * I;
	float cover = (halo * 0.55 + core * 0.6) * vert;
	vec4 o = fx_glow(e * v_a, cover * v_a, SCREEN_UV);
	ALBEDO = o.rgb;
	ALPHA = o.a;
}
