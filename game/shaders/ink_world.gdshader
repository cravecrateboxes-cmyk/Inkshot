// Map kits and code-built floors / walls: the tactical look's surface light model, kind 'world' (surface.js), with
// the tiling detail array (three projections) and the ink outline. No sun shadow in this variant.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled;
#define INK_WORLD
#define INK_DETAIL 2
#include "ink_surface.gdshaderinc"
