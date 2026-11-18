// Robots, troopers, drops, pickups: the tactical look's surface light model, kind 'actor' (surface.js) with the ink
// outline. Sun shadows are not received in this variant (see ink_actor_lit.gdshader).
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled;
#define INK_ACTOR
#include "ink_surface.gdshaderinc"
