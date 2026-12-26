# The 7 Types of API You Actually Need

Video: https://youtu.be/TjVOwMrni1k  
Written version: https://cloudexplainers.com/the-7-types-of-api-you-actually-need/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/ask.xml`](lab/ask.xml)
- [`lab/data.py`](lab/data.py)
- [`lab/down.sh`](lab/down.sh)
- [`lab/facts.py`](lab/facts.py)
- [`lab/film.py`](lab/film.py)
- [`lab/kitchen.proto`](lab/kitchen.proto)
- [`lab/kitchen.py`](lab/kitchen.py)
- [`lab/measure.py`](lab/measure.py)
- [`lab/order.py`](lab/order.py)
- [`lab/pages/app.html`](lab/pages/app.html)
- [`lab/pages/lines.html`](lab/pages/lines.html)
- [`lab/pages/track.html`](lab/pages/track.html)
- [`lab/pay.py`](lab/pay.py)
- [`lab/shop.py`](lab/shop.py)
- [`lab/size.py`](lab/size.py)
- [`lab/stream.py`](lab/stream.py)
- [`lab/tap.py`](lab/tap.py)
- [`lab/up.sh`](lab/up.sh)

## Commands, in the order the video runs them

### REST

```sh
# you@laptop:~/pizza$
# localhost = this same machine
curl -i -X POST localhost:8000/orders \
  --json '{"pizza": 3}'
curl -i localhost:8000/pizzas/99
```

### GraphQL

```sh
# you@laptop:~/pizza$
curl -i localhost:8000/graphql --json '{"query":
  "{ user(id: 7) { firstName favorites { nam } } }"}'
```

### SOAP

```sh
# you@laptop:~/pizza$
cat ask.xml
curl -s https://ec.europa.eu/.../checkVatTestService -H 'Content-Type: text/xml' -d @ask.xml | xmllint --format -
```

### Webhooks

```sh
# you@laptop:~/pizza$
curl localhost:8000/webhooks/payment -d '{"order": 99}'
curl localhost:8000/orders/99
python3 pay.py 41 0
curl localhost:8000/log
```

### gRPC

```sh
# you@laptop:~/pizza$
grep -A5 'message Order' kitchen.proto
grep Cook order.py
python3 order.py
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
