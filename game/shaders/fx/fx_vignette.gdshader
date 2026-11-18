// boom.js B.Screen low-health vignette: the canvas radial gradient from R0 to R1 around the screen centre, deep ink at
// the rim through a crimson band. Stop alphas are driven every frame (heartbeat).
shader_type canvas_item;
uniform vec2 u_size = vec2(1280.0, 720.0);     // the rect in canvas units
uniform vec2 u_center = vec2(640.0, 360.0);
uniform float u_r0 = 100.0;
uniform float u_r1 = 800.0;
uniform float u_a1 = 0.0;    // stop 0.4
uniform float u_a2 = 0.0;    // stop 0.75
uniform float u_a3 = 0.0;    // stop 1

void fragment() {
	float d = distance(UV * u_size, u_center);
	float t = clamp((d - u_r0) / max(u_r1 - u_r0, 1e-3), 0.0, 1.0);
	vec4 c0 = vec4(50.0, 4.0, 12.0, 0.0) / 255.0, c1 = vec4(vec3(70.0, 6.0, 16.0) / 255.0, u_a1);
	vec4 c2 = vec4(vec3(34.0, 5.0, 12.0) / 255.0, u_a2), c3 = vec4(vec3(17.0, 13.0, 23.0) / 255.0, u_a3);
	vec4 c = t < 0.4 ? mix(c0, c1, t / 0.4) : (t < 0.75 ? mix(c1, c2, (t - 0.4) / 0.35) : mix(c2, c3, (t - 0.75) / 0.25));
	COLOR = c;
}
