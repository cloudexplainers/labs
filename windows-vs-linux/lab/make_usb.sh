#!/bin/bash
# Test L: two USB sticks, one exFAT and one NTFS, each with a photo, a Word file and a song. Runs on os-lab.
set -e
S=/lab/share; mkdir -p /lab/usb /tmp/m
[ -f $S/photo.jpg ] || ffmpeg -y -loglevel error -ss 5 -i $S/holiday.mp4 -frames:v 1 -q:v 2 $S/photo.jpg
[ -f $S/song.mp3 ] || ffmpeg -y -loglevel error -f lavfi -i "sine=262:d=20" -f lavfi -i "sine=330:d=20" -f lavfi -i "sine=392:d=20" -filter_complex "amix=3,tremolo=f=2:d=0.6,afade=out:st=17:d=3" -metadata title="Test song" -metadata artist="Lab" -b:a 192k $S/song.mp3
for fs in exfat ntfs; do
  f=/lab/usb/$fs.img; rm -f $f; truncate -s 2G $f
  printf 'label: dos\n2048,,7\n' | sfdisk -q $f
  l=$(sudo losetup -fP --show $f)
  if [ $fs = exfat ]; then sudo mkfs.exfat -L "MY STICK" ${l}p1 >/dev/null; else sudo mkfs.ntfs -Q -L "MY STICK" ${l}p1 >/dev/null; fi
  sudo mount ${l}p1 /tmp/m; sudo cp $S/photo.jpg $S/letter.docx $S/song.mp3 /tmp/m/; sync; ls -la /tmp/m; sudo umount /tmp/m; sudo losetup -d $l; echo $fs ready
done
