shader_type canvas_item;
render_mode blend_disabled, unshaded;
// thumbs.js toUrl(): the solid ink contour round the silhouette. 'ink' = the picture filled with #15121C (source-in),
// drawn 16 times on a circle of u_ink px and once more at (0, u_ink + 1) (heavier under the bottom edge), then the
// picture on top. All source-over on premultiplied pixels; the result is written with straight alpha.
uniform sampler2D u_small : filter_linear, repeat_disable;   // premultiplied
uniform float u_ink = 3.0;
uniform vec2 u_size = vec2(420.0, 210.0);
float a_at(vec2 uv) {
	if (uv.x < 0.0 || uv.y < 0.0 || uv.x > 1.0 || uv.y > 1.0) return 0.0;
	return texture(u_small, uv).a;
}
void fragment() {
	float keep = 1.0;   // product of (1 - a_i)
	if (u_ink > 0.0) {
		for (int i = 0; i < 16; i++) {
			float t = float(i) / 16.0 * 6.283185307179586;
			// drawImage(ink, dx, dy): the output pixel reads the source at (p - d)
			keep *= 1.0 - a_at(UV - vec2(cos(t), sin(t)) * u_ink / u_size);
		}
		keep *= 1.0 - a_at(UV - vec2(0.0, u_ink + 1.0) / u_size);
	}
	float ink_a = 1.0 - keep;
	vec4 s = texture(u_small, UV);
	vec3 ink = vec3(21.0, 18.0, 28.0) / 255.0;
	vec3 rgb = s.rgb + ink * ink_a * (1.0 - s.a);
	float a = s.a + ink_a * (1.0 - s.a);
	COLOR = a > 0.0 ? vec4(rgb / a, a) : vec4(0.0);
}
