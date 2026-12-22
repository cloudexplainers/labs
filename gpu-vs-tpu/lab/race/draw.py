"""Round 2: draw a short film. Every pixel is its own little program: no big grid to multiply."""
import sys
import time
import jax
import jax.numpy as jnp
import numpy as np

W, H, FRAMES = 1920, 1080, 240
STEPS, SHADOW = 88, 40
SAVE = "--save" in sys.argv
vec = lambda *v: jnp.stack(jnp.broadcast_arrays(*v), -1)
length = lambda v: jnp.sqrt((v * v).sum(-1))
unit = lambda v: v / (length(v)[..., None] + 1e-9)
mix = lambda a, b, t: a + (b - a) * t


def height(cx, cz, t):
    wave = jnp.sin(0.55 * (cx + cz) - 2.2 * t)          # a pulse runs across the grid of blocks
    return 0.55 + 0.45 * wave


def scene(p, t):
    """Distance from point p to the nearest thing: an endless grid of rounded blocks on a floor."""
    x, y, z = p[..., 0], p[..., 1], p[..., 2]
    d = y
    cx, cz = jnp.floor(x), jnp.floor(z)
    for ox in (-1, 0, 1):
        for oz in (-1, 0, 1):
            gx, gz = cx + ox, cz + oz
            inside = (jnp.maximum(jnp.abs(gx + 0.5), jnp.abs(gz + 0.5)) < 8).astype(jnp.float32)
            h = height(gx, gz, t) * inside
            qx, qz = jnp.abs(x - gx - 0.5) - 0.34, jnp.abs(z - gz - 0.5) - 0.34
            qy = jnp.abs(y - h * 0.5) - h * 0.5
            outside = jnp.sqrt(jnp.maximum(qx, 0) ** 2 + jnp.maximum(qy, 0) ** 2 + jnp.maximum(qz, 0) ** 2)
            box = outside + jnp.minimum(jnp.maximum(qx, jnp.maximum(qy, qz)), 0) - 0.07
            d = jnp.minimum(d, jnp.where(inside > 0, box, 1e3))
    return d


def march(o, r, t, steps, far):
    def step(i, s):
        dist, near = s
        d = scene(o + r * dist[..., None], t)
        return dist + d * 0.9, jnp.minimum(near, 9 * d / jnp.maximum(dist, 1e-3))
    dist, near = jax.lax.fori_loop(0, steps, step, (jnp.full(r.shape[:-1], 0.02), jnp.ones(r.shape[:-1])))
    return jnp.minimum(dist, far), near


@jax.jit
def frame(t):
    px = (jnp.arange(W) + 0.5 - W / 2) / H
    py = -(jnp.arange(H) + 0.5 - H / 2) / H
    a = 0.55 + 0.10 * t
    eye = jnp.array([19.0 * jnp.cos(a), 11.5, 19.0 * jnp.sin(a)])
    fwd = unit(jnp.array([0.0, -0.6, 0.0]) - eye)
    right = unit(jnp.cross(fwd, jnp.array([0.0, 1.0, 0.0])))
    up = jnp.cross(right, fwd)
    ray = unit(fwd * 1.65 + px[None, :, None] * right + py[:, None, None] * up)
    dist, _ = march(eye, ray, t, STEPS, 60.0)
    p = eye + ray * dist[..., None]
    e = 1e-3
    n = unit(vec(*[scene(p + e * jnp.eye(3)[i], t) - scene(p - e * jnp.eye(3)[i], t) for i in range(3)]))
    sun = unit(jnp.array([-0.55, 0.75, 0.35]))
    _, lit = march(p + n * 0.02, jnp.broadcast_to(sun, p.shape), t, SHADOW, 20.0)
    lit = jnp.clip(lit, 0, 1)
    sunlight = jnp.clip((n * sun).sum(-1), 0, 1) * lit
    sky = 0.5 + 0.5 * n[..., 1]
    glow = jnp.clip((height(jnp.floor(p[..., 0]), jnp.floor(p[..., 2]), t) - 0.62) / 0.38, 0, 1)
    block = (p[..., 1] > 0.02)[..., None]
    base = mix(jnp.array([0.20, 0.09, 0.50]), jnp.array([1.0, 0.50, 0.07]), glow[..., None])
    floor = jnp.array([0.045, 0.03, 0.09])
    colour = jnp.where(block, base, floor)
    light = sunlight[..., None] * jnp.array([1.75, 1.30, 0.95]) + sky[..., None] * jnp.array([0.16, 0.15, 0.30])
    shine = jnp.clip((unit(sun - ray) * n).sum(-1), 0, 1) ** 48 * lit
    colour = colour * light + 0.35 * shine[..., None]
    fog = jnp.exp(-0.00012 * dist ** 2.4)[..., None]
    colour = mix(jnp.array([0.012, 0.007, 0.035]), colour, fog)
    return (jnp.clip(colour, 0, 1) ** (1 / 2.2) * 255).astype(jnp.uint8)


if __name__ == "__main__":
    frame(0.0).block_until_ready()          # warm up: the first call compiles
    kept, start = [], time.perf_counter()
    for i in range(FRAMES):
        kept.append(frame(i / 30))
    kept[-1].block_until_ready()
    secs = time.perf_counter() - start
    print(f"{FRAMES} frames, {W} x {H}")
    print(f"{secs:.2f} seconds  ({FRAMES / secs:.0f} frames a second)")
    if SAVE:                                 # off camera: keep the film to show it
        import subprocess
        from PIL import Image
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                               "-r", "30", "-i", "-", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "film.mp4"],
                              stdin=subprocess.PIPE)
        for i, f in enumerate(kept):
            f = np.asarray(f)
            ff.stdin.write(f.tobytes())
            if i in (0, 120):
                Image.fromarray(f).save(f"film-{i:03d}.png")
        ff.stdin.close()
        ff.wait()
