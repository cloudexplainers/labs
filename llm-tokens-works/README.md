# How LLM Tokens Work

Video: https://youtu.be/2iKiDKuK6GM  
Written version: https://cloudexplainers.com/how-llm-tokens-work/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/docs/backups.txt`](lab/docs/backups.txt)
- [`lab/docs/languages.tsv`](lab/docs/languages.tsv)
- [`lab/docs/words.txt`](lab/docs/words.txt)
- [`lab/tok.py`](lab/tok.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### Two R's in strawberry?

```sh
# dev@laptop:~$
ask "How many r's are in strawberry?"
tokens "How many r's are in strawberry?"
```

### What a token is

```sh
# dev@laptop:~$
tokens "Tokens are not words."
tokens strawberry
tokens " strawberry"
vocab
vocab berry
```

### Where the pieces come from

```sh
# dev@laptop:~$
cat words.txt
train words.txt 6
tokens 1234567
```

### Counting tokens

```sh
# dev@laptop:~$
count backups.txt
```

### Not every text costs the same

```sh
# dev@laptop:~$
cat languages.tsv
languages languages.tsv
tokens --gpt4o strawberry
tokens --gpt4o "Tokens are not words."
```

### Tokens in, tokens out

```sh
# dev@laptop:~$
ask --pieces "What is a token in an AI model? Answer in one sentence."
```

### The window is counted in tokens

```sh
# root@ollama:~#
ollama show llama3.2:3b | grep -i context
# dev@laptop:~$
head -1 long.txt
count long.txt
ask --file long.txt "What does the label on the backup drive say?"
# root@ollama:~#
grep -o 'msg=.truncating input prompt.*' /var/log/ollama.log | tail -1
# dev@laptop:~$
ask --ctx 8192 --file long.txt "What does the label on the backup drive say?"
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
