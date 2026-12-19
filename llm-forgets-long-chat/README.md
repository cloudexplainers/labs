# Why Your LLM Forgets the Start of a Long Chat

Video: https://youtu.be/UNgK_6_14rA  
Written version: https://cloudexplainers.com/why-your-llm-forgets-the-start-of-a-long-chat/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/README.md`](lab/README.md)
- [`lab/bench.py`](lab/bench.py)
- [`lab/chat.py`](lab/chat.py)
- [`lab/handoff.txt`](lab/handoff.txt)
- [`lab/pieces.py`](lab/pieces.py)
- [`lab/rules.txt`](lab/rules.txt)
- [`lab/talk.txt`](lab/talk.txt)
- [`lab/tokens.py`](lab/tokens.py)
- [`lab/tools.json`](lab/tools.json)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### The missing rule

```sh
# dev@laptop:~/app$
python3 chat.py --play talk.txt --save chat.json
```

### A window with a size

```sh
# dev@laptop:~/app$
python3 chat.py --open chat.json "Write the Python line that connects to our database."
# root@ollama:~#
grep "/api/chat" /var/log/ollama.log | tail -n 1
grep "truncating input messages" /var/log/ollama.log | head -n 1
# dev@laptop:~/app$
python3 chat.py --play talk.txt --save chat.json
```

### A bigger window?

```sh
# dev@laptop:~/app$
python3 chat.py --open chat.json "Please remember my first message! Write the Python line that connects to our database."
python3 chat.py --open chat.json --ctx 16384 "Write the Python line that connects to our database."
python3 chat.py --open chat.json --ctx 16384 "Which database and port did I tell you to use?"
```

### Make a rule stick

```sh
# dev@laptop:~/app$
cat project.txt
python3 chat.py --system project.txt "Write the Python line that connects to our database."
python3 chat.py --open chat.json "Sum up this project in five short lines, for a new chat."
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
