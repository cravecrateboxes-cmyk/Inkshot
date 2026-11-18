// As ink_actor.gdshader, but the colour is written in light() so the DirectionalLight3D's shadow darkens the sun term.
// Needs exactly one DirectionalLight3D lighting the mesh's layers; with none the mesh draws black.
shader_type spatial;
render_mode skip_vertex_transform, cull_back, fog_disabled, ambient_light_disabled;
#define INK_ACTOR
#define INK_LIT
#include "ink_surface.gdshaderinc"
