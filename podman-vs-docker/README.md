# Podman vs Docker: Which One Should You Use?

Video: https://youtu.be/iSxMWWYCxRA  
Written version: https://cloudexplainers.com/podman-vs-docker-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/app/Dockerfile`](lab/app/Dockerfile)
- [`lab/app/app.py`](lab/app/app.py)
- [`lab/app/bench.py`](lab/app/bench.py)
- [`lab/app/compose.yaml`](lab/app/compose.yaml)
- [`lab/server/Dockerfile`](lab/server/Dockerfile)

## Commands, in the order the video runs them

### The hidden daemon problem

```sh
# dev@server:~$
docker run --rm -v /tmp/share:/data alpine sh -c 'id -u; touch /data/from-docker'
ls -l /tmp/share/from-docker
```

### Architecture & idle overhead

```sh
# dev@server:~$
ps -eo user,pid,comm | grep -E 'USER|dockerd|containerd|podman' | grep -v grep
sudo awk '/^Pss:/{s+=$2} END{printf "Docker daemons idle RAM (PSS): %.1f MB\n", s/1024}' $(for p in $(pgrep -x 'dockerd|containerd'); do echo /proc/$p/smaps_rollup; done)
pgrep -fa podman || echo '0 background podman daemons (0.0 MB idle)'
# dev@server:~/app$
docker build -q -t myapp .
podman build -q -t myapp .
docker run -d --name d-web -p 8081:8000 myapp
podman run -d --name p-web -p 8082:8000 myapp
curl -s localhost:8081 && curl -s localhost:8082
```

### Rootless security test

```sh
# dev@server:~$
podman run --rm -v /tmp/share:/data alpine sh -c 'id -u; touch /data/from-podman'
ls -l /tmp/share/
# dev@server:~/app$
ps -eo user,comm,args | grep -E 'USER|python3 app.py' | grep -v grep
```

### Daemon outage & speed race

```sh
# dev@server:~/app$
sudo systemctl stop docker docker.socket
docker ps 2>&1 || true
curl -s localhost:8081 || echo 'docker :8081 -> Connection refused'; curl -s localhost:8082
```

### Pods & Kubernetes vs Compose

```sh
# dev@server:~/app$
podman pod create --name app-pod -p 8083:8000
podman run -d --pod app-pod --name web myapp && podman run -d --pod app-pod --name cache docker.io/library/redis:7-alpine
podman pod ps --format 'table {{.Name}} {{.Status}} {{.NumberOfContainers}}'
curl -s localhost:8083
cat compose.yaml
docker compose up -d
docker compose ps && curl -s localhost:8085
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
