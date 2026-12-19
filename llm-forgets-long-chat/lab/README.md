# Why a long chat forgets its first message

A small chat app and a local model (Llama 3.2, 3B, in Ollama). The model keeps nothing between requests, so the app
re-sends the whole chat every time, until it no longer fits the context window.

```bash
docker network create llm-chat
docker run -d --name ollama --network llm-chat -v ollama:/root/.ollama -e OLLAMA_DEBUG=1 ollama/ollama:0.40.24
docker exec ollama ollama pull llama3.2:3b
docker build -t llm-chat-laptop .
docker run -it --rm --name laptop --network llm-chat -v ollama:/ollama:ro llm-chat-laptop bash
```

In the laptop container:

- `python3 chat.py --play talk.txt --save chat.json` plays 27 turns and prints the tokens each request sent
- `python3 chat.py --open chat.json "Write the Python line that connects to our database."` is turn 28
- add `--ctx 16384` for a window that holds the whole chat, or `--system rules.txt` to pin the rule
- `python3 chat.py --system project.txt "..."` starts a fresh chat with the rule and a short summary (`rules.txt` + `handoff.txt`)
- `python3 bench.py` asks the same question 10 times with the rule in different places
- `python3 pieces.py` counts what fills one request

`docker logs ollama 2>&1 | grep "truncating input messages"` shows when the server dropped old messages.
