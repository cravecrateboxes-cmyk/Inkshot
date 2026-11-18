# CPU twin of the reference GL backend's fract(sin(dot(p, k)) * 43758.5453): bit-exact float32 emulation
import numpy as np, math
f32 = np.float32
A = f32((36288 - 20736 * math.sqrt(3)) / 5); B = f32(288 * math.sqrt(3) - 540); C = f32((47 - 9 * math.sqrt(3)) / 5)
Q = f32(0.25); PI2 = f32(0.15915494)
def sw_sin(x):
    x = x.astype(f32)
    x2 = (x * (-PI2)).astype(f32) + Q
    z = (Q - np.abs(x2 - np.rint(x2))).astype(f32)
    zz = (z * z).astype(f32)
    return ((((A * zz).astype(f32) + B).astype(f32) * zz).astype(f32) + C).astype(f32) * z
def sw_hash3(x, y, z):
    d = ((x.astype(f32) * f32(127.1)).astype(f32) + (y.astype(f32) * f32(311.7)).astype(f32)).astype(f32) + (z.astype(f32) * f32(74.7)).astype(f32)
    v = (sw_sin(d) * f32(43758.5453)).astype(f32)
    return (v - np.floor(v)).astype(f32)
def exact_hash3(x, y, z):
    d = ((x.astype(f32) * f32(127.1)).astype(f32) + (y.astype(f32) * f32(311.7)).astype(f32)).astype(f32) + (z.astype(f32) * f32(74.7)).astype(f32)
    v = (np.sin(d.astype(np.float64)).astype(f32) * f32(43758.5453)).astype(f32)
    return (v - np.floor(v)).astype(f32)
def noise(h, p):
    i = np.floor(p); f = p - i; f = f * f * (3 - 2 * f)
    def H(dx, dy, dz): return h(i[..., 0] + dx, i[..., 1] + dy, i[..., 2] + dz).astype(np.float64)
    mix = lambda a, b, t: a * (1 - t) + b * t
    return mix(mix(mix(H(0,0,0), H(1,0,0), f[...,0]), mix(H(0,1,0), H(1,1,0), f[...,0]), f[...,1]),
               mix(mix(H(0,0,1), H(1,0,1), f[...,0]), mix(H(0,1,1), H(1,1,1), f[...,0]), f[...,1]), f[...,2])
if __name__ == '__main__':
    N = 48; W = 96
    ref = np.fromfile('hash.bin', dtype=f32).reshape(W, W, W)   # [z][y][x]
    zs, ys, xs = np.mgrid[-N:N, -N:N, -N:N]
    em = sw_hash3(xs, ys, zs)
    print('lattice hash bit-exact share:', (em == ref).mean(), 'max abs diff', np.abs(em - ref).max())
    ex = exact_hash3(xs, ys, zs)
    print('vs exact-sin hash: mean abs diff', np.abs(ex - ref).mean(), '(0.333 = unrelated uniform values)')
    print('histogram sw   ', np.histogram(ref, bins=10, range=(0, 1))[0] / ref.size)
    print('histogram exact', np.histogram(ex, bins=10, range=(0, 1))[0] / ref.size)
    # molten veins coverage over a gun-sized box
    rng = np.random.default_rng(1); p = rng.uniform([-0.06, -0.12, -0.45], [0.06, 0.14, 0.45], size=(400000, 3))
    for name, h in (('reference backend', sw_hash3), ('exact sin', exact_hash3)):
        v = np.minimum(np.abs(noise(h, p * 16.0) - 0.5), np.abs(noise(h, p * 34.0 + 3.1) - 0.5) * 1.4)
        m = 1 - np.clip((v - 0.012) / (0.034 - 0.012), 0, 1); m = m  # smoothstep arg
        print(name, ': vein mask > 0.5 over the box volume: %.3f' % ((v < 0.023).mean()))
