# How to Fix Docker Image Size Too Large

Video: https://youtu.be/RF_yQTbcKY0  
Written version: https://cloudexplainers.com/how-to-fix-docker-image-size-too-large/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/laptop/Dockerfile`](lab/laptop/Dockerfile)
- [`lab/myapp/app.py`](lab/myapp/app.py)
- [`lab/myapp/dot-env`](lab/myapp/dot-env)
- [`lab/myapp/requirements.txt`](lab/myapp/requirements.txt)
- [`lab/myapp/steps/Dockerfile.v1`](lab/myapp/steps/Dockerfile.v1)
- [`lab/myapp/steps/Dockerfile.v2`](lab/myapp/steps/Dockerfile.v2)
- [`lab/myapp/steps/Dockerfile.v2a`](lab/myapp/steps/Dockerfile.v2a)
- [`lab/myapp/steps/Dockerfile.v3`](lab/myapp/steps/Dockerfile.v3)
- [`lab/myapp/steps/Dockerfile.v4`](lab/myapp/steps/Dockerfile.v4)
- [`lab/myapp/steps/Dockerfile.v5`](lab/myapp/steps/Dockerfile.v5)
- [`lab/myapp/steps/dockerignore`](lab/myapp/steps/dockerignore)

## Commands, in the order the video runs them

### 1.69 GB for 16 lines

```sh
# dev@laptop:~/myapp$
docker images
```

### Where the space goes

```sh
# dev@laptop:~/myapp$
docker history --format "table {{.Size}}\t{{.CreatedBy}}" myapp:v1
docker run --rm myapp:v1 gcc --version
```

### When slim breaks the build

```sh
# dev@laptop:~/myapp$
docker build -t myapp:v2 .
docker build -t myapp:v2 .
docker images myapp
docker history --format "table {{.Size}}\t{{.CreatedBy}}" myapp:v2
```

### Deleting it in a later line

```sh
# dev@laptop:~/myapp$
docker build -t myapp:v3 .
docker images myapp
docker history --format "table {{.Size}}\t{{.CreatedBy}}" myapp:v3
docker run --rm myapp:v3 gcc --version
```

### Clean up in the same line

```sh
# dev@laptop:~/myapp$
docker build -t myapp:v4 .
docker images myapp
```

### Multi-stage: build, then ship

```sh
# dev@laptop:~/myapp$
cat Dockerfile
docker build -t myapp:v5 .
docker images myapp
docker history --format "table {{.Size}}\t{{.CreatedBy}}" myapp:v5
```

### What COPY . . copied

```sh
# dev@laptop:~/myapp$
docker run --rm myapp:v5 ls -a
docker run --rm myapp:v5 cat .env
cat .dockerignore
docker build -t myapp:v6 .
docker images myapp
```

### Still works, 8x smaller

```sh
# dev@laptop:~/myapp$
docker run -d --name app --network appnet -p 8000:8000 --env-file .env myapp:v6
curl localhost:8000
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
