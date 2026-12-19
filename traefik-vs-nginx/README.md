# Traefik vs Nginx: Which One Should You Use?

Video: https://youtu.be/xr_nv3OyJEQ  
Written version: https://cloudexplainers.com/traefik-vs-nginx-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/api/Dockerfile`](lab/api/Dockerfile)
- [`lab/api/main.go`](lab/api/main.go)
- [`lab/ask-docker.sh`](lab/ask-docker.sh)
- [`lab/bench-nginx.conf`](lab/bench-nginx.conf)
- [`lab/bench.yml`](lab/bench.yml)
- [`lab/docker-compose.yml`](lab/docker-compose.yml)
- [`lab/https-nginx.yml`](lab/https-nginx.yml)
- [`lab/https-traefik.yml`](lab/https-traefik.yml)
- [`lab/nginx-https.conf`](lab/nginx-https.conf)
- [`lab/nginx-resolve.conf`](lab/nginx-resolve.conf)
- [`lab/nginx.conf`](lab/nginx.conf)
- [`lab/secure.yml`](lab/secure.yml)
- [`lab/static/make.py`](lab/static/make.py)
- [`lab/static/page.html`](lab/static/page.html)
- [`lab/stop-test.py`](lab/stop-test.py)
- [`lab/tls/pebble.json`](lab/tls/pebble.json)
- [`lab/web.yml`](lab/web.yml)
- [`lab/wrk/Dockerfile`](lab/wrk/Dockerfile)

## Commands, in the order the video runs them

### Two front doors

```sh
# dev@server:~/shop$
curl 'localhost:8002/api?[1-4]'
curl 'localhost:8001/api?[1-4]'
```

### How each one learns

```sh
# dev@server:~/shop$
cat nginx.conf
```

### Containers come and go

```sh
# dev@server:~/shop$
docker compose up -d --scale api=3
curl 'localhost:8002/api?[1-6]'
curl 'localhost:8001/api?[1-6]'
docker compose exec nginx nginx -s reload
./stop-test.py 8002 shop-api-2
./stop-test.py 8001 shop-api-2
```

### HTTPS and two traps

```sh
# dev@server:~/shop$
curl -v https://shop.test:8443/api 2>&1 | grep -E 'issuer:|expire date|hello from'
curl -v https://shop.test:9443/api 2>&1 | grep -E 'issuer:|expire date|hello from'
./ask-docker.sh read-only
./ask-docker.sh socket-proxy
curl -s -o /dev/null -w '%{http_code}\n' http://dash.localhost:8002/dashboard/
docker compose -f docker-compose.yml -f web.yml up -d --force-recreate api web
curl localhost:8002/api
curl localhost:8001/api
docker compose logs --no-log-prefix --tail 2 nginx | grep -o 'connect() failed.*upstream,\|upstream: .*3000'
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
