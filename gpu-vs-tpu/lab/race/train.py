"""Round 3: a real AI job. Train a small language model (a mini GPT) on Shakespeare's plays."""
import sys
import time
import jax
import jax.numpy as jnp
import numpy as np

# 16-bit numbers: bfloat16 where the chip has it, float16 on GPUs older than 2020 (a T4 has no bfloat16 hardware)
chip = jax.devices()[0]
HALF = jnp.float16 if chip.platform == "gpu" and float(chip.compute_capability) < 8 else jnp.bfloat16
SCALE = 1024.0 if HALF == jnp.float16 else 1.0     # float16 needs its small gradients scaled up, or they round to zero

LAYERS, WIDTH, HEADS, SEQ, BATCH, STEPS = 12, 1024, 16, 512, 16, 300
if "--tiny" in sys.argv:                       # a quick check of the code on a laptop
    LAYERS, WIDTH, HEADS, SEQ, BATCH, STEPS = 2, 64, 4, 64, 4, 20

text = np.frombuffer(open("shakespeare.txt", "rb").read(), np.uint8)
rng = np.random.default_rng(0)


def batch():
    at = rng.integers(0, len(text) - SEQ - 1, BATCH)
    x = np.stack([text[i:i + SEQ + 1] for i in at]).astype(np.int32)
    return x[:, :-1], x[:, 1:]


def init(key):
    def dense(k, a, b):
        return jax.random.normal(k, (a, b), jnp.float32) * a ** -0.5
    keys = iter(jax.random.split(key, 4 * LAYERS + 2))
    layers = [dict(qkv=dense(next(keys), WIDTH, 3 * WIDTH), out=dense(next(keys), WIDTH, WIDTH) / LAYERS,
                   up=dense(next(keys), WIDTH, 4 * WIDTH), down=dense(next(keys), 4 * WIDTH, WIDTH) / LAYERS)
              for _ in range(LAYERS)]
    return dict(embed=dense(next(keys), 256, WIDTH), pos=dense(next(keys), SEQ, WIDTH) * 0.1, layers=layers)


def norm(x):
    x32 = x.astype(jnp.float32)
    return (x32 * jax.lax.rsqrt((x32 * x32).mean(-1, keepdims=True) + 1e-6)).astype(x.dtype)


def forward(p, x):
    bf = lambda w: w.astype(HALF)                  # do the big multiplies in 16-bit numbers, like most real training
    h = bf(p["embed"][x] + p["pos"])
    mask = jnp.tril(jnp.ones((SEQ, SEQ), bool))
    for L in p["layers"]:
        q, k, v = jnp.split(norm(h) @ bf(L["qkv"]), 3, -1)
        q, k, v = (t.reshape(BATCH, SEQ, HEADS, -1) for t in (q, k, v))
        score = jnp.einsum("bqhd,bkhd->bhqk", q, k).astype(jnp.float32) / (WIDTH // HEADS) ** 0.5
        att = jax.nn.softmax(jnp.where(mask, score, -1e9), -1).astype(HALF)
        h = h + jnp.einsum("bhqk,bkhd->bqhd", att, v).reshape(BATCH, SEQ, WIDTH) @ bf(L["out"])
        h = h + jax.nn.gelu(norm(h) @ bf(L["up"])) @ bf(L["down"])
    return (norm(h) @ bf(p["embed"]).T).astype(jnp.float32)


def loss_fn(p, x, y):
    logits = forward(p, x)
    return -jnp.take_along_axis(jax.nn.log_softmax(logits), y[..., None], -1).mean()


@jax.jit
def step(p, m, v, t, x, y):
    loss, g = jax.value_and_grad(lambda p: loss_fn(p, x, y) * SCALE)(p)
    loss, g = loss / SCALE, jax.tree.map(lambda g: g / SCALE, g)
    m = jax.tree.map(lambda m, g: 0.9 * m + 0.1 * g, m, g)
    v = jax.tree.map(lambda v, g: 0.99 * v + 0.01 * g * g, v, g)
    lr = 3e-4 * jnp.minimum(1.0, t / 50)
    p = jax.tree.map(lambda p, m, v: p - lr * (m / (1 - 0.9 ** t)) / (jnp.sqrt(v / (1 - 0.99 ** t)) + 1e-8), p, m, v)
    return p, m, v, loss


p = init(jax.random.key(0))
m = jax.tree.map(jnp.zeros_like, p)
v = jax.tree.map(jnp.zeros_like, p)
size = sum(a.size for a in jax.tree.leaves(p))
print(f"model: {size / 1e6:.0f} million numbers to learn")

x, y = batch()
p, m, v, loss = step(p, m, v, 1.0, x, y)        # warm up: the first step compiles
first = float(loss)
start = time.perf_counter()
for t in range(2, STEPS + 2):
    x, y = batch()
    p, m, v, loss = step(p, m, v, float(t), x, y)
last = float(loss)
secs = time.perf_counter() - start
print(f"{STEPS} training steps: loss {first:.2f} -> {last:.2f}")
print(f"{secs:.1f} seconds  ({STEPS * BATCH * SEQ / secs:,.0f} letters a second)")
