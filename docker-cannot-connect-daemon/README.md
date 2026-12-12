# How to Fix Docker 'Cannot Connect to the Docker Daemon' Errors

Video: https://youtu.be/MnyE19iUA7Y  
Written version: https://cloudexplainers.com/how-to-fix-docker-cannot-connect-to-the-docker-daemon-errors/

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

### The Error

```sh
# dev@server:~$
docker ps
```

### 1 · Stopped Daemon

```sh
# dev@server:~$
systemctl status docker --no-pager
sudo systemctl enable --now docker
systemctl is-active docker
docker ps
```

### Inside the Socket

```sh
# dev@server:~$
ls -l /var/run/docker.sock
curl -s --unix-socket /var/run/docker.sock http://localhost/_ping
```

### 2 · Permission Denied

```sh
# deploy@server:~$
id
ls -l /var/run/docker.sock
docker ps
sudo usermod -aG docker deploy
docker ps
id
id
docker ps
```

### 3 · Broken Config

```sh
# dev@server:~$
sudo systemctl restart docker
docker ps
sudo journalctl -u docker -n 10 --no-pager
python3 -m json.tool /etc/docker/daemon.json
sudo systemctl reset-failed docker docker.socket
sudo systemctl start docker
docker ps
```

### 4 · Wrong Target

```sh
# dev@server:~$
docker ps
env | grep DOCKER
unset DOCKER_HOST && docker ps
docker context ls
docker context use default
docker ps
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
