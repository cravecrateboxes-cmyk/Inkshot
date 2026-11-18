// Shadow caster pass of shadows.js: the casters' BACK faces (three's shadow pass draws the flipped side of a
// FrontSide material), outline shells thrown away (depthMat: the inverted shell must not shadow its own object),
// linear light-space depth written as two half-float channels (see zone_shadow.gdshaderinc).
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_front, fog_disabled, shadows_disabled;
uniform float u_near = 1.0;
uniform float u_far = 520.0;
void vertex() {
	vec3 mv = (MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (UV2.x > 0.0) mv = vec3(0.0, 0.0, 1.0e6);   // behind the light camera: clipped (all three corners of a shell triangle)
	VERTEX = mv;
}
void fragment() {
	float d = clamp((-VERTEX.z - u_near) / (u_far - u_near), 0.0, 1.0);
	float s = d * 1024.0;
	ALBEDO = vec3(floor(s) / 1024.0, fract(s), 0.0);
}
