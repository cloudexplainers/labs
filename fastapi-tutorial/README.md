# FastAPI: Full Tutorial for Beginners

Video: https://youtu.be/t-prCXQGxGk  
Written version: https://cloudexplainers.com/fastapi-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/steps/1_main.py`](lab/steps/1_main.py)
- [`lab/steps/2_main.py`](lab/steps/2_main.py)
- [`lab/steps/3_main.py`](lab/steps/3_main.py)
- [`lab/steps/4_main.py`](lab/steps/4_main.py)
- [`lab/steps/5_main.py`](lab/steps/5_main.py)
- [`lab/steps/6_main.py`](lab/steps/6_main.py)
- [`lab/steps/7_main.py`](lab/steps/7_main.py)
- [`lab/steps/8_main.py`](lab/steps/8_main.py)
- [`lab/steps/8b_main.py`](lab/steps/8b_main.py)
- [`lab/steps/9_main.py`](lab/steps/9_main.py)
- [`lab/steps/9_oops_main.py`](lab/steps/9_oops_main.py)
- [`lab/steps/test_main.py`](lab/steps/test_main.py)
- [`lab/two-requests.sh`](lab/two-requests.sh)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Your first API

```sh
$ cat main.py
$ uvicorn main:app --reload
$ curl -i localhost:8000/
$ python3 -m venv .venv
$ source .venv/bin/activate
$ pip install "fastapi[standard]" pytest
$ uvicorn main:app --reload
$ curl -i localhost:8000/
```

### Path parameters and errors

```sh
$ curl -i localhost:8000/items/1
$ curl -i localhost:8000/items/abc
$ curl -i localhost:8000/items/99
$ curl -i localhost:8000/items/99
```

### Send data with Pydantic

```sh
$ curl -i localhost:8000/items --json '{"name": "Monitor", "price": 189, "quantity": 5, "cost": 120}'
$ curl -i localhost:8000/items --json '{"name": "Monitor", "price": "cheap", "cost": 120}'
```

### Filter, and stop the leak

```sh
$ curl -i localhost:8000/items
$ curl -i "localhost:8000/items?max_price=30"
$ curl -i "localhost:8000/items?max_price=30"
```

### The async trap

```sh
$ cat two-requests.sh
$ ./two-requests.sh localhost:8000/items/1/supplier
$ ./two-requests.sh localhost:8000/items/1/supplier
$ ./two-requests.sh localhost:8000/items/1/supplier
```

### Depends and tests

```sh
$ curl -i localhost:8000/items/99/supplier
$ curl -i localhost:8000/items/99/supplier
$ curl -i -X PUT localhost:8000/items/1 --json '{"name": "Keyboard", "price": 44.99, "quantity": 12, "cost": 31}'
$ curl -i -X DELETE localhost:8000/items/2
$ curl -i localhost:8000/items/2
$ pytest -q
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
