// Classic toon material: three.js r128 MeshToonMaterial + the render.js toonMaterial patches (look 'none').
// Included by ink_toon.gdshader (palette / nearest map) and ink_toon_linear.gdshader (filtered map).
#include "ink_lib.gdshaderinc"

#ifdef INK_MAP_LINEAR
uniform sampler2D u_map : filter_linear_mipmap, repeat_enable, hint_default_white;
#else
uniform sampler2D u_map : filter_nearest, repeat_enable, hint_default_white;
#endif
uniform vec3 u_color = vec3(1.0);
uniform vec3 u_emissive = vec3(0.0);
// vertex colours: 0 off, 1 rgb (no map), 2 R only (mapped materials: R = baked AO, G and B carry other data)
uniform int u_vc_mode = 1;
// the 4-texel gradient map (render.js makeGradient): band 0 tinted toward PAL.shadow, band 1 = 0.9, bands 2-3 = 1
uniform vec3 u_grad0 = vec3(0.62353, 0.59608, 0.72157);
uniform vec3 u_grad1 = vec3(0.90196);
// directionalLights[0]
uniform vec3 u_light_dir = vec3(0.42, 0.82, 0.38);
uniform vec3 u_light_color = vec3(1.0);
uniform bool u_view_light = false;
// per-instance flash / ink (three: the aFx attribute of toonMaterial({ fx: true }))
instance uniform vec2 u_fx = vec2(0.0);

varying float v_hull;
varying vec3 v_wp;

void vertex() {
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

void fragment() {
	vec3 col = u_ink;
	if (v_hull <= 0.5) {
		vec4 texel = texture(u_map, UV);
		vec3 diffuse = u_color * texel.rgb;
		if (u_vc_mode == 1) diffuse *= COLOR.rgb;
		else if (u_vc_mode == 2) diffuse *= COLOR.rrr;
		// RE_Direct_Toon: gradientMap sampled (nearest, 4 texels) at dot(N, L) * 0.5 + 0.5; irradiance * PI * diffuse / PI
		vec3 l = normalize(u_view_light ? u_light_dir : (VIEW_MATRIX * vec4(u_light_dir, 0.0)).xyz);
		float g = dot(normalize(NORMAL), l) * 0.5 + 0.5;
		vec3 grad = g < 0.25 ? u_grad0 : (g < 0.5 ? u_grad1 : vec3(1.0));
		col = diffuse * grad * u_light_color + u_emissive;
		col = mix(col, vec3(1.0), u_fx.x);
		col = mix(col, u_ink, u_fx.y);
#ifdef INK_ALPHA
		ALPHA = texel.a;
#endif
	}
	if (u_fog_on) col = mix(col, u_fog_color, ink_fog_factor(-VERTEX.z, v_wp.y));
	col = ink_cloak_world(col, v_hull, FRAGCOORD.xy);
	ALBEDO = ink_out(col);
}
