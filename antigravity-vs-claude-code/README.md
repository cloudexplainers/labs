# Google Antigravity vs Claude Code: Which One Should You Use?

Video: https://youtu.be/C6JWb1subWk  
Written version: https://cloudexplainers.com/google-antigravity-vs-claude-code-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/ag.py`](lab/ag.py)
- [`lab/ag_probes.json`](lab/ag_probes.json)
- [`lab/ag_runs.json`](lab/ag_runs.json)
- [`lab/collect.py`](lab/collect.py)
- [`lab/fetch_docs.py`](lab/fetch_docs.py)
- [`lab/make_repo.sh`](lab/make_repo.sh)
- [`lab/probe_claude.py`](lab/probe_claude.py)
- [`lab/run_claude.py`](lab/run_claude.py)
- [`lab/shots.py`](lab/shots.py)

## Commands, in the order the video runs them

### Same bug, both tools

```sh
tip-split $ node -e 'console.log(require("./split.js").splitBill(100, 0, 3))'
tip-split $ npm test
tip-split $ git diff split.js
tip-split $ node -e 'console.log(require("./split.js").splitBill(100, 0, 3))'
```

### The rules file

```sh
tip-split $ cat CLAUDE.md
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
