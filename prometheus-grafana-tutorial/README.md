# Prometheus and Grafana: Full Tutorial for Beginners

Video: https://youtu.be/Fu6WhNQ1JVs  
Written version: https://cloudexplainers.com/prometheus-and-grafana-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/server/Dockerfile`](lab/server/Dockerfile)
- [`lab/steps/alertmanager.yml`](lab/steps/alertmanager.yml)
- [`lab/steps/alerts.yml`](lab/steps/alerts.yml)
- [`lab/steps/app/Dockerfile`](lab/steps/app/Dockerfile)
- [`lab/steps/app/app-metrics.py`](lab/steps/app/app-metrics.py)
- [`lab/steps/app/app.py`](lab/steps/app/app.py)
- [`lab/steps/app/requirements-metrics.txt`](lab/steps/app/requirements-metrics.txt)
- [`lab/steps/app/requirements.txt`](lab/steps/app/requirements.txt)
- [`lab/steps/app/traffic.py`](lab/steps/app/traffic.py)
- [`lab/steps/compose-1.yaml`](lab/steps/compose-1.yaml)
- [`lab/steps/compose-2.yaml`](lab/steps/compose-2.yaml)
- [`lab/steps/compose-3.yaml`](lab/steps/compose-3.yaml)
- [`lab/steps/compose-3a.yaml`](lab/steps/compose-3a.yaml)
- [`lab/steps/compose-4.yaml`](lab/steps/compose-4.yaml)
- [`lab/steps/notify/Dockerfile`](lab/steps/notify/Dockerfile)
- [`lab/steps/notify/notify.py`](lab/steps/notify/notify.py)
- [`lab/steps/prometheus-1.yml`](lab/steps/prometheus-1.yml)
- [`lab/steps/prometheus-2.yml`](lab/steps/prometheus-2.yml)
- [`lab/steps/prometheus-3.yml`](lab/steps/prometheus-3.yml)
- [`lab/steps/prometheus-4.yml`](lab/steps/prometheus-4.yml)

## Commands, in the order the video runs them

### Your app stops: who tells you?

```sh
# dev@server:~/monitoring$
date +%T; docker compose stop app
curl localhost:8000
docker compose logs notify
```

### Your app, before monitoring

```sh
# dev@server:~/monitoring$
ls
cat compose.yaml
curl localhost:8000
curl 'localhost:8000/search?q=42'
```

### Step 1: a /metrics page

```sh
# dev@server:~/monitoring$
docker compose up -d --build
curl -s localhost:8000/metrics | grep http_requests_total
curl -s localhost:8000/metrics | grep http_requests_total
```

### Step 2: Prometheus

```sh
# dev@server:~/monitoring$
docker compose up -d
```

### Step 3: ask with PromQL

```sh
# dev@server:~/monitoring$
alias q='docker compose exec prometheus promtool query instant http://localhost:9090'
q up
q http_requests_total
q 'rate(http_requests_total[1m])'
q 'sum by (status) (rate(http_requests_total[1m]))'
q 'http_requests_total{path="/"}'
q 'rate(http_requests_total{path="/"}[1m])'
docker compose restart app
q 'http_requests_total{path="/"}'
q 'rate(http_requests_total{path="/"}[1m])'
```

### Step 4: your server's numbers

```sh
# dev@server:~/monitoring$
docker compose up -d
docker compose restart prometheus
q 'count(node_cpu_seconds_total{mode="idle"})'
q node_memory_MemAvailable_bytes
q '100 * (1 - avg(rate(node_cpu_seconds_total{mode="idle"}[1m])))'
```

### Step 5: Grafana

```sh
# dev@server:~/monitoring$
docker compose up -d
```

### Step 6: an alert

```sh
# dev@server:~/monitoring$
docker compose up -d --build
docker compose exec prometheus promtool check rules /etc/prometheus/alerts.yml
date +%T; docker compose start app
docker compose logs notify
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
