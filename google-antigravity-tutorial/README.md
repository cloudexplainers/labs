# Google Antigravity: Full Tutorial for Beginners

Video: https://youtu.be/sZQ1TuDMDmo  
Written version: https://cloudexplainers.com/google-antigravity-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/PROMPTS.md`](lab/PROMPTS.md)
- [`lab/files/AGENTS.md`](lab/files/AGENTS.md)
- [`lab/files/skills/ship-check/SKILL.md`](lab/files/skills/ship-check/SKILL.md)
- [`lab/make_lab.sh`](lab/make_lab.sh)
- [`lab/pantry.json`](lab/pantry.json)
- [`lab/pantry_mcp.py`](lab/pantry_mcp.py)
- [`lab/runs/build1_app/app.js`](lab/runs/build1_app/app.js)
- [`lab/runs/build1_app/index.html`](lab/runs/build1_app/index.html)
- [`lab/runs/build1_app/scale.js`](lab/runs/build1_app/scale.js)
- [`lab/runs/build1_app/scale.test.js`](lab/runs/build1_app/scale.test.js)
- [`lab/runs/build1_app/styles.css`](lab/runs/build1_app/styles.css)
- [`lab/runs/build1_implementation_plan.md`](lab/runs/build1_implementation_plan.md)
- [`lab/runs/build1_node_test.txt`](lab/runs/build1_node_test.txt)
- [`lab/runs/build1_node_test_tail.txt`](lab/runs/build1_node_test_tail.txt)
- [`lab/runs/mcp1/calls_scrubbed.log`](lab/runs/mcp1/calls_scrubbed.log)
- [`lab/runs/norule1/diff.patch`](lab/runs/norule1/diff.patch)
- [`lab/runs/rule1/commit.patch`](lab/runs/rule1/commit.patch)
- [`lab/runs/skill1/RELEASE_NOTES.md`](lab/runs/skill1/RELEASE_NOTES.md)

## Commands, in the order the video runs them

### One request, a real app

```sh
$ node --test 2>&1 | tail -n 8
```

### Rules: AGENTS.md

```sh
$ cat AGENTS.md
```

### Skills: SKILL.md

```sh
$ ls .agents/skills/ship-check
$ cat .agents/skills/ship-check/SKILL.md
```

### Tools: MCP

```sh
$ cat .agents/mcp_config.json
$ wc -l tools/pantry_mcp.py
$ cat tools/pantry.json
$ cut -d' ' -f2 tools/calls.log
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
