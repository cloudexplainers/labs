# How Docker Networks Work

Video: https://youtu.be/D4dmXOyATUo  
Written version: https://cloudexplainers.com/how-docker-networks-work/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/app/Dockerfile`](lab/app/Dockerfile)
- [`lab/app/app.py`](lab/app/app.py)
- [`lab/laptop/Dockerfile`](lab/laptop/Dockerfile)
- [`lab/laptop/whoami.py`](lab/laptop/whoami.py)
- [`lab/server/Dockerfile`](lab/server/Dockerfile)

## Commands, in the order the video runs them

### Two containers, one server

```sh
# dev@server:~$
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Status}}'
curl localhost:8080
```

### A network of its own

```sh
# dev@server:~$
ip -br -4 addr
docker exec web ip -br -4 addr
ip -br link show master docker0
docker exec web ip route
```

### The default bridge

```sh
# dev@server:~$
docker network ls
docker exec db hostname -i
docker exec web ping -c 2 172.17.0.2
docker exec web ping -c 2 db
```

### A network you create

```sh
# dev@server:~$
docker network create mynet
docker rm -f web db
docker run -d --name db --network mynet redis:8-alpine
docker run -d --name web --network mynet -p 8080:5000 myapp
docker exec web ping -c 2 db
curl localhost:8080
docker exec web grep nameserver /etc/resolv.conf
ip -br -4 addr
docker exec web hostname -i
docker run --rm myapp ping -c 2 -W 1 172.18.0.3
```

### Going out

```sh
# dev@server:~$
docker exec web wget -qO- 192.168.50.20:8000
sudo iptables -t nat -S POSTROUTING | grep MASQUERADE
```

### Coming in: published ports

```sh
# dev@server:~$
docker port web
# dev@laptop:~$
curl 192.168.50.10:8080
# dev@server:~$
sudo iptables -t nat -S DOCKER | grep DNAT
docker rm -f web
docker run -d --name web --network mynet -p 8080:5000 myapp flask run
docker logs web 2>&1 | grep Running
# dev@laptop:~$
curl 192.168.50.10:8080
# dev@server:~$
docker exec web ss -ltn sport = :5000
docker rm -f web
docker run -d --name web --network mynet -p 8080:5000 myapp flask run --host=0.0.0.0
docker logs web 2>&1 | grep Running
# dev@laptop:~$
curl 192.168.50.10:8080
# dev@server:~$
docker rm -f web
docker run -d --name web --network mynet -p 127.0.0.1:8080:5000 myapp
# dev@laptop:~$
curl 192.168.50.10:8080
# dev@server:~$
curl localhost:8080
```

### host and none

```sh
# dev@server:~$
docker run --rm --network host myapp ip -br -4 addr
docker run -d --name hostweb --network host myapp
# dev@laptop:~$
curl 192.168.50.10:5000
# dev@server:~$
docker run --rm --network none myapp ip -br -4 addr
docker run --rm --network none myapp wget -qO- -T 2 192.168.50.20:8000
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
