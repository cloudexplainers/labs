# Docker Containers vs Virtual Machines: What's the Difference?

Video: https://youtu.be/y7vn9d9DRgA  
Written version: https://cloudexplainers.com/docker-containers-vs-virtual-machines-what-s-the-difference/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Commands, in the order the video runs them

### Start-up: a boot, or a process

```sh
# dev@server:~$
time (docker run -d --name web -p 8080:80 nginx; until curl -s -m 1 -o /dev/null localhost:8080; do sleep 0.1; done)
curl -sI localhost:8080 | head -1
time (virsh start web-vm; until curl -s -m 1 -o /dev/null web-vm; do sleep 0.1; done)
ssh web-vm systemd-analyze | head -1
```

### The kernel test

```sh
# dev@server:~$
grep PRETTY /etc/os-release
uname -r
ls /boot
docker run --rm ubuntu:20.04 grep PRETTY /etc/os-release
docker run --rm ubuntu:20.04 uname -r
docker run --rm ubuntu:20.04 ls -A /boot | wc -l
virsh start alpine-vm
virsh console alpine-vm
docker run --rm mcr.microsoft.com/windows/nanoserver:ltsc2022
```

### What your server sees

```sh
# dev@server:~$
docker run --rm alpine:3.24 ps
ps -e --no-headers | wc -l
pgrep -a nginx
ssh web-vm pgrep -a nginx
ps -o pid,rss,comm -C qemu-system-x86_64
docker stats --no-stream --format '{{.Name}}: {{.MemUsage}}' web
docker stats --no-stream --format '{{.Name}}: {{.MemUsage}}' app1 app2 app3
```

### Which one, and when

```sh
# you@mac:~$
uname -sr
docker run --rm alpine:3.24 uname -r
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
