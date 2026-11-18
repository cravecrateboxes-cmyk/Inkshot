// Gun skin / tactical shading. Port of Inkbolt src/game/gunskins.js (FRAG_PARS, FRAG_MAP, FRAG_LIGHT, FRAG_END,
// GS.tactical, worldGun, the rim option) on top of render.js toonMaterial (look 'none': classic ink clamp).
// One shader for: a gun in the viewmodel, a gun shown in the world, the arms / held items / attachments
// (GS.tactical: same light, no pattern). All maths in Inkbolt display values; see ink_lib.gdshaderinc.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled;

#include "ink_lib.gdshaderinc"

uniform sampler2D u_map : filter_nearest, repeat_enable;    // palette, or the 8 x 8 skin texture (cell flags in alpha)
uniform sampler2D u_surf : filter_nearest, repeat_enable;   // 8 x 8: R gloss, G metal per palette cell
uniform bool u_flags = false;                               // read the cell flags from u_map alpha (skin textures only)
uniform vec3 u_color = vec3(1.0);

// viewmodel light link (look.js updateViewmodel); world guns keep the constants
uniform vec3 u_vm_amb_lo = vec3(0.90, 0.82, 0.80);
uniform vec3 u_vm_amb_hi = vec3(0.95, 1.0, 1.07);
uniform vec3 u_vm_flash = vec3(0.0);
// directionalLights[0]: the viewmodel scene's sun sits in camera space (the viewmodel camera never moves), the world
// sun is a world direction
uniform vec3 u_light_dir = vec3(0.3, 0.9, 0.5);
uniform vec3 u_light_color = vec3(1.0);
uniform bool u_view_light = true;

uniform float u_pat = 0.0;
uniform float u_pat_s = 1.0;
uniform float u_shim = 0.0;
uniform float u_time = 0.0;
uniform float u_pat_glow = 0.0;
uniform vec3 u_pat_c = vec3(0.0);
uniform vec3 u_glow_c = vec3(0.0);
uniform vec3 u_shim_c = vec3(1.0, 0.92157, 0.70196);
uniform vec3 u_grad_c = vec3(1.0);
uniform vec2 u_grad_y = vec2(0.0, 1.0);

// loot rim (wdrops.js) and the light volume for guns lying in the world (worldGun)
uniform vec3 u_rim_c = vec3(0.0);
uniform float u_rim_a = 0.0;
uniform sampler2D u_grid : filter_linear, repeat_disable;
uniform vec4 u_grid_o = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec4 u_grid_y = vec4(0.9, 2.6, 1.0, 0.01);
uniform float u_grid_i = 0.0;
uniform float u_grid_on = 0.0;

varying float v_hull;
varying vec3 v_p;      // object-space position before skinning (three: position)
varying vec3 v_n;      // object-space normal (three: normal)
varying vec3 v_wp;     // world position

void vertex() {
	v_p = CUSTOM0.xyz;
	v_n = NORMAL;
	v_wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec4 mv = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	v_hull = 0.0;
	if (UV2.x > 0.0) {
		vec3 hd = (MODELVIEW_MATRIX * vec4(NORMAL * UV2.x, 0.0)).xyz;
		mv.xyz += hd * ink_width_classic(-mv.z, ink_out_k(PROJECTION_MATRIX[1][1], VIEWPORT_SIZE.y));
		v_hull = 1.0;
	}
	NORMAL = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL);
	VERTEX = mv.xyz;
}

// 2D surface coordinates: the plane the face looks along (sides of the gun: forward x up)
vec2 ib_uv(vec3 p, vec3 n) { n = abs(n); return n.x > max(n.y, n.z) ? p.zy : (n.y > n.z ? p.zx : p.xy); }

