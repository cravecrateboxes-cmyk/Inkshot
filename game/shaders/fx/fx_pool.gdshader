// skillfx.js POOL_VERT / POOL_FRAG: the acid pool, a bubbling comic puddle. Plane of 2 x 2 on the floor;
// INSTANCE_CUSTOM = aPool (x seed, y alpha, z spread).
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, depth_draw_never, blend_premul_alpha, skip_vertex_transform;
#include "res://shaders/ink_lib.gdshaderinc"
#include "res://shaders/fx/fx_blend.gdshaderinc"
uniform float u_time = 0.0;
varying vec2 v_uv;
varying vec4 v_p;

float hash(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }

void vertex() {
	v_uv = UV;           // three's uv (v up)
	v_p = INSTANCE_CUSTOM;
	VERTEX = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz * (1.0 - 0.0003);
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = v_uv * 2.0 - 1.0; float r = length(p), a = atan(p.y, p.x), s = v_p.x * 6.283;
	float edge = (0.8 + 0.07 * sin(a * 3.0 + s) + 0.05 * sin(a * 5.0 + s * 2.3 + u_time * 0.8) + 0.035 * sin(a * 9.0 - u_time * 1.4 + s)) * v_p.z;
	if (r > edge) discard;
	float k = r / max(edge, 0.001);
	vec3 ink = vec3(0.08, 0.07, 0.11), lt = vec3(0.78, 1.0, 0.54), md = vec3(0.48, 0.89, 0.29), dk = vec3(0.24, 0.66, 0.16);
	vec3 col = k < 0.42 ? lt : (k < 0.8 ? md : dk);
	vec2 hc = fract(p * 11.0) - 0.5;
	if (length(hc) < 0.42 * smoothstep(0.5, 0.95, k)) col = dk * 0.72;
	vec2 bp = p * 3.6 + vec2(s, s * 0.7); vec2 bi = floor(bp); vec2 bf = fract(bp) - 0.5;
	float h = hash(bi + v_p.x * 13.0); float cyc = fract(u_time * (0.45 + h * 0.8) + h * 7.0);
	vec2 off = (vec2(hash(bi + 1.7), hash(bi + 4.1)) - 0.5) * 0.35;
	float br = 0.3 * cyc, bd = length(bf - off);
	if (h > 0.3 && k < 0.82) {
		if (cyc < 0.9) { if (bd < br) col = mix(lt, vec3(1.0), 0.3); if (abs(bd - br) < 0.055) col = ink; if (length(bf - off + vec2(br * 0.35, -br * 0.35)) < br * 0.22) col = vec3(1.0); }
		else if (bd < br * 1.35 && bd > br * 0.9 && fract(a * 1.2 + h) < 0.6) col = ink;
	}
	if (k > 0.9) col = ink;
	vec4 o = fx_over(col, v_p.y, SCREEN_UV);
	ALBEDO = o.rgb;
	ALPHA = o.a;
}
