# Tailscale vs WireGuard: Which One Should You Use?

Video: https://youtu.be/-rmZBDq6_0c  
Written version: https://cloudexplainers.com/tailscale-vs-wireguard-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/actions/router.json`](lab/actions/router.json)
- [`lab/film_browser.py`](lab/film_browser.py)
- [`lab/film_here.py`](lab/film_here.py)
- [`lab/headscale.yaml`](lab/headscale.yaml)
- [`lab/in.sh`](lab/in.sh)
- [`lab/net.sh`](lab/net.sh)
- [`lab/photos/index.html`](lab/photos/index.html)
- [`lab/photos/make.py`](lab/photos/make.py)
- [`lab/photos/server.py`](lab/photos/server.py)
- [`lab/photos/whatismyip.py`](lab/photos/whatismyip.py)
- [`lab/units/headscale.service`](lab/units/headscale.service)
- [`lab/units/photos.service`](lab/units/photos.service)
- [`lab/units/whatismyip.service`](lab/units/whatismyip.service)
- [`lab/up.sh`](lab/up.sh)
- [`lab/wireguard/homeserver.conf`](lab/wireguard/homeserver.conf)
- [`lab/wireguard/laptop.conf`](lab/wireguard/laptop.conf)
- [`lab/wireguard/via-vps.conf`](lab/wireguard/via-vps.conf)
- [`lab/wireguard/vps.conf`](lab/wireguard/vps.conf)

Build and use it (Docker):

```sh
cd lab
bash up.sh          # builds the whole small internet: routers, cafe, hotel, house, sign-in server
docker exec -it -u you -w /home/you ce-p262-laptop bash          # or homeserver, phone
bash net.sh forward on          # the router's port rule; also: house own|shared, laptop cafe|hotel
bash up.sh down          # removes it all
```

## Commands, in the order the video runs them

The private keys, addresses and names below belong to the lab. `lab/wireguard/` has the WireGuard files with your own keys left to fill in. The lab signs Tailscale in to Headscale, an open-source stand-in for its sign-in server; on the real service, leave out `--login-server`. The link that `tailscale up` prints is approved on the lab's server with `headscale auth register --auth-id <the id in the link> --user you`.

### Locked out

```sh
# you@laptop:~$
curl -m 5 http://192.168.1.20 -sS
curl -m 5 -sS http://203.0.113.10
```

### Dig it yourself

```sh
# you@homeserver:~$
sudo apt install -y wireguard
wg genkey | tee private.key | wg pubkey > public.key
cat public.key
# you@laptop:~$
sudo apt install -y wireguard
wg genkey | tee private.key | wg pubkey > public.key
cat public.key
# you@homeserver:~$
sudo cat /etc/wireguard/wg0.conf
# you@laptop:~$
sudo cat /etc/wireguard/wg0.conf
# you@homeserver:~$
sudo systemctl enable --now wg-quick@wg0
# you@laptop:~$
sudo wg-quick up wg0
ping -c 3 -W 1 192.168.1.20
sudo wg show
ping -c 3 192.168.1.20
curl -m 5 -s http://192.168.1.20 | grep -o "<title>.*</title>"
sudo wg show
# you@phone:~$
sudo apt install -y wireguard >/dev/null 2>&1; wg genkey | tee private.key | wg pubkey > public.key
sudo cat /etc/wireguard/wg0.conf
sudo wg-quick up wg0
# you@homeserver:~$
sudo tail -4 /etc/wireguard/wg0.conf
sudo systemctl restart wg-quick@wg0
# you@phone:~$
ping -c 3 192.168.1.20
```

### Let it dig

```sh
# you@homeserver:~$
curl -fsSL https://tailscale.com/install.sh | sh
# you@laptop:~$
curl -fsSL https://tailscale.com/install.sh | sh
# you@homeserver:~$
sudo tailscale up --login-server=https://control.test
# you@laptop:~$
sudo tailscale up --login-server=https://control.test
tailscale status
tailscale ping homeserver
curl -s http://homeserver | grep -o "<title>.*</title>"
tailscale status
# you@homeserver:~$
grep -ao 'github.com/tailscale/wireguard-go@[v0-9a-z.-]*' /usr/sbin/tailscaled | head -1
```

### The second wall

```sh
# you@laptop:~$
sudo wg-quick up wg0
ping -c 3 -W 1 192.168.1.20
sudo wg show
# root@router:~#
ubus call network.interface.wan status | jsonfilter -e '@["ipv4-address"][0].address'
# you@homeserver:~$
curl -s http://ip.test
# you@laptop:~$
tailscale ping homeserver
curl -s http://homeserver | grep -o "<title>.*</title>"
ping -c 3 192.168.1.20
curl -m 5 -s http://192.168.1.20 | grep -o "<title>.*</title>"
```

### Solid concrete

```sh
# you@laptop:~$
curl -s http://ip.test
ping -c 3 -W 1 192.168.1.20
tailscale ping -c 3 homeserver
curl -s http://homeserver | grep -o "<title>.*</title>"
```

### The catch

```sh
# root@control:~#
systemctl stop headscale; systemctl is-active headscale
# you@laptop:~$
ping -c 3 homeserver
curl -s http://homeserver | grep -o "<title>.*</title>"
sudo systemctl restart tailscaled
tailscale status
ping -c 3 -W 1 100.64.0.1
```

### How fast?

```sh
iperf3 -c <address> -t 5 -O 1 -J  # 4 rounds, in turn: no tunnel, WireGuard, Tailscale
iperf3 -c <address> -t 8 -O 1 -J  # 3 rounds, in turn: no tunnel, WireGuard, Tailscale
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
