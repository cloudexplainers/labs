# The lab behind "How Does sudo Actually Work on Linux?" (P271)

- `up.sh` starts two containers with systemd: `debian` (Debian 13, sudo 1.9.16p2) and `ubuntu` (Ubuntu 26.04, sudo-rs). Users: `you` (in the sudo group) and `dave` (not in it). The passwords are made up.
- `type.py` types every command and writes `../demo_output.json`; `film.py` records the terminal clips.
- The rescue runs on a virtual PC (`pc.py` drives and films QEMU from outside, through its control socket). To prepare the image: take Ubuntu 26.04's cloud image, make a cloud-init seed with the user `you`, boot it once, then run `pc_prepare.py` with an ISO (`debs.iso`) holding `pc_setup.sh` as `setup.sh`, the `friendly-recovery` packages and JetBrains Mono as `jb.ttf`. It leaves `ready.qcow2` in `$PC_WORK`.
- Only ever take the s off sudo on a machine you can throw away.
