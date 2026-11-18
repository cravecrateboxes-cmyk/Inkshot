// fx.js atlasMaterial(tex, {}): MeshBasicMaterial on the 4 x 4 decal atlas, alpha test 0.5, opaque (bullet holes,
// splats, scorch, ink puff particles). Instance colour multiplies; INSTANCE_CUSTOM.xy = atlas cell (column, row).
shader_type spatial;
render_mode unshaded, cull_disabled, fog_disabled, skip_vertex_transform;
#include "res://shaders/ink_lib.gdshaderinc"
uniform sampler2D u_map : filter_linear_mipmap, repeat_disable;
uniform vec3 u_color = vec3(1.0);
uniform float u_pull = 0.0;            // stands in for three's polygonOffset: a hair toward the camera
varying vec3 v_col;
varying vec2 v_uv;
varying float v_wy;

void vertex() {
	// three: vUv = uv * 0.25 + aUv, aUv = (cx * 0.25, 1 - (cy + 1) * 0.25), v up
	v_uv = vec2(UV.x * 0.25 + INSTANCE_CUSTOM.x * 0.25, (INSTANCE_CUSTOM.y + 1.0) * 0.25 - UV.y * 0.25);
	v_col = COLOR.rgb;
	v_wy = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y;
	VERTEX = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz * (1.0 - u_pull);
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec4 t = texture(u_map, v_uv);
	if (t.a < 0.5) discard;
	vec3 c = t.rgb * u_color * v_col;
	if (u_fog_on) c = mix(c, u_fog_color, ink_fog_factor(-VERTEX.z, v_wy));
	ALBEDO = ink_out(c);
}
