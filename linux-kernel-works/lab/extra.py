"""A few more captures typed into the same shell as type.py: the note read back by block number (disk.sh first), what top reads, and the crash and freeze on the small computer. python3 extra.py"""
import json, re, subprocess, time, sys
sys.argv = ["x"]
src = open(__file__.replace("extra.py", "type.py")).read().split("if sh(\"id -u you\")")[0]; exec(src.replace("__file__", repr(__file__)))
y = Shell()
y.run("disk_note", "cat disk/notes.txt")
y.run("disk_where", "sudo filefrag -v disk/notes.txt")
blk = int(re.search(r"0:\s+0\.\.\s+0:\s+(\d+)", D["disk_where"]["out"]).group(1)); dev = sh("df --output=source /home/you/disk | tail -1")
y.run("disk_block", f"sudo dd if={dev} bs=4096 skip={blk} count=1 status=none | head -1", note="reads that block straight from the disk, with no file name")
y.run("top_reads", "strace -e trace=openat top -bn1 2>&1 | grep -o '\"/proc/[a-z]*\"' | sort -u | head", note="the files top opens")
y.run("grab_strace", "strace ./grab 2>&1 | tail -2")
OUT.write_text(json.dumps(D, indent=1, ensure_ascii=False) + "\n")
for k in ("disk_where", "disk_block", "top_reads", "grab_strace"): print(k, D[k])
