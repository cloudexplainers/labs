"""The catch: work is compiled for its exact sizes. A new size means a new compile."""
import time
import jax
import jax.numpy as jnp

# 16-bit numbers: bfloat16 where the chip has it, float16 on GPUs older than 2020 (a T4 has no bfloat16 hardware)
chip = jax.devices()[0]
HALF = jnp.float16 if chip.platform == "gpu" and float(chip.compute_capability) < 8 else jnp.bfloat16

work = jax.jit(lambda a: (a @ a.T).sum())
for rows in [1000, 1001, 1002, 1000, 1001, 1002]:
    a = jnp.ones((rows, 4096), HALF)
    start = time.perf_counter()
    work(a).block_until_ready()
    print(f"{rows} rows: {(time.perf_counter() - start) * 1000:6.1f} ms")
