"""Which chip is this?"""
import jax

chip = jax.devices()[0]
print(f"{chip.platform.upper()}: {chip.device_kind}")