float ib_pattern(float t, vec3 p, vec3 n) {
	vec2 uv = ib_uv(p, n);
	if (t < 1.5) { float v = ib_n(p * 15.0) * 0.65 + ib_n(p * 38.0) * 0.35; return step(0.56, v) + step(0.44, v) * 0.45; }   // camo: 2 tones
	if (t < 2.5) {   // hex lattice
		vec2 q = uv * 62.0, r = vec2(1.0, 1.7320508), h = r * 0.5;
		vec2 a = mod(q, r) - h, b = mod(q - h, r) - h;
		vec2 g = dot(a, a) < dot(b, b) ? a : b;
		return smoothstep(0.40, 0.46, max(dot(abs(g), vec2(0.5, 0.8660254)), abs(g.x)));
	}
	if (t < 3.5) { vec2 q = floor(uv * 160.0); float w = mod(q.x + q.y, 4.0) < 2.0 ? 1.0 : 0.0; return w * 0.85; }   // carbon twill
	if (t < 4.5) { float g = fract(uv.y * 55.0 + sin(uv.x * 9.0) * 0.9 + ib_n(p * 9.0) * 2.2); return smoothstep(0.62, 0.9, g) * 0.9; }   // wood grain
	if (t < 5.5) {   // filigree scrolls, in 3D so the lines run unbroken over the box edges
		vec3 q = p * 95.0;
		float a = sin(q.x + sin(q.y * 0.9) * 2.4) + sin(q.y + sin(q.z * 0.8) * 2.2) + sin(q.z + sin(q.x * 0.7) * 2.0);
		return (1.0 - smoothstep(0.12, 0.3, abs(a))) * 0.9;
	}
	if (t < 6.5) return smoothstep(-0.2, 1.0, sin(dot(uv, vec2(18.0, 30.0)))) * 0.55;   // sheen bands
	if (t < 7.5) { float v = min(abs(ib_n(p * 16.0) - 0.5), abs(ib_n(p * 34.0 + 3.1) - 0.5) * 1.4); return 1.0 - smoothstep(0.012, 0.034, v); }   // molten veins
	if (t < 8.5) return 0.55 + 0.3 * ib_n(p * 7.0);   // oil slick
	if (t < 9.5) return 0.92;                         // aurora
	if (t < 10.5) { float g = sin(uv.y * 70.0 + sin(uv.x * 11.0 + ib_n(p * 5.0) * 5.0) * 3.2 + ib_n(p * 18.0) * 2.4); return smoothstep(0.1, 0.8, g) * 0.85; }   // damascus
	return 0.55 + 0.3 * ib_n(p * 6.0);                // pearl
}

// the pattern colour: most patterns use u_pat_c; oil slick, aurora and pearl paint their own
vec3 ib_pat_col(float t, vec3 p, vec3 n) {
	if (t > 7.5 && t < 8.5) {
		float h = ib_n(p * 4.5) * 1.4 + dot(n, vec3(0.45, 0.7, 0.3)) * 0.5 + u_time * 0.04;
		return mix(u_pat_c, 0.6 + 0.4 * cos(6.2832 * (h + vec3(0.0, 0.33, 0.67))), 0.62);
	}
	if (t > 8.5 && t < 9.5) {
		float k = ib_n(p * 3.5) * 0.9 + p.z * 2.2 + p.y * 1.6 + 0.2 * sin(u_time * 0.4);
		vec3 c = mix(vec3(0.06, 0.08, 0.26), u_pat_c, smoothstep(0.15, 0.6, fract(k)));
		c = mix(c, vec3(0.62, 0.32, 0.95), smoothstep(0.55, 0.95, fract(k)));
		c = mix(c, vec3(0.06, 0.08, 0.26), smoothstep(0.0, 0.25, abs(ib_n(p * 9.0) - 0.5)) * 0.55);
		return c + step(0.992, ib_h(floor(p * 220.0))) * 0.9;   // star specks
	}
	if (t > 10.5) return mix(u_pat_c, vec3(0.86, 0.95, 1.0), 0.5 + 0.5 * n.y);
	return u_pat_c;
}

vec4 ib_grid_at_w(vec3 p) {
	float n = u_grid_y.z, f = clamp((p.y - u_grid_y.x) / u_grid_y.y, 0.0, n - 1.0), s0 = floor(f), s1 = min(s0 + 1.0, n - 1.0);
	float u = (p.x - u_grid_o.x) * u_grid_o.z, vz = clamp((p.z - u_grid_o.y) * u_grid_o.w, u_grid_y.w, 1.0 - u_grid_y.w);
	return mix(texture(u_grid, vec2(u, (vz + s0) / n)), texture(u_grid, vec2(u, (vz + s1) / n)), f - s0);
}

