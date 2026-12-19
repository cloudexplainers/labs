# How to Fix Python JSONDecodeError: Expecting Value

Video: https://youtu.be/gu3xgXNdFOI  
Written version: https://cloudexplainers.com/how-to-fix-python-jsondecodeerror-expecting-value/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/README.md`](lab/README.md)
- [`lab/steps/get_json.py`](lab/steps/get_json.py)
- [`lab/steps/literal.py`](lab/steps/literal.py)
- [`lab/steps/load_order.py`](lab/steps/load_order.py)
- [`lab/steps/load_order_swap.py`](lab/steps/load_order_swap.py)
- [`lab/steps/load_prices.py`](lab/steps/load_prices.py)
- [`lab/steps/load_prices_sig.py`](lab/steps/load_prices_sig.py)
- [`lab/steps/orders_check.py`](lab/steps/orders_check.py)
- [`lab/steps/orders_empty.py`](lab/steps/orders_empty.py)
- [`lab/steps/orders_final.py`](lab/steps/orders_final.py)
- [`lab/steps/orders_key.py`](lab/steps/orders_key.py)
- [`lab/steps/orders_start.py`](lab/steps/orders_start.py)
- [`lab/steps/orders_status.py`](lab/steps/orders_status.py)
- [`lab/steps/orders_type.py`](lab/steps/orders_type.py)
- [`lab/steps/peek.py`](lab/steps/peek.py)
- [`lab/steps/quiet.py`](lab/steps/quiet.py)
- [`lab/steps/safe_json.py`](lab/steps/safe_json.py)
- [`lab/steps/save_json.py`](lab/steps/save_json.py)
- [`lab/steps/save_str.py`](lab/steps/save_str.py)
- [`lab/steps/twice.py`](lab/steps/twice.py)
- [`lab/steps/twice_once.py`](lab/steps/twice_once.py)
- [`lab/steps/twice_repr.py`](lab/steps/twice_repr.py)
- [`lab/steps/twice_seek.py`](lab/steps/twice_seek.py)

## Commands, in the order the video runs them

### The error

```sh
# dev@laptop:~/orders$
python3 orders.py
python3 orders.py
```

### Cause 1: a web page

```sh
# dev@laptop:~/orders$
python3 orders.py
python3 orders.py
python3 orders.py
API_KEY=lab-key-123 python3 orders.py
```

### Cause 2: an empty reply

```sh
# dev@laptop:~/orders$
python3 orders.py
```

### Cause 3: the file that looks perfect

```sh
PS C:\orders> Get-Content prices.json
PS C:\orders> python load_prices.py
# dev@laptop:~/orders$
cat peek.py
python3 peek.py
python3 load_prices.py
```

### Cause 4: the file that just worked

```sh
# dev@laptop:~/orders$
cat load_prices.py
python3 load_prices.py
cat load_prices.py
python3 load_prices.py
```

### Cause 5: Python text

```sh
# dev@laptop:~/orders$
cat save_order.py
python3 save_order.py
python3 load_order.py
python3 save_order.py && python3 load_order.py
```

### Two shortcuts to avoid

```sh
# dev@laptop:~/orders$
cat quiet.py
python3 quiet.py
```

### Catch them all

```sh
# dev@laptop:~/orders$
cat orders.py
python3 orders.py
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
