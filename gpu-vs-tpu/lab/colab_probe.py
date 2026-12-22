import subprocess, os, platform, time
def sh(c):
    r = subprocess.run(c, shell=True, capture_output=True, text=True); return (r.stdout + r.stderr).strip()
print("== nvidia-smi"); print(sh("nvidia-smi 2>&1 | head -30"))
print("== gpu query"); print(sh("nvidia-smi --query-gpu=name,memory.total,power.limit,driver_version --format=csv 2>&1"))
print("== cpu"); print(sh("lscpu | grep -E 'Model name|^CPU\\(s\\)|Thread|Socket'"))
print("== ram"); print(sh("free -h | head -2"))
print("== disk"); print(sh("df -h / | tail -1"))
print("== os/python"); print(sh("grep PRETTY /etc/os-release"), platform.python_version())
print("== tpu env"); print({k: v for k, v in os.environ.items() if k.startswith(("TPU_", "COLAB_TPU", "COLAB_GPU", "ACCELERATOR"))})
t = time.time()
import jax, jaxlib
print("== jax", jax.__version__, "jaxlib", jaxlib.__version__)
print("backend", jax.default_backend(), "count", jax.device_count())
for d in jax.devices():
    print(repr(d), "|", d.device_kind, "|", d.platform)
try:
    m = jax.devices()[0].memory_stats(); print("memory_stats", {k: m[k] for k in m if "limit" in k or "in_use" in k})
except Exception as e: print("memory_stats error", e)
import jax.numpy as jnp
x = jnp.ones((2048, 2048), jnp.bfloat16); print("matmul ok", float((x @ x)[0, 0]), "import+first op %.1fs" % (time.time() - t))
print("== packages"); print(sh("pip list 2>/dev/null | grep -iE '^(jax|jaxlib|libtpu|flax|torch|torch-xla|torch_xla|tensorflow|optax|transformers|vllm|numpy) '"))