void fragment() {
	vec3 col = u_ink;
	if (v_hull <= 0.5) {
		// map_fragment + FRAG_MAP
		vec4 texel = texture(u_map, UV);
		vec3 diffuse = u_color * texel.rgb;
		float ib_f = u_flags ? floor((1.0 - texel.a) * 8.0 + 0.5) : 0.0;   // 0 none, 1 pat, 2 glow, 3 shim, 4 pat + shim, 7 pat + shim + gradient
		bool pat_cell = ib_f == 1.0 || ib_f == 4.0 || ib_f == 7.0;
		if (ib_f == 7.0) diffuse = mix(diffuse, u_grad_c, smoothstep(u_grad_y.x, u_grad_y.y, v_p.y));
		float pat_v = 0.0;
		if (pat_cell && u_pat > 0.5) {
			pat_v = ib_pattern(u_pat, v_p * u_pat_s, v_n);
			diffuse = mix(diffuse, ib_pat_col(u_pat, v_p, v_n), pat_v);
		}
		// color_fragment (mapped materials multiply by the vertex colour's R: the baked cavity shading)
		diffuse *= COLOR.rrr;
		// FRAG_LIGHT
		vec3 ib_s = texture(u_surf, UV).rgb;
		vec3 nn = normalize(NORMAL);
		vec3 view = normalize(-VERTEX);
		vec3 ib_l = normalize(u_view_light ? u_light_dir : (VIEW_MATRIX * vec4(u_light_dir, 0.0)).xyz);
		vec3 ib_lc = min(u_light_color, vec3(1.25));
		float ao = COLOR.r;
		float nl = dot(nn, ib_l), w = nl * 0.5 + 0.5;
		float ramp = 0.46 + 0.24 * smoothstep(0.16, 0.40, w) + 0.30 * smoothstep(0.52, 0.82, w);
		vec3 up = u_view_light ? vec3(0.0, 1.0, 0.0) : normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
		float sky = dot(nn, up) * 0.5 + 0.5;
		vec3 amb = mix(u_vm_amb_lo, u_vm_amb_hi, sky);
		float near = 1.0 - smoothstep(0.9, 2.6, -VERTEX.z);
		float gr = mix(ib_h(floor(v_p * 620.0)), ib_n(vec3(v_p.x * 800.0, v_p.y * 800.0, v_p.z * 34.0)), step(0.4, ib_s.g));
		float grime = ib_n(v_p * 24.0) * 0.6 + ib_n(v_p * 61.0) * 0.4;
		vec3 base = diffuse * (1.0 + (gr - 0.5) * 0.085 * near) * (1.0 - grime * (0.05 + 0.5 * (1.0 - ao)) * near);
		col = base * ramp * amb * ib_lc + base * u_vm_flash;
		float nh = max(dot(nn, normalize(ib_l + view)), 0.0);
		float sp = pow(nh, mix(5.0, 110.0, ib_s.r)) * (0.06 + 0.94 * ib_s.r) * smoothstep(-0.05, 0.2, nl);
		col += mix(vec3(1.0), base * 1.5 + 0.22, ib_s.g) * sp * 0.62 * ao * ib_lc;
		float fr = pow(1.0 - max(dot(nn, view), 0.0), 3.0);
		col += mix(vec3(0.56, 0.64, 0.78), base, 0.35) * fr * (0.08 + 0.34 * ib_s.r) * (0.35 + 0.65 * sky);
		// worldGun: the light volume where the gun lies
		if (u_grid_on > 0.5) {
			vec4 gw = ib_grid_at_w(v_wp + vec3(0.0, 0.3, 0.0));
			col *= clamp(gw.a * 0.85 + dot(gw.rgb * gw.rgb * 4.0 * u_grid_i, vec3(0.2126, 0.7152, 0.0722)) * 0.6 + 0.12, 0.12, 1.0);
		}
		// rim (loot glow), after the light: it still shows in a dark room
		if (u_rim_a > 0.0) {
			float rim = pow(1.0 - max(dot(nn, view), 0.0), 2.2);
			col += u_rim_c * (rim * 0.9 + 0.08) * u_rim_a;
		}
		// FRAG_END: glow cells, emissive pattern, shimmer sweep
		if (ib_f == 2.0) col = mix(col, u_glow_c * (1.05 + 0.18 * sin(u_time * 3.2 + v_p.z * 9.0)), 0.88);
		if (u_pat_glow > 0.5 && pat_cell) col = mix(col, u_pat_c * (1.15 + 0.3 * sin(u_time * 2.2 + v_p.z * 14.0)), pat_v * 0.92);
		if (u_shim > 0.5 && ib_f >= 2.0) {
			float s = fract(v_p.z * 0.9 - v_p.y * 0.6 - u_time * 0.32);
			float b = smoothstep(0.0, 0.035, s) * (1.0 - smoothstep(0.035, 0.11, s));
			col += u_shim_c * b * 0.55;
		}
	}
	if (u_fog_on) col = mix(col, u_fog_color, ink_fog_factor(-VERTEX.z, v_wp.y));
	col = ink_cloak_world(col, v_hull, FRAGCOORD.xy);
	ALBEDO = ink_out(col);
}
