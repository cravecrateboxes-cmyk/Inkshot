// As ink_world.gdshader, with the DirectionalLight3D's shadow on the sun term (colour written in light()).
shader_type spatial;
render_mode skip_vertex_transform, cull_back, fog_disabled, ambient_light_disabled;
#define INK_WORLD
#define INK_DETAIL 2
#define INK_LIT
#include "ink_surface.gdshaderinc"
