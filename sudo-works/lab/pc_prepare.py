"""Logs into a fresh Ubuntu 26.04 cloud image (user you, cloud-init) and runs pc_setup.sh from an ISO that also holds friendly-recovery's .debs and the JetBrains Mono font (jb.ttf)."""
import time
from pc import *
v=VM(f'{WORK}/d.qcow2','prep2',("-cdrom",f'{WORK}/debs.iso'))
time.sleep(60); v.type('you\n',.1); time.sleep(4); v.type('tulips-42\n',.1); time.sleep(6)
v.type("sudo mount /dev/sr0 /mnt\n",.1); time.sleep(3); v.type('tulips-42\n',.1); time.sleep(3); v.shot('m.png')
v.type("sudo bash /mnt/setup.sh\n",.1)
for i in range(12):
    time.sleep(5)
    if v.p.poll() is not None: print('off'); break
    v.shot('a.png')
else: v.p.kill()
