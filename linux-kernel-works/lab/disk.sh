#!/usr/bin/env bash
# A small disk of its own with one note on it, so the note can be read back by block number.
set -e; I=/tmp/lab/disk.img; umount /home/you/disk 2>/dev/null || true; rm -f $I; truncate -s 64M $I; mkfs.ext4 -q -b 4096 $I; mkdir -p /home/you/disk; L=$(losetup -f --show $I); mount $L /home/you/disk; echo "buy milk" > /home/you/disk/notes.txt; sync; chown -R you /home/you/disk; echo $L
