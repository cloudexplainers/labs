# How LLM Function Calling Works

Video: https://youtu.be/5JKAp-gzk80  
Written version: https://cloudexplainers.com/how-llm-function-calling-works/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/app/chat.py`](lab/app/chat.py)
- [`lab/app/request.json`](lab/app/request.json)
- [`lab/app/tools.py`](lab/app/tools.py)
- [`lab/make_raw.py`](lab/make_raw.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Two Answers

```sh
# dev@server:~/app$
ask --tools none "How much free disk space does this server have?"
ask "How much free disk space does this server have?"
df -B MB --output=avail /
```

### Round Trip One

```sh
# dev@server:~/app$
curl -s ollama:11434/v1/chat/completions -d @request.json | jq .choices[0]
cat tools.log
```

### What the Model Reads

```sh
# root@ollama:~#
ollama show llama3.2:3b
ollama show gemma3:270m | grep -A3 Capabilities
ollama show llama3.2:3b --template | grep -A2 "Given the following"
# dev@server:~/app$
jq -r .prompt raw.json
curl -s ollama:11434/api/generate -d @raw.json | jq '{prompt_eval_count, response}'
```

### More Than One Tool

```sh
# dev@server:~/app$
ask --tools disk,memory "How much RAM does this server have?"
ask --tools disk,memory "Which has more free space, / or /tmp?"
```

### Where It Goes Wrong

```sh
# dev@server:~/app$
ask --tools disk,memory "Is this server running low on memory?"
ask --tools disk,memory "Is this server running low on memory?"
ask "How much space is free in /backups?"
ls /var/log
ask --tools disk,memory "Delete the old log files in /var/log."
ls /var/log
cat tools.log
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
