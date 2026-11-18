import numpy as np, json, sys
from PIL import Image
f32 = np.float32
def sin_exact(x): return np.sin(x.astype(np.float64)).astype(f32)
def sin_sw(x):
    # SwiftShader ShaderCore Sin(): quarter-angle minimax polynomials, two double-angle steps
    x = x.astype(f32)
    y = (x * f32(1.59154943e-1)).astype(f32)
    y = (y - np.round(y)).astype(f32)
    y2 = (y * y).astype(f32)
    c1 = (y2 * (y2 * (y2 * f32(-0.0204391631) + f32(0.2536086171)) + f32(-1.2336977925)) + f32(1.0)).astype(f32)
    s1 = (y * (y2 * (y2 * (y2 * f32(-0.0046075748) + f32(0.0796819754)) + f32(-0.645963615)) + f32(1.5707963235))).astype(f32)
    c2 = ((c1 * c1) - (s1 * s1)).astype(f32)
    s2 = (f32(2.0) * s1 * c1).astype(f32)
    r = (f32(1.0) / (s2 * s2 + c2 * c2)).astype(f32)
    return (f32(2.0) * s2 * c2 * r).astype(f32)
def make(sinf):
    def h3(p):
        d = (p[..., 0] * f32(127.1) + p[..., 1] * f32(311.7) + p[..., 2] * f32(74.7)).astype(f32)
        v = (sinf(d) * f32(43758.5453)).astype(f32)
        return (v - np.floor(v)).astype(f32)
    def n3(p):
        i = np.floor(p).astype(f32); f = (p - i).astype(f32); f = (f * f * (f32(3.0) - f32(2.0) * f)).astype(f32)
        def c(dx, dy, dz): return h3(i + np.array([dx, dy, dz], f32))
        def mix(a, b, t): return (a * (f32(1) - t) + b * t).astype(f32)
        fx, fy, fz = f[..., 0], f[..., 1], f[..., 2]
        return mix(mix(mix(c(0,0,0), c(1,0,0), fx), mix(c(0,1,0), c(1,1,0), fx), fy), mix(mix(c(0,0,1), c(1,0,1), fx), mix(c(0,1,1), c(1,1,1), fx), fy), fz)
    return n3
def sky(cam, W, H, sinf):
    yaw, pitch, fov = cam['yaw'], cam['pitch'], np.radians(cam['fov'])
    xs = (np.arange(W) + 0.5) / W * 2 - 1; ys = 1 - (np.arange(H) + 0.5) / H * 2
    X, Y = np.meshgrid(xs, ys)
    t = np.tan(fov / 2); d = np.stack([X * t * W / H, Y * t, -np.ones_like(X)], -1)
    cp, sp, cy, sy = np.cos(pitch), np.sin(pitch), np.cos(yaw), np.sin(yaw)
    Rx = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    d = d @ (Ry @ Rx).T; d /= np.linalg.norm(d, axis=-1, keepdims=True); d = d.astype(f32)
    n3 = make(sinf)
    q = (d[..., [0, 2]] / np.maximum(d[..., 1:2] + f32(0.12), f32(0.05))).astype(f32)
    def P(k, z): return np.concatenate([q * f32(k), np.full(q.shape[:-1] + (1,), z, f32)], -1)
    cl = n3(P(1.3, 1.0)) * f32(0.55) + n3(P(3.1, 4.0)) * f32(0.3) + n3(P(7.0, 9.0)) * f32(0.15)
    sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
    return sm(0.52, 0.78, cl) * sm(0.0, 0.22, d[..., 1]) * 0.5
shots = json.load(open('shots.json'))
s = [x for x in shots if x['plan'] == sys.argv[1] and x['name'] == sys.argv[2]][0]
W, H = 640, 360
ref = np.asarray(Image.open(s['ref']).convert('L').resize((W, H)), np.float32) / 255
for name, fn in [('exact', sin_exact), ('swiftshader', sin_sw)]:
    cm = sky(s['cam'], W, H, fn)
    top = slice(0, 110)
    a = cm[top].ravel(); b = ref[top].ravel()
    print(name, 'correlation of cloud mask with reference brightness (top rows):', round(float(np.corrcoef(a, b)[0, 1]), 3))
    Image.fromarray((np.clip(cm * 2, 0, 1) * 255).astype(np.uint8)).save('sky_%s.png' % name)
Image.fromarray((ref * 255).astype(np.uint8)).save('sky_ref.png')
