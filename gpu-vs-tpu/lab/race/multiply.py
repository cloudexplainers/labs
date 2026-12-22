"""Round 1: multiply two big grids of numbers, again and again."""
import time
import jax
import jax.numpy as jnp

SIZE, TIMES = 16_384, 1_000
# 16-bit numbers: bfloat16 where the chip has it, float16 on GPUs older than 2020 (a T4 has no bfloat16 hardware)
chip = jax.devices()[0]
HALF = jnp.float16 if chip.platform == "gpu" and float(chip.compute_capability) < 8 else jnp.bfloat16

key = jax.random.key(0)
a = jax.random.normal(key, (SIZE, SIZE), HALF) / 128
b = jax.random.normal(key, (SIZE, SIZE), HALF)

multiply = jax.jit(lambda a, b: a @ b)
multiply(a, b).block_until_ready()          # warm up: the first call compiles

start = time.perf_counter()
for _ in range(TIMES):
    b = multiply(a, b)
b.block_until_ready()
secs = time.perf_counter() - start

trillions = 2 * SIZE**3 * TIMES / secs / 1e12
print(f"{TIMES:,} multiplies of {SIZE:,} x {SIZE:,} ({jnp.dtype(HALF).name})")
print(f"{secs:.2f} seconds  ({trillions:.0f} trillion operations a second)")
