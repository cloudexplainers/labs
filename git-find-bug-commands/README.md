# Every Git Command That Helps You Find a Bug

Video: https://youtu.be/BTJBGZCA7CA  
Written version: https://cloudexplainers.com/every-git-command-that-helps-you-find-a-bug/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/check.sh`](lab/check.sh)
- [`lab/history.py`](lab/history.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Free shipping, then 4.99

```sh
# dev@laptop:~/shop$
python3 checkout.py 50.00
```

### When did it break? git log, git bisect

```sh
# dev@laptop:~/shop$
git log --oneline v1.4..main
git log --oneline v1.4..main | wc -l
git diff --stat v1.4 main | tail -1
git bisect start
git bisect bad
git bisect good v1.4
~/check.sh
git bisect bad
git bisect run ~/check.sh
```

### What changed? git show

```sh
# dev@laptop:~/shop$
git show 66800b8
```

### Who changed the line? git blame, git log -L

```sh
# dev@laptop:~/shop$
git bisect reset
git blame -L 7,11 --date=short shop/pricing.py
git blame -L 7,11 --date=short shop/pricing.py
git log -L 9,9:shop/pricing.py --oneline
```

### Why the tests missed it: git log -S, git grep

```sh
# dev@laptop:~/shop$
python3 -m unittest
git show v1.4:tests/test_pricing.py
python3 -m unittest
git log -S test_free_shipping_at_exactly_50 --oneline
git show dee9f92
git grep -n FREE_SHIPPING_MIN
```

### Fix it, then a slip

```sh
# dev@laptop:~/shop$
git diff
python3 -m unittest
git commit -am "Ship free at exactly 50.00 again"
git commit -am "Ship free at exactly 50.00 again"
git status --short
git reset --hard HEAD~1
git reset --hard HEAD~1
python3 checkout.py 50.00
```

### Get it back: git reflog

```sh
# dev@laptop:~/shop$
git log --oneline -2
git reflog -2
git reset --hard HEAD@{1}
python3 checkout.py 50.00
git log --oneline -3
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
