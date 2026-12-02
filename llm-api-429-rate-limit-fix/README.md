# How to Fix LLM API Rate Limit Errors (429)

Video: https://youtu.be/DAWItgPjWas  
Written version: https://cloudexplainers.com/how-to-fix-llm-api-rate-limit-errors-429/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/app/ask`](lab/app/ask)
- [`lab/app/batch.py`](lab/app/batch.py)
- [`lab/app/gemini.env`](lab/app/gemini.env)
- [`lab/app/openrouter.env`](lab/app/openrouter.env)
- [`lab/app/paced.py`](lab/app/paced.py)
- [`lab/app/practice.env`](lab/app/practice.env)
- [`lab/app/practice_api.py`](lab/app/practice_api.py)
- [`lab/app/retry.py`](lab/app/retry.py)
- [`lab/app/sdk.py`](lab/app/sdk.py)
- [`lab/app/send.py`](lab/app/send.py)
- [`lab/app/tickets.txt`](lab/app/tickets.txt)
- [`lab/app/workers.py`](lab/app/workers.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### It worked a minute ago

```sh
# dev@laptop:~/app$
python send.py
```

### The quick fix

```sh
# dev@laptop:~/app$
python retry.py
```

### Find the wait time

```sh
# dev@laptop:~/app$
source practice.env
python send.py
./ask
cat headers.txt
jq -r .error.message body.json
source gemini.env
./ask
grep -ci retry-after headers.txt
jq -c '.[0].error.details[] | select(.retryDelay)' body.json
```

### One retry, any provider

```sh
# dev@laptop:~/app$
python retry.py
python workers.py same
sed -n '/wait = min/,/time.sleep/p' workers.py
python workers.py jitter
cat sdk.py
python sdk.py
curl -s localhost:8080/
```

### Send fewer requests

```sh
# dev@laptop:~/app$
sed -n '/^prompt = /,/^prompt += /p' batch.py
python batch.py
```

### When waiting won't help

```sh
# dev@laptop:~/app$
./ask
jq -r .error.message body.json
grep -i -E 'x-ratelimit|retry-after' headers.txt
python retry.py
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
