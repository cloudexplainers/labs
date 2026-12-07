# Ollama vs LM Studio: Which One Should You Use?

Video: https://youtu.be/gEV8kQhvT7A  
Written version: https://cloudexplainers.com/ollama-vs-lm-studio-which-one-should-you-use/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/bench.py`](lab/bench.py)
- [`lab/make_log.py`](lab/make_log.py)
- [`lab/race.py`](lab/race.py)
- [`lab/start-gui.sh`](lab/start-gui.sh)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### What they share

```sh
# dev@laptop:~$
ollama ps
lms runtime ls
```

### Getting started

```sh
# dev@laptop:~$
curl -fsSL https://ollama.com/install.sh | sh
systemctl is-enabled ollama; systemctl is-active ollama
ss -ltn 'sport = :11434'
ollama pull llama3.2:3b
ollama run llama3.2:3b "In one sentence, what is a web server?"
```

### Which one is faster?

```sh
# dev@laptop:~$
ln -s /usr/share/ollama/.ollama/models/blobs/sha256-dde5aa3fc5ffc17176b5e8bdc82f587b24b2678c6c66101bf7da77af9f7ccdff ~/llama3.2-3b-from-ollama.gguf
lms import -c --user-repo ollama/llama3.2-3b -y ~/llama3.2-3b-from-ollama.gguf
cmp ~/llama3.2-3b-from-ollama.gguf ~/.lmstudio/models/ollama/llama3.2-3b/llama3.2-3b-from-ollama.gguf && echo same file
python3 race.py
journalctl -u ollama --no-pager | grep -o 'n_threads = [0-9]*' | tail -1
grep -rho 'n_threads = [0-9]*' ~/.lmstudio/server-logs | head -1
grep -rho 'n_threads = [0-9]*' ~/.lmstudio/server-logs | tail -1
python3 race.py --lms-only
```

### When you walk away

```sh
# dev@laptop:~$
ollama ps; lms ps; free -h | head -2
ollama ps; lms ps; free -h | head -2
```

### A long document

```sh
# dev@laptop:~$
cat ask_ollama.py
diff ask_ollama.py ask_lmstudio.py
python3 make_log.py 260 app.log; wc -l app.log; head -2 app.log
python3 ask_ollama.py app.log
python3 ask_lmstudio.py app.log
journalctl -u ollama --no-pager | grep truncating | tail -1
python3 make_log.py 330 big.log; wc -l big.log
python3 ask_lmstudio.py big.log 2>&1 | tail -1
sudo mkdir -p /etc/systemd/system/ollama.service.d && printf '[Service]\nEnvironment="OLLAMA_CONTEXT_LENGTH=16384"\n' | sudo tee /etc/systemd/system/ollama.service.d/override.conf && sudo systemctl daemon-reload && sudo systemctl restart ollama
python3 ask_ollama.py big.log
lms load llama3.2-3b -c 16384 -y
python3 ask_lmstudio.py big.log
ollama ps
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
