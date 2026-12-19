# Python JSONDecodeError: Expecting Value, five ways

The scripts from the video, one file per version, run with Python 3.14.11 and requests 2.34.2.

- `steps/orders_start.py`: the script that crashes; `orders_check.py` adds the one-line check; `orders_status.py`, `orders_type.py`, `orders_key.py` and `orders_empty.py` are the fixes for a web page or an empty answer instead of JSON.
- `steps/load_prices.py`, `peek.py`, `load_prices_sig.py`: a file with a byte order mark (BOM), and `encoding="utf-8-sig"`.
- `steps/twice.py`, `twice_repr.py`, `twice_seek.py`, `twice_once.py`: a file that was already read.
- `steps/save_str.py`, `load_order.py`, `load_order_swap.py`, `save_json.py`, `literal.py`: text written with `str()` instead of `json.dumps()`.
- `steps/get_json.py`, `safe_json.py`: the two helpers with every check in one place.

`api.example.com` is a placeholder: put your own API's address there. To make a `prices.json` with a byte order mark, run this in Windows PowerShell 5.1:

```powershell
@{tea=2.5; coffee=3.1} | ConvertTo-Json | Out-File -Encoding utf8 prices.json
```
