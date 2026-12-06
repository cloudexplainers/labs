# How to Fix Git 'fatal: not a git repository' Errors

Video: https://youtu.be/LwFTDS66k4o  
Written version: https://cloudexplainers.com/how-to-fix-git-fatal-not-a-git-repository-errors/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/shop/Dockerfile`](lab/shop/Dockerfile)
- [`lab/shop/README.md`](lab/shop/README.md)
- [`lab/shop/app.py`](lab/shop/app.py)
- [`lab/shop/static/style.css`](lab/shop/static/style.css)
- [`lab/steps/Dockerfile`](lab/steps/Dockerfile)
- [`lab/steps/app.py`](lab/steps/app.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### The error

```sh
# dev@laptop:~/projects$
git clone /srv/git/shop.git
git status
```

### The quick fix

```sh
# dev@laptop:~/projects$
ls -a
cd shop
# dev@laptop:~/projects/shop$
git status
```

### Where Git looks

```sh
# dev@laptop:~/projects/shop$
cd static
# dev@laptop:~/projects/shop/static$
git status
git rev-parse --show-toplevel
cd ..
```

### Why not git init?

```sh
# dev@laptop:~/projects/shop$
cd ..
# dev@laptop:~/projects$
git init
git status
rm -rf .git
cd shop
# dev@laptop:~/projects/shop$
git log --oneline
```

### No .git folder at all

```sh
# dev@laptop:~/Downloads/shop-main$
git status
pwd
ls -a
# dev@laptop:~/projects/shop$
cp -r ~/Downloads/shop-main/. .
git status
git diff
```

### Inside a Docker build

```sh
# dev@laptop:~/projects/shop$
cat Dockerfile
docker build -t shop . 2>&1 | tail -12
cat .dockerignore
docker build --build-arg COMMIT=$(git rev-parse --short HEAD) -t shop . 2>&1 | tail -2
docker run --rm shop cat version.txt
git log --oneline -1
```

### When .git is right there

```sh
# dev@laptop:~/projects/shop$
git status
ls -a
ls -l .git/HEAD
ls .git/refs/heads
echo 'ref: refs/heads/main' > .git/HEAD
git status
git log --oneline
```

### Stop it coming back

```sh
# dev@laptop:~/projects/shop$
source /usr/lib/git-core/git-sh-prompt
PS1='\u@\h:\w$(__git_ps1 " (%s)")\$ '
dev@laptop:~/projects/shop (main)$ cd ..
# dev@laptop:~/projects$
cd shop
dev@laptop:~/projects/shop (main)$
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
