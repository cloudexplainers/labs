# OpenRouter: Full Tutorial for Beginners

Video: https://youtu.be/C-cxAhrBk7k  
Written version: https://cloudexplainers.com/openrouter-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/app.py`](lab/app.py)
- [`lab/app_backup.py`](lab/app_backup.py)
- [`lab/ask.py`](lab/ask.py)
- [`lab/models.txt`](lab/models.txt)
- [`lab/requirements.txt`](lab/requirements.txt)
- [`lab/templates/index.html`](lab/templates/index.html)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### First message

```sh
# dev@laptop:~$
mkdir draw-off
cd draw-off
# dev@laptop:~/draw-off$
python3 -m venv .venv
source .venv/bin/activate
pip install -q openai flask
python ask.py
```

### Switch AIs

```sh
# dev@laptop:~/draw-off$
python ask.py
```

### Build the app

```sh
# dev@laptop:~/draw-off$
cat models.txt
python app.py
```

### What it costs

```sh
# dev@laptop:~/draw-off$
python ask.py 2>&1 | tail -1
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
