# Ollama: Full Tutorial for Beginners

Video: https://youtu.be/yiN7AvFP0GQ  
Written version: https://cloudexplainers.com/ollama-full-tutorial-for-beginners/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/make_log.py`](lab/make_log.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### AI on your own computer

```sh
# dev@laptop:~$
ollama run gemma4:12b "Hello!"
ollama run llama3.2 "In one sentence, what is a log file?"
```

### Install it

```sh
# dev@laptop:~$
free -h
ollama --version
curl -fsSL https://ollama.com/install.sh | sh
ollama --version
systemctl status ollama --no-pager -n 0
ss -ltn 'sport = :11434'
curl localhost:11434; echo
```

### Your first model

```sh
# dev@laptop:~$
ollama list
ollama pull llama3.2
ollama show llama3.2
```

### Ask it something

```sh
# dev@laptop:~$
ollama run llama3.2
ollama run llama3.2 "Write a one-line motto for a web server."
ollama run llama3.2 "Write a one-line motto for a web server."
ollama run llama3.2 --verbose "Explain a 404 error in one sentence."
ollama ps
ollama stop llama3.2; ollama ps
ollama pull llama3.2:1b
ollama run llama3.2:1b --verbose "Explain a 404 error in one sentence."
ollama ps
ollama stop llama3.2:1b; ollama rm llama3.2:1b
```

### A model too big

```sh
# dev@laptop:~$
ollama pull gemma4:12b
ollama list
journalctl -u ollama --no-pager | grep -i 'oom'
ollama pull gemma4:e2b
ollama run gemma4:e2b "Hello!"
ollama rm gemma4:12b
```

### Your own model: a Modelfile

```sh
# dev@laptop:~/logbot$
cat Modelfile
ollama create logbot -f Modelfile
sudo du -sh /usr/share/ollama/.ollama/models
ollama run logbot "2026-12-02 02:14:07 ERROR backup: disk full on /var (0 bytes left), backup stopped"
ollama run logbot "2026-12-02 02:14:07 ERROR backup: disk full on /var (0 bytes left), backup stopped"
```

### The long-input trap

```sh
# dev@laptop:~/logbot$
wc -l app.log
head -3 app.log
ollama run logbot "$(cat app.log) At what time did the backup stop?"
journalctl -u ollama --no-pager | grep truncating | tail -1
cat Modelfile
ollama create logbot -f Modelfile
ollama run logbot "$(cat app.log) At what time did the backup stop?"
ollama ps
```

### The API on port 11434

```sh
# dev@laptop:~/logbot$
curl -s localhost:11434/api/generate -d '{"model": "logbot", "prompt": "What does HTTP 503 mean?", "stream": false}' | jq '{response, eval_count, eval_duration}'
curl -s localhost:11434/api/chat -d '{"model": "llama3.2", "messages": [{"role": "user", "content": "My web server is called web-7. Reply with one word: OK."}], "stream": false, "options": {"seed": 7}}' | jq -r .message.content
curl -s localhost:11434/api/chat -d '{"model": "llama3.2", "messages": [{"role": "user", "content": "What is my web server called?"}], "stream": false, "options": {"seed": 7}}' | jq -r .message.content
curl -s localhost:11434/api/chat -d '{"model": "llama3.2", "messages": [{"role": "user", "content": "My web server is called web-7. Reply with one word: OK."}, {"role": "assistant", "content": "OK."}, {"role": "user", "content": "What is my web server called?"}], "stream": false, "options": {"seed": 7}}' | jq -r .message.content
cat ask.py
python3 ask.py app.log "At what time did the backup stop?"
curl -s localhost:11434/v1/chat/completions -d '{"model": "logbot", "messages": [{"role": "user", "content": "What does HTTP 503 mean?"}]}' | jq -r '.choices[0].message.content'
```

### From another computer

```sh
# dev@desktop:~$
curl http://laptop:11434
# dev@laptop:~/logbot$
sudo mkdir -p /etc/systemd/system/ollama.service.d && printf '[Service]\nEnvironment="OLLAMA_HOST=0.0.0.0:11434"\n' | sudo tee /etc/systemd/system/ollama.service.d/override.conf
sudo systemctl daemon-reload && sudo systemctl restart ollama
ss -ltn 'sport = :11434'
# dev@desktop:~$
curl http://laptop:11434; echo
curl -s http://laptop:11434/api/generate -d '{"model": "logbot", "prompt": "What does HTTP 503 mean?", "stream": false}' | jq -r .response
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
