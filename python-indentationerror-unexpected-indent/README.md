# How to Fix Python 'IndentationError: unexpected indent'

Video: https://youtu.be/3tn8jgug-z4  
Written version: https://cloudexplainers.com/how-to-fix-python-indentationerror-unexpected-indent/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/repl.py`](lab/repl.py)
- [`lab/steps/comment.py`](lab/steps/comment.py)
- [`lab/steps/comment2.py`](lab/steps/comment2.py)
- [`lab/steps/delivery.py`](lab/steps/delivery.py)
- [`lab/steps/paren.py`](lab/steps/paren.py)
- [`lab/steps/paste.py`](lab/steps/paste.py)
- [`lab/steps/space.py`](lab/steps/space.py)
- [`lab/steps/split.py`](lab/steps/split.py)
- [`lab/steps/tax.py`](lab/steps/tax.py)
- [`lab/steps/v0.py`](lab/steps/v0.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### The error, before and after

```sh
# dev@laptop:~/receipt$
python3 receipt.py
```

### The quick fix

```sh
# dev@laptop:~/receipt$
cat -n receipt.py
python3 receipt.py
```

### Python's one rule

```sh
# dev@laptop:~/receipt$
python3 -m tokenize receipt.py | grep INDENT
```

### When the if is a comment

```sh
# dev@laptop:~/receipt$
cat -n receipt.py | tail -n 4
python3 receipt.py
cat -n receipt.py | tail -n 4
python3 receipt.py
cat -n receipt.py | tail -n 4
python3 receipt.py
```

### A long line, split in two

```sh
# dev@laptop:~/receipt$
cat -n receipt.py | tail -n 3
python3 receipt.py
cat -n receipt.py | tail -n 3
python3 receipt.py
```

### At the Python prompt

```sh
# dev@laptop:~/receipt$
python3
```

### When the line looks fine

```sh
# dev@laptop:~/receipt$
python3 receipt.py
head -n 1 receipt.py | cat -A
ruff check receipt.py
ruff check .
```

### Its three siblings

```sh
# dev@laptop:~/receipt$
python3 oops/expected.py
python3 oops/unindent.py
cat -A oops/tabs.py
python3 oops/tabs.py
```

### Stop it coming back

```sh
# dev@laptop:~/receipt$
python3 -m py_compile receipt.py oops/expected.py
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
