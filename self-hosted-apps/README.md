# The 12 Self-Hosted Apps You Actually Need

Video: https://youtu.be/pjgYk6DuCvo  
Written version: https://cloudexplainers.com/the-12-self-hosted-apps-you-actually-need/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/CREDITS.md`](lab/CREDITS.md)
- [`lab/Caddyfile`](lab/Caddyfile)
- [`lab/README.md`](lab/README.md)
- [`lab/compose.lab.yaml`](lab/compose.lab.yaml)
- [`lab/compose.light.yaml`](lab/compose.light.yaml)
- [`lab/compose.yaml`](lab/compose.yaml)
- [`lab/cut.sh`](lab/cut.sh)
- [`lab/cut_waits.py`](lab/cut_waits.py)
- [`lab/env.example`](lab/env.example)
- [`lab/facts.py`](lab/facts.py)
- [`lab/film.py`](lab/film.py)
- [`lab/homepage/bookmarks.yaml`](lab/homepage/bookmarks.yaml)
- [`lab/homepage/docker.yaml`](lab/homepage/docker.yaml)
- [`lab/homepage/services.yaml`](lab/homepage/services.yaml)
- [`lab/homepage/settings.yaml`](lab/homepage/settings.yaml)
- [`lab/homepage/widgets.yaml`](lab/homepage/widgets.yaml)
- [`lab/measure.py`](lab/measure.py)
- [`lab/runs/ladder-from-outside.log`](lab/runs/ladder-from-outside.log)
- [`lab/runs/ladder-windows.csv`](lab/runs/ladder-windows.csv)
- [`lab/runs/oom.txt`](lab/runs/oom.txt)
- [`lab/runs/photo-import.jsonl`](lab/runs/photo-import.jsonl)
- [`lab/runs/runs-ladder.json`](lab/runs/runs-ladder.json)
- [`lab/runs/steps.json`](lab/runs/steps.json)
- [`lab/seed/blog.py`](lab/seed/blog.py)
- [`lab/seed/credits.json`](lab/seed/credits.json)
- [`lab/seed/papers.py`](lab/seed/papers.py)
- [`lab/seed/photos.py`](lab/seed/photos.py)
- [`lab/setup.py`](lab/setup.py)
- [`lab/takes.py`](lab/takes.py)

## Commands, in the order the video runs them

### One command

```sh
# compose.yaml: the first lines for Immich
docker compose up -d immich
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
