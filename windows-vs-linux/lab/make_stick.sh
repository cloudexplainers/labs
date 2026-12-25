#!/usr/bin/env bash
# Windows 11's ISO as a bootable USB stick (runs on os-lab): one FAT32 partition, the ISO's own files, and install.wim split
# into parts because FAT32 stops at 4 GB. Mint's ISO needs no such step: it is a stick image already.
#   bash make_stick.sh win11.iso win-usb.img [extra files for the root of the stick...]
set -euo pipefail
ISO=$1 IMG=$2; shift 2
rm -f "$IMG"; truncate -s 12G "$IMG"
printf 'label: gpt\ntype=EBD0A0A2-B9E5-4433-87C0-68B6B72699C7\n' | sfdisk -q "$IMG"
L=$(sudo losetup -Pf --show "$IMG"); M=$(mktemp -d) S=$(mktemp -d)
trap 'sudo umount -q $M $S || true; sudo losetup -d $L; rmdir $M $S' EXIT
sudo mkfs.vfat -F32 -n WIN11 "${L}p1" >/dev/null
sudo mount -o "uid=$(id -u)" "${L}p1" "$M"; sudo mount -o ro,loop "$ISO" "$S"
rsync -a --no-perms --no-owner --no-group --exclude sources/install.wim "$S/" "$M/"
[ ! -f "$S/sources/install.wim" ] || wimlib-imagex split "$S/sources/install.wim" "$M/sources/install.swm" 3800 | tail -1
[ $# = 0 ] || cp "$@" "$M/"
wimlib-imagex info "$S"/sources/install.* | grep -E '^(Index|Name|Build|Service Pack Build)' ; du -sh "$M"
