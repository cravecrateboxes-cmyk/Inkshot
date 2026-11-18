// boom.js puffMaterial(): toon fireball / smoke spheres. Banded shading, halftone shadow, ink rim (inverted hull:
// UV2.x > 0, NORMAL = hull direction), ragged ink-edged dissolve. Instance colour = ramp colour,
// INSTANCE_CUSTOM = aP (x highlight mix, y dissolve, z seed).
shader_type spatial;
render_mode unshaded, cull_back, fog_disabled, skip_vertex_transform;
#include "res://shaders/ink_lib.gdshaderinc"
uniform vec3 u_puff_ink = vec3(0.08235, 0.07059, 0.10980);
uniform vec3 u_hl = vec3(1.0, 0.97255, 0.84706);
uniform vec3 u_light = vec3(-0.41985, 0.77972, 0.45983);
uniform vec3 u_shade = vec3(0.68, 0.58, 0.8);
uniform float u_dot = 6.0;
uniform vec3 u_puff_k = vec3(1.0);
varying vec3 v_n;
varying vec3 v_obj;
varying float v_hull;
varying vec3 v_col;
varying vec3 v_p;
varying float v_wy;

void vertex() {
	v_obj = VERTEX; v_p = INSTANCE_CUSTOM.xyz; v_col = COLOR.rgb;
	vec4 mv = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	v_hull = 0.0;
	if (UV2.x > 0.0) {
		vec3 hd = (MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz;
		float L = length(hd);
		if (L > 1e-5) mv.xyz += hd / L * max(u_out_base, ink_out_k(PROJECTION_MATRIX[1][1], VIEWPORT_SIZE.y) * -mv.z) * 1.3;
		v_hull = 1.0;
		v_n = vec3(0.0, 0.0, 1.0);
	} else {
		v_n = normalize((MODELVIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	}
	v_wy = (INV_VIEW_MATRIX * vec4(mv.xyz, 1.0)).y;
	VERTEX = mv.xyz;
	NORMAL = v_n;
}

void fragment() {
	float s = v_p.z;
	float n = 0.5 + (sin(v_obj.x * 5.1 + s) + sin(v_obj.y * 4.3 + s * 1.7) + sin(v_obj.z * 6.7 - s * 0.9) + sin((v_obj.x + v_obj.y) * 3.3 + s * 2.3)) * 0.125;
	if (n < v_p.y) discard;
	vec3 c;
	if (v_hull > 0.5 || (v_p.y > 0.001 && n < v_p.y + 0.075)) c = u_puff_ink;
	else {
		float d = dot(normalize(v_n), u_light);
		c = v_col;
		if (d > 0.42) c = mix(v_col, u_hl, v_p.x);
		else if (d < -0.1) {
			c = v_col * u_shade;
			// gl_FragCoord has its origin at the bottom left
			vec2 q = fract(vec2(FRAGCOORD.x, VIEWPORT_SIZE.y - FRAGCOORD.y) / u_dot) - 0.5;
			if (dot(q, q) < 0.05 + clamp(-0.1 - d, 0.0, 0.8) * 0.2) c *= 0.66;
		}
	}
	if (v_hull < 0.5) c *= u_puff_k;
	if (u_fog_on) c = mix(c, u_fog_color, ink_fog_factor(-VERTEX.z, v_wy));
	ALBEDO = ink_out(c);
}
