# The lab behind "How the Linux Kernel Works"

Everything here runs on a Linux machine you can throw away. Each program compiles with `gcc -w name.c -o name`.

- The small programs: `hello.c` (says hello), `grab.c` (one forbidden instruction), `busy.c` (adds numbers forever), `gaps.c` (notices when it was frozen), `same.c` (two programs, one address), `greedy.c` (asks for 10 GB). `clock.c` and `report.py` are for the crash and the hanging program.
- `type.py` types every command as the user `you` and writes down what came back. `disk.sh` makes a small disk with one note on it, and `extra.py` reads the note back by its block number.
- `trace.py` records one run of `hello` with the kernel's own tracer (ftrace) and writes down every moment the kernel took over, in millionths of a second. That recording became the sound in the video.
- `pc.sh` builds a tiny computer for QEMU (Ubuntu's 7.0 kernel, one shell, our programs). `film.py freeze` stops it halfway through a request with gdb; `film.py crash` kills a program on it, then crashes its kernel.
- `count_source.py` counts the lines in a Linux source tarball from kernel.org.
- Never write `c` to `/proc/sysrq-trigger` on a computer you care about: it stops at once and unsaved work is lost.

## Every command, in the order of the video

On your own Linux machine:

```bash
strace ./hello                               # everything hello asks the kernel for
./grab                                       # one forbidden instruction: Segmentation fault
echo still here                              # and the shell carries on
time timeout 3 ./busy                        # user: your program, sys: the kernel
taskset -c 1 ./gaps                          # alone on processor 1
taskset -c 1 ./busy & taskset -c 1 ./gaps    # sharing it with busy (stop busy with: kill %1)
./same 42                                    # and, in a second terminal: ./same 7
./greedy                                     # asks for 10 GB
cat disk/notes.txt                           # the disk disk.sh made
sudo filefrag -v disk/notes.txt              # which block the note is in (ours: 2065)
sudo dd if=/dev/loop0 bs=4096 skip=2065 count=1 status=none | head -1    # use your own loop device and block
ls -l /proc/uptime                           # 0 bytes
cat /proc/uptime                             # and yet
python3 report.py                            # a program that hangs
sudo strace -p $(pgrep -f report.py)         # what it is waiting for (top shows the number too)
```

On the tiny computer from `pc.sh`, never on your own:

```bash
./hello
./busy &
kill -9 $!
echo c > /proc/sysrq-trigger                 # crashes the kernel
```

In the debugger that freezes the tiny computer (gdb, with the small helper `mode` that `film.py` defines): `mode`, `stepi`, `mode`, `continue`.
