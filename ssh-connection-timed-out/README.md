# How to Fix SSH 'Connection Timed Out' Errors

Video: https://youtu.be/6F4RJaDEf8M  
Written version: https://cloudexplainers.com/how-to-fix-ssh-connection-timed-out-errors/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### The error

```sh
# dev@laptop:~$
time ssh dev@198.51.100.10
```

### The 3-command check

```sh
# dev@laptop:~$
ssh -vvv -o ConnectTimeout=5 dev@198.51.100.10
ssh -vvv -o ConnectTimeout=5 dev@198.51.100.10
nc -zv -w 3 198.51.100.10 22
time ssh dev@198.51.100.10
nc -zv -w 3 198.51.100.10 22
ip route get 198.51.100.10
```

### Cause 1: a firewall

```sh
# dev@firewall:~$
sudo iptables -S FORWARD
sudo iptables -L FORWARD -v -n | head -1
sudo tcpdump -qnti wan -c 3 port 22
sudo iptables -I FORWARD -p tcp -s 203.0.113.7 -d 198.51.100.10 --dport 22 -j ACCEPT
sudo iptables -S FORWARD
# dev@laptop:~$
time ssh dev@198.51.100.10 hostname
```

### Cause 2: on the server

```sh
# dev@server:~$
sudo tcpdump -qnti eth0 -c 3 port 22
ip route get 203.0.113.7
sudo tcpdump -qnti eth0 -c 2 arp
sudo ip route replace default via 198.51.100.1
ip route get 203.0.113.7
# dev@laptop:~$
time ssh dev@198.51.100.10 hostname
```

### Cause 3: a different port

```sh
# dev@laptop:~$
ssh -o ConnectTimeout=5 dev@198.51.100.10 hostname
nc -zv -w 3 198.51.100.10 22
nc -zv -w 3 198.51.100.10 2222
# dev@server:~$
sudo ss -tlnp | grep sshd
# dev@laptop:~$
ssh -p 2222 dev@198.51.100.10 hostname
cat ~/.ssh/config
ssh myserver hostname
```

### Cause 4: the frozen session

```sh
# dev@router:~$
sysctl net.netfilter.nf_conntrack_tcp_timeout_established
sudo conntrack -L -p tcp --dport 2222 --state ESTABLISHED | awk '{print $3, $4, $5, $6}'
sudo conntrack -L -p tcp --dport 2222 --state ESTABLISHED | awk '{print $3, $4, $5, $6}'
dev@server:~$
# dev@laptop:~$
cat ~/.ssh/config
# dev@router:~$
sudo conntrack -L -p tcp --dport 2222 --state ESTABLISHED | awk '{print $3, $4, $5, $6}'
# dev@server:~$
date
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
