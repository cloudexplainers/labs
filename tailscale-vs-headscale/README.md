# Tailscale vs Headscale: Which One Should You Use?

Video: https://youtu.be/2tnk6sAQNRQ  
Written version: https://cloudexplainers.com/tailscale-vs-headscale-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/app/homelab-app.service`](lab/app/homelab-app.service)
- [`lab/app/server.py`](lab/app/server.py)
- [`lab/headscale/config.yaml`](lab/headscale/config.yaml)
- [`lab/headscale/policy.hujson`](lab/headscale/policy.hujson)
- [`lab/nas/nas-ui.service`](lab/nas/nas-ui.service)
- [`lab/nas/server.py`](lab/nas/server.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### 2 · SETUP & LIMITS

```sh
# dev@headscale:~$
headscale version
sudo headscale users create homelab
sudo headscale preauthkeys create --user 1 --reusable --expiration 1h
sudo awk '/Pss:|Rss:/{printf "%s %.1f MB\n", $1, $2/1024}' /proc/$(pgrep -x headscale)/smaps_rollup && sudo ls -lh /var/lib/headscale/db.sqlite
```

### 3 · SAME CLIENT, ONE FLAG

```sh
# dev@homeserver:~$
sudo tailscale up --login-server=https://headscale.lab --authkey=hskey-auth-kr6r3QZ...
# dev@laptop:~$
sudo tailscale up --login-server=https://headscale.lab --authkey=hskey-auth-kr6r3QZ...
tailscale status
curl -s http://homeserver:8080
curl -s http://status.tail.lab:8080
```

### 4 · IF CONTROL GOES DOWN

```sh
# dev@laptop:~$
tailscale status
# dev@headscale:~$
sudo systemctl stop headscale && systemctl is-active headscale || true
# dev@laptop:~$
ping -c 3 -i 0.2 homeserver
# dev@headscale:~$
sudo headscale nodes list 2>&1 || true
sudo systemctl start headscale && systemctl is-active headscale
```

### 5 · THE DERP RELAY TRADE-OFF

```sh
# dev@office-laptop:~$
tailscale ping -c 4 homeserver
```

### 6 · ADMIN, ROUTES & ACLS

```sh
# dev@laptop:~$
curl -s --max-time 2 http://192.168.50.20 || echo 'unreachable (no route)'
# dev@homeserver:~$
sudo tailscale set --advertise-routes=192.168.50.0/24
# dev@headscale:~$
sudo headscale nodes approve-routes -i 1 -r 192.168.50.0/24
# dev@laptop:~$
sudo tailscale set --accept-routes
curl -s http://192.168.50.20
# dev@office-laptop:~$
nc -zv -w 2 homeserver 22 2>&1 || true
# dev@headscale:~$
sudo headscale policy set -f /etc/headscale/policy.hujson
# dev@office-laptop:~$
curl -s http://homeserver:8080
nc -zv -w 2 homeserver 22 2>&1 || echo 'blocked by ACL'
# dev@laptop:~$
nc -zv -w 2 homeserver 22 2>&1 || true
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
