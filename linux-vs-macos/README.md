# Linux vs macOS: Which One Should You Use?

Video: https://youtu.be/9vm9ubRhoH4  
Written version: https://cloudexplainers.com/linux-vs-macos-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/add_sources.py`](lab/add_sources.py)
- [`lab/bench.py`](lab/bench.py)
- [`lab/bench_trees.py`](lab/bench_trees.py)
- [`lab/calc.js`](lab/calc.js)
- [`lab/compute.js`](lab/compute.js)
- [`lab/files.c`](lab/files.c)
- [`lab/fixes.py`](lab/fixes.py)
- [`lab/hash.js`](lab/hash.js)
- [`lab/noop.c`](lab/noop.c)
- [`lab/open300.py`](lab/open300.py)
- [`lab/record/desktop.json`](lab/record/desktop.json)
- [`lab/record/folders.json`](lab/record/folders.json)
- [`lab/share_linux.sh`](lab/share_linux.sh)
- [`lab/start.c`](lab/start.c)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
