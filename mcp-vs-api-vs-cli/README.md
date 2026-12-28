# MCP vs API vs CLI: Which One Should You Use?

Video: https://youtu.be/1PAQkeT1Y8M  
Written version: https://cloudexplainers.com/mcp-vs-api-vs-cli-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/context/tool_search_default.txt`](lab/context/tool_search_default.txt)
- [`lab/context/tool_search_false.txt`](lab/context/tool_search_false.txt)
- [`lab/context/tool_search_true.txt`](lab/context/tool_search_true.txt)
- [`lab/crop_screens.py`](lab/crop_screens.py)
- [`lab/desk`](lab/desk)
- [`lab/desk_mcp.py`](lab/desk_mcp.py)
- [`lab/duel.py`](lab/duel.py)
- [`lab/facts.py`](lab/facts.py)
- [`lab/film.py`](lab/film.py)
- [`lab/film.sh`](lab/film.sh)
- [`lab/github_menu.json`](lab/github_menu.json)
- [`lab/github_menu.py`](lab/github_menu.py)
- [`lab/jail.sh`](lab/jail.sh)
- [`lab/screens.py`](lab/screens.py)
- [`lab/sessions/answer.json`](lab/sessions/answer.json)
- [`lab/sessions/ask.json`](lab/sessions/ask.json)
- [`lab/sessions/menu_all.json`](lab/sessions/menu_all.json)
- [`lab/sessions/menu_default.json`](lab/sessions/menu_default.json)
- [`lab/sessions/refund.json`](lab/sessions/refund.json)
- [`lab/shop.py`](lab/shop.py)
- [`lab/skill/desk/SKILL.md`](lab/skill/desk/SKILL.md)
- [`lab/tui_full.json`](lab/tui_full.json)

## Commands, in the order the video runs them

### Three doors

```sh
# you@laptop:~$
claude -p "Refund the shipping fee on every order placed in November 2026 that arrived more than 3 days after its promised date. ..."
```

### The CLI

```sh
# you@laptop:~$
desk show 1047
desk --help
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
