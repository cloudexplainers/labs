# ChatGPT vs Claude: Which One Should You Use?

Video: https://youtu.be/2ywgnayZKEY  
Written version: https://cloudexplainers.com/chatgpt-vs-claude-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/add_sources.py`](lab/add_sources.py)
- [`lab/check_games.py`](lab/check_games.py)
- [`lab/chess_match.py`](lab/chess_match.py)
- [`lab/duel.html`](lab/duel.html)
- [`lab/duel_actions.json`](lab/duel_actions.json)
- [`lab/games/free-chatgpt-0.html`](lab/games/free-chatgpt-0.html)
- [`lab/games/free-chatgpt-1.html`](lab/games/free-chatgpt-1.html)
- [`lab/games/free-chatgpt-2.html`](lab/games/free-chatgpt-2.html)
- [`lab/games/free-chatgpt-3.html`](lab/games/free-chatgpt-3.html)
- [`lab/games/free-chatgpt-4.html`](lab/games/free-chatgpt-4.html)
- [`lab/games/free-claude-0.html`](lab/games/free-claude-0.html)
- [`lab/games/free-claude-1.html`](lab/games/free-claude-1.html)
- [`lab/games/free-claude-2.html`](lab/games/free-claude-2.html)
- [`lab/games/free-claude-3.html`](lab/games/free-claude-3.html)
- [`lab/games/free-claude-4.html`](lab/games/free-claude-4.html)
- [`lab/lease.py`](lab/lease.py)
- [`lab/lease.txt`](lab/lease.txt)
- [`lab/make_demo_output.py`](lab/make_demo_output.py)
- [`lab/pictures.py`](lab/pictures.py)
- [`lab/pictures/chatgpt-app-1.jpg`](lab/pictures/chatgpt-app-1.jpg)
- [`lab/pictures/claude-1.svg`](lab/pictures/claude-1.svg)
- [`lab/pictures/claude-2.svg`](lab/pictures/claude-2.svg)
- [`lab/pictures/pictures.json`](lab/pictures/pictures.json)
- [`lab/probe.py`](lab/probe.py)
- [`lab/public-images.txt`](lab/public-images.txt)
- [`lab/quick.py`](lab/quick.py)
- [`lab/replay_games.py`](lab/replay_games.py)
- [`lab/results/carwash.jsonl`](lab/results/carwash.jsonl)
- [`lab/results/chess-free-1.json`](lab/results/chess-free-1.json)
- [`lab/results/chess-free-2.json`](lab/results/chess-free-2.json)
- [`lab/results/clean_start.json`](lab/results/clean_start.json)
- [`lab/results/discarded-uneven-date/carwash.jsonl`](lab/results/discarded-uneven-date/carwash.jsonl)
- [`lab/results/discarded-uneven-date/chess-free-1.json`](lab/results/discarded-uneven-date/chess-free-1.json)
- [`lab/results/discarded-uneven-date/chess-free-2.json`](lab/results/discarded-uneven-date/chess-free-2.json)
- [`lab/results/discarded-uneven-date/clean_start.json`](lab/results/discarded-uneven-date/clean_start.json)
- [`lab/results/discarded-uneven-date/fake.jsonl`](lab/results/discarded-uneven-date/fake.jsonl)
- [`lab/results/discarded-uneven-date/game.jsonl`](lab/results/discarded-uneven-date/game.jsonl)
- [`lab/results/discarded-uneven-date/idea.jsonl`](lab/results/discarded-uneven-date/idea.jsonl)
- [`lab/results/discarded-uneven-date/landlord.jsonl`](lab/results/discarded-uneven-date/landlord.jsonl)
- [`lab/results/discarded-uneven-date/lease.jsonl`](lab/results/discarded-uneven-date/lease.jsonl)
- [`lab/results/discarded-uneven-date/parking.jsonl`](lab/results/discarded-uneven-date/parking.jsonl)
- [`lab/results/discarded-uneven-date/style.jsonl`](lab/results/discarded-uneven-date/style.jsonl)
- [`lab/results/discarded-uneven-date/trip.jsonl`](lab/results/discarded-uneven-date/trip.jsonl)
- [`lab/results/fake.jsonl`](lab/results/fake.jsonl)
- [`lab/results/game.jsonl`](lab/results/game.jsonl)
- [`lab/results/games_checked-chatgpt.json`](lab/results/games_checked-chatgpt.json)
- [`lab/results/games_checked-claude.json`](lab/results/games_checked-claude.json)
- [`lab/results/games_replayed.json`](lab/results/games_replayed.json)
- [`lab/results/idea.jsonl`](lab/results/idea.jsonl)
- [`lab/results/landlord.jsonl`](lab/results/landlord.jsonl)
- [`lab/results/lease.jsonl`](lab/results/lease.jsonl)
- [`lab/results/luna_quick.jsonl`](lab/results/luna_quick.jsonl)
- [`lab/results/parking.jsonl`](lab/results/parking.jsonl)
- [`lab/results/sonnet_quick.jsonl`](lab/results/sonnet_quick.jsonl)
- [`lab/results/style.jsonl`](lab/results/style.jsonl)
- [`lab/results/summary.json`](lab/results/summary.json)
- [`lab/results/trip.jsonl`](lab/results/trip.jsonl)
- [`lab/run.py`](lab/run.py)
- [`lab/summary.py`](lab/summary.py)
- [`lab/tests.py`](lab/tests.py)

## Commands, in the order the video runs them

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
