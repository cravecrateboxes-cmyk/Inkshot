// Classic toon material with ink outline (render.js toonMaterial, look 'none'); filtered (mip-mapped) map.
shader_type spatial;
render_mode unshaded, skip_vertex_transform, cull_back, fog_disabled;
#define INK_MAP_LINEAR
#include "ink_toon_body.gdshaderinc"
