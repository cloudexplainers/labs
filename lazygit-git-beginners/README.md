# Lazygit for Git Beginners in 5 Minutes

Video: https://youtu.be/w89SFfAOaU4  
Written version: https://cloudexplainers.com/lazygit-for-git-beginners-in-5-minutes/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/setup_repo.sh`](lab/setup_repo.sh)
- [`lab/tui.py`](lab/tui.py)
- [`lab/v1/README.md`](lab/v1/README.md)
- [`lab/v1/cart.py`](lab/v1/cart.py)
- [`lab/v2/README.md`](lab/v2/README.md)
- [`lab/v2/cart.py`](lab/v2/cart.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Git on one screen

```sh
# dev@laptop:~/shop$
git status
```

### Install and open

```sh
# dev@laptop:~/shop$
sudo apt install -y lazygit
lazygit
```

### Push, then every key

```sh
# dev@laptop:~/shop$
git log --oneline
git status --short
git diff
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
