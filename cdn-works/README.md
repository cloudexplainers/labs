# How a CDN Works

Video: https://youtu.be/LPgn4lXPr_I  
Written version: https://cloudexplainers.com/how-a-cdn-works/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/edge_base.conf`](lab/edge_base.conf)
- [`lab/edge_lock.conf`](lab/edge_lock.conf)
- [`lab/origin_app.py`](lab/origin_app.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### How a CDN Routes You

```sh
dig +short origin.shop.test
dig +short cdn.shop.test
```

### Cache MISS vs HIT

```sh
curl -s -o /dev/null -w 'connect: %{time_connect}s  ttfb: %{time_starttransfer}s  total: %{time_total}s  size: %{size_download}B\n' http://origin.shop.test:8080/hero.png
curl -sD - -o /dev/null -w 'total: %{time_total}s\n' http://cdn.shop.test/hero.png | grep -iE '^(HTTP/|X-Served-By:|X-Cache-Status:|Cache-Control:|ETag:|total:)'
curl -s http://origin.shop.test:8080/stats
curl -sD - -o /dev/null -w 'total: %{time_total}s\n' http://cdn.shop.test/hero.png | grep -iE '^(HTTP/|X-Served-By:|X-Cache-Status:|Cache-Control:|ETag:|total:)'
seq 50 | xargs -P 10 -I{} curl -sI http://cdn.shop.test/hero.png | grep -i X-Cache-Status | sort | uniq -c
curl -s http://origin.shop.test:8080/stats
```

### How the Edge Decides

```sh
curl -sD - -H 'X-User: maya' http://cdn.shop.test/account | grep -iE '^(HTTP/|X-Cache-Status:|Cache-Control:|\{)'
curl -sD - -H 'X-User: devon' http://cdn.shop.test/account | grep -iE '^(HTTP/|X-Cache-Status:|Cache-Control:|\{)'
```

### Stale Caches & Invalidation

```sh
curl -sD - http://cdn.shop.test/sale.json | grep -iE '^(HTTP/|X-Cache-Status:|Cache-Control:|ETag:|\{)'
curl -sD - http://cdn.shop.test/sale.json | grep -iE '^(HTTP/|X-Cache-Status:|Cache-Control:|\{)'
curl -s http://origin.shop.test:8080/sale.json
```

### Three Ways to Update

```sh
curl -sD - http://cdn.shop.test/sale.json | grep -iE '^(HTTP/|X-Cache-Status:|ETag:|\{)'
curl -sD - http://cdn.shop.test/sale.json | grep -iE '^(HTTP/|X-Cache-Status:|ETag:|\{)'
(off screen, on edge-lon-01) purge cached /sale.json and reload
curl -sD - http://cdn.shop.test/sale.json | grep -iE '^(HTTP/|X-Cache-Status:|\{)'
curl -sD - -o /dev/null http://cdn.shop.test/app.a8f3c1.js | grep -iE '^(HTTP/|X-Cache-Status:|Cache-Control:|ETag:)'
curl -sD - -o /dev/null http://cdn.shop.test/app.a8f3c1.js | grep -iE '^(HTTP/|X-Cache-Status:|Cache-Control:|ETag:)'
```

### Protecting Origin

```sh
seq 10 | xargs -P 10 -I{} curl -sI http://cdn.shop.test/slow-report | grep -i X-Cache-Status | sort | uniq -c
curl -s http://origin.shop.test:8080/stats
seq 10 | xargs -P 10 -I{} curl -sI http://cdn.shop.test/slow-report | grep -i X-Cache-Status | sort | uniq -c
curl -s http://origin.shop.test:8080/stats
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
