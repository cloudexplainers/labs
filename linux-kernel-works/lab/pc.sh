#!/usr/bin/env bash
# The small computer that gets frozen and crashed: Ubuntu's own kernel (7.0), one shell, and our programs. Nothing else is on it.
# Needs qemu-system-x86, busybox-static, socat, and the unpacked linux-image .deb in $VM/x.
set -euo pipefail
VM=${VM:-/tmp/lab/vm}; HERE=$(cd "$(dirname "$0")" && pwd); R=$VM/root; rm -rf "$R"; mkdir -p "$R"/{bin,dev,proc,sys,root}
cp "$(which busybox)" "$R/bin/"; for a in sh ls cat ps kill stty setsid mount echo sleep grep head uname cttyhack; do ln -sf busybox "$R/bin/$a"; done
# hello sits at its own address, so the debugger's stop can't catch another program
gcc -O1 -static -Wl,-Ttext-segment=0x10000000 -w "$HERE/hello.c" -o "$R/root/hello"; gcc -O1 -static "$HERE/clock.c" -o "$R/root/clock"; gcc -O1 -static "$HERE/busy.c" -o "$R/root/busy"
mknod "$R/dev/console" c 5 1; mknod "$R/dev/null" c 1 3
cat > "$R/init" <<'I'
#!/bin/sh
export PATH=/bin HOME=/root PS1='pc:~# ' TERM=xterm-256color
mount -t proc proc /proc; mount -t sysfs sys /sys; mount -t devtmpfs dev /dev
echo 1 > /proc/sys/kernel/sysrq
cd /root
SHELLTTY=$(cat /proc/cmdline | grep -o 'shell=[a-zA-Z0-9]*'); SHELLTTY=${SHELLTTY#shell=}
grep -q clock=1 /proc/cmdline && setsid sh -c 'exec ./clock >/dev/ttyS0 2>&1 </dev/ttyS0' &
sleep 1
while true; do setsid sh -c "stty rows 14 cols 74 </dev/$SHELLTTY; exec sh -i </dev/$SHELLTTY >/dev/$SHELLTTY 2>&1"; done
I
chmod +x "$R/init"; (cd "$R" && find . | cpio -o -H newc 2>/dev/null | gzip) > "$VM/pc.gz"; ls -la "$VM/pc.gz"
