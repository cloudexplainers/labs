# n8n: Full Tutorial for Beginners

Video: https://youtu.be/IWpmnB5L8EU  
Written version: https://cloudexplainers.com/n8n-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/customers/Dockerfile`](lab/customers/Dockerfile)
- [`lab/customers/app.py`](lab/customers/app.py)
- [`lab/docker-compose.yml`](lab/docker-compose.yml)
- [`lab/lab.env`](lab/lab.env)
- [`lab/orders/batch.json`](lab/orders/batch.json)
- [`lab/orders/order.json`](lab/orders/order.json)

## Commands, in the order the video runs them

### Start n8n

```sh
# dev@laptop:~/n8n-lab$
docker compose up -d
cat docker-compose.yml
```

### Your first webhook

```sh
# dev@laptop:~/n8n-lab$
curl -s -X POST localhost:5678/webhook-test/orders -H 'Content-Type: application/json' -d @orders/order.json
```

### Test vs live

```sh
# dev@laptop:~/n8n-lab$
curl -s -X POST localhost:5678/webhook-test/orders -H 'Content-Type: application/json' -d @orders/order.json
```

### Many orders

```sh
# dev@laptop:~/n8n-lab$
curl -s -X POST localhost:5678/webhook/orders -H 'Content-Type: application/json' -d @orders/order.json
curl -s -X POST localhost:5678/webhook/orders -H 'Content-Type: application/json' -d @orders/batch.json
```

### Silent failures

```sh
# dev@laptop:~/n8n-lab$
curl -s -X POST localhost:8000/admin/fail -d '{"times": 99}'
curl -s -X POST localhost:5678/webhook/orders -H 'Content-Type: application/json' -d @orders/order.json
curl -s -X POST localhost:8000/admin/fail -d '{"times": 1}'
curl -s -X POST localhost:5678/webhook/orders -H 'Content-Type: application/json' -d @orders/order.json
docker compose logs customers --no-log-prefix | tail -n 2
curl -s -X POST localhost:8000/admin/fail -d '{"times": 99}'
curl -s -X POST localhost:5678/webhook/orders -H 'Content-Type: application/json' -d @orders/order.json
curl -s localhost:8025/api/v1/messages | jq -r '.messages[].Subject'
```

### Two traps

```sh
# dev@laptop:~/n8n-lab$
curl -s -X POST localhost:8000/admin/fail -d '{"times": 0}'
curl -s -w ' %{http_code}\n' -X POST localhost:5678/webhook/orders -H 'Content-Type: application/json' -d @orders/order.json
curl -s -H 'X-Lab-Key: lab-demo-key' -X POST localhost:5678/webhook/orders -H 'Content-Type: application/json' -d @orders/order.json
docker compose exec n8n ls /home/node/.n8n
docker compose down
docker compose up -d
curl -s -H 'X-Lab-Key: lab-demo-key' -X POST localhost:5678/webhook/orders -H 'Content-Type: application/json' -d @orders/order.json
docker compose down -v
docker compose up -d
curl -s -H 'X-Lab-Key: lab-demo-key' -X POST localhost:5678/webhook/orders -H 'Content-Type: application/json' -d @orders/order.json
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
