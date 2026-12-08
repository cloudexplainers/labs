# Every Docker Command You Actually Need

Video: https://youtu.be/yDm_OOklawM  
Written version: https://cloudexplainers.com/every-docker-command-you-actually-need/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/laptop/Dockerfile`](lab/laptop/Dockerfile)
- [`lab/myapp/Dockerfile`](lab/myapp/Dockerfile)
- [`lab/myapp/app.py`](lab/myapp/app.py)
- [`lab/myapp/compose.yaml`](lab/myapp/compose.yaml)

## Commands, in the order the video runs them

### Get an image: pull, images

```sh
# dev@laptop:~$
docker pull nginx
docker images
```

### Run it: run, ps

```sh
# dev@laptop:~$
docker run -d -p 8080:80 --name web nginx
curl -s localhost:8080 | grep title
docker ps
docker run -d nginx
curl localhost:80
docker ps
docker rm -f goofy_heyrovsky
```

### Look inside: logs, exec

```sh
# dev@laptop:~$
docker logs web
docker exec -it web bash
# root@0d39897e83bf:/#
ls /usr/share/nginx/html
cat /etc/os-release | head -1
exit
```

### Turn it off: stop

```sh
# dev@laptop:~$
docker stop web
docker ps
docker ps -a
```

### Start or delete: start, rm

```sh
# dev@laptop:~$
docker start web
curl -s localhost:8080 | grep title
docker rm web
docker rm -f web
docker ps -a
```

### Your own image: build

```sh
# dev@laptop:~$
cd myapp
# dev@laptop:~/myapp$
ls
cat Dockerfile
docker build -t myapp .
docker images
docker run -d -p 8000:8000 --name app myapp
curl localhost:8000
curl localhost:8000
docker logs app
docker rm -f app
docker run -d -p 8000:8000 --name app myapp
curl localhost:8000
```

### Volumes: -v, volume

```sh
# dev@laptop:~/myapp$
docker rm -f app
docker run -d -p 8000:8000 -v appdata:/data --name app myapp
curl localhost:8000
docker rm -f app
docker run -d -p 8000:8000 -v appdata:/data --name app myapp
curl localhost:8000
docker volume ls
```

### When it won't start: logs, -e

```sh
# dev@laptop:~/myapp$
docker run -d --name db postgres:17
docker ps
docker ps -a
docker logs db
docker rm db
docker run -d --name db -e POSTGRES_PASSWORD=devpass postgres:17
docker ps
```

### Many at once: compose

```sh
# dev@laptop:~/myapp$
docker rm -f app db
cat compose.yaml
docker compose up -d
docker ps
curl localhost:8000
```

### Clean up: system df, prune

```sh
# dev@laptop:~/myapp$
docker compose down
docker system df
docker system prune -a
docker system df
docker volume ls
docker volume prune
docker volume ls
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
