import requests


def get_json(url, **kwargs):
    r = requests.get(url, timeout=10, **kwargs)
    r.raise_for_status()
    if not r.content:
        return None
    kind = r.headers.get("content-type", "")
    if "json" not in kind:
        raise ValueError(f"expected JSON, got {kind} from {r.url}")
    try:
        return r.json()
    except requests.exceptions.JSONDecodeError as e:
        raise ValueError(f"broken JSON from {r.url}: {e}") from None
