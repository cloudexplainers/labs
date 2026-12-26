# Pi-hole for Your Homelab: Full Tutorial for Beginners

Video: https://youtu.be/vVFq3HhKEFA  
Written version: https://cloudexplainers.com/pi-hole-for-your-homelab-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/actions/allow.json`](lab/actions/allow.json)
- [`lab/actions/dashboard.json`](lab/actions/dashboard.json)
- [`lab/actions/deal-dead.json`](lab/actions/deal-dead.json)
- [`lab/actions/deal-works.json`](lab/actions/deal-works.json)
- [`lab/actions/local-name.json`](lab/actions/local-name.json)
- [`lab/actions/login.json`](lab/actions/login.json)
- [`lab/actions/movies.json`](lab/actions/movies.json)
- [`lab/actions/page-after.json`](lab/actions/page-after.json)
- [`lab/actions/page-before.json`](lab/actions/page-before.json)
- [`lab/actions/router.json`](lab/actions/router.json)
- [`lab/actions/teleporter.json`](lab/actions/teleporter.json)
- [`lab/docker-compose.yml`](lab/docker-compose.yml)
- [`lab/film_here.py`](lab/film_here.py)
- [`lab/in.sh`](lab/in.sh)
- [`lab/internet.py`](lab/internet.py)
- [`lab/nano.sh`](lab/nano.sh)
- [`lab/nano_steps.json`](lab/nano_steps.json)
- [`lab/nano_tui.py`](lab/nano_tui.py)
- [`lab/sites.py`](lab/sites.py)
- [`lab/trust.sh`](lab/trust.sh)
- [`lab/up.sh`](lab/up.sh)
- [`lab/word.py`](lab/word.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Install it

```sh
# you@homelab:~$
docker --version && docker compose version
ip -brief -4 address show eth0
```

### Port 53

```sh
# you@homelab:~/pihole$
docker compose up -d
sudo ss -tulpn | grep ':53 '
sudo mkdir -p /etc/systemd/resolved.conf.d
printf '[Resolve]\nDNSStubListener=no\n' | sudo tee /etc/systemd/resolved.conf.d/no-stub.conf
sudo ln -sf /run/systemd/resolve/resolv.conf /etc/resolv.conf
sudo systemctl restart systemd-resolved
sudo ss -tulpn | grep ':53 ' || echo 'port 53 is free'
docker compose down
docker compose up -d
docker compose ps --format 'table {{.Name}}\t{{.Status}}\t{{.Ports}}'
docker compose logs | grep -i 'number of gravity\|imported'
```

### Test one device

```sh
# you@laptop:~$
nslookup googleads.g.doubleclick.net 192.168.1.50
nslookup wikipedia.org 192.168.1.50
dig +short ads.samsungads.com @192.168.1.50
dig +short smartshare.lgtvsdp.com @192.168.1.50
dig +short scribe.logs.roku.com @192.168.1.50
dig +short device-metrics-us.amazon.com @192.168.1.50
```

### The whole house

```sh
# you@laptop:~$
resolvectl dns eth0
nslookup googleads.g.doubleclick.net
```

### The backup trap

```sh
# you@laptop:~$
resolvectl query --cache=no googleads.g.doubleclick.net
resolvectl status eth0 | grep 'DNS Server'
resolvectl dns eth0
curl -m 10 -sS -o /dev/null https://wikipedia.org
```

### A broken link

```sh
# you@homelab:~$
docker exec pihole pihole allow cj.dotomi.com www.emjcd.com
```

### Ads that get past

```sh
# you@laptop:~$
curl -s -m 15 -o /dev/null -w '%{http_code}\n' https://googleads.g.doubleclick.net/
curl -s -m 15 -o /dev/null -w '%{http_code}\n' --doh-url https://dns.google/dns-query https://googleads.g.doubleclick.net/
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
