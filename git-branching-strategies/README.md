# Every Git Branching Strategy You Actually Need

Video: https://youtu.be/t2HHbLLIeek  
Written version: https://cloudexplainers.com/every-git-branching-strategy-you-actually-need/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/bin/ci`](lab/bin/ci)
- [`lab/bin/deploy`](lab/bin/deploy)
- [`lab/bin/flag`](lab/bin/flag)
- [`lab/friday.sh`](lab/friday.sh)
- [`lab/lab.env`](lab/lab.env)
- [`lab/server.py`](lab/server.py)
- [`lab/shop/checkout.py`](lab/shop/checkout.py)
- [`lab/shop/page.py`](lab/shop/page.py)
- [`lab/shop/shop.py`](lab/shop/shop.py)
- [`lab/shop/test_shop.py`](lab/shop/test_shop.py)
- [`lab/work/gift-cards.sh`](lab/work/gift-cards.sh)
- [`lab/work/new-checkout-1.sh`](lab/work/new-checkout-1.sh)
- [`lab/work/new-checkout-2.sh`](lab/work/new-checkout-2.sh)

## Commands, in the order the video runs them

### 1/5 Just main

```sh
# dev@laptop:~/main-only$
deploy main
```

### 2/5 GitHub Flow

```sh
# dev@laptop:~/github-flow$
git switch -c fix-coupon
git commit -am "Fix coupon"
git push -u origin fix-coupon
```

### 4/5 Trunk-based

```sh
# dev@laptop:~/trunk$
flag new_checkout on
curl -s localhost:8080/price/SAVE20
flag new_checkout off
```

### The rescue

```sh
# dev@laptop:~/main-only$
git switch -c hotfix v1.0
git cherry-pick main
deploy hotfix
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
