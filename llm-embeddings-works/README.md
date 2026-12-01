# How LLM Embeddings Work

Video: https://youtu.be/ZZi8g-f1AYA  
Written version: https://cloudexplainers.com/how-llm-embeddings-work/

Everything below ran for real in the video. Run it in a throwaway machine or container, never on a computer you care about.

## Lab files

The machine the video used, as files you can build it from:

- [`lab/Dockerfile`](lab/Dockerfile)
- [`lab/articles/address.md`](lab/articles/address.md)
- [`lab/articles/cancel.md`](lab/articles/cancel.md)
- [`lab/articles/declined.md`](lab/articles/declined.md)
- [`lab/articles/duplicate.md`](lab/articles/duplicate.md)
- [`lab/articles/late.md`](lab/articles/late.md)
- [`lab/articles/locked.md`](lab/articles/locked.md)
- [`lab/articles/lost.md`](lab/articles/lost.md)
- [`lab/articles/password.md`](lab/articles/password.md)
- [`lab/articles/refund-refused.md`](lab/articles/refund-refused.md)
- [`lab/articles/refund-timing.md`](lab/articles/refund-timing.md)
- [`lab/articles/returns.md`](lab/articles/returns.md)
- [`lab/articles/two-step.md`](lab/articles/two-step.md)
- [`lab/help.py`](lab/help.py)

Build and open it (Docker):

```sh
docker build -t lab lab
docker run -it --rm lab bash
```

## Commands, in the order the video runs them

### The wrong article

```sh
# dev@app:~$
search "My card was charged twice."
search "they took my money two times"
grep -ciwE 'they|took|my|money|two|times' articles/duplicate.md
cat articles/declined.md
```

### Text becomes numbers

```sh
# dev@app:~$
embed "My card was charged twice."
```

### How the model reads

```sh
# dev@app:~$
tokens "My card was charged twice."
tokens "Embeddings turn text into numbers."
# root@ollama:~#
ollama show -v nomic-embed-text | grep -E 'block_count|embedding_length|token_embd.weight'
```

### Measuring closeness

```sh
# dev@app:~$
similar --show "How do I reset my password?" "I forgot my login."
similar "The bank of the river flooded." "The bank raised its interest rates."
similar "The bank of the river flooded." "Water rose over the riverside."
```

### A map of meaning

```sh
# dev@app:~$
index
```

### Why it missed

```sh
# dev@app:~$
similar "My card was charged twice." "My card was charged once."
similar "My card was charged twice." "Duplicate payment on my account."
tokens "My card was charged once."
search "My account was charged twice."
rerank "My card was charged twice."
```

### Switching models

```sh
# postgres@db:~$
psql -d help -c "SELECT title, pg_column_size(embedding) AS bytes FROM articles ORDER BY title LIMIT 3"
# dev@app:~$
EMBED_MODEL=all-minilm search "My card was charged twice."
EMBED_MODEL=embeddinggemma search "My card was charged twice."
EMBED_MODEL=embeddinggemma index
EMBED_MODEL=embeddinggemma search "My card was charged twice."
```

---
From [Cloud Explainers](https://www.youtube.com/@cloudexplainers). Lab files are MIT licensed (see the repository's LICENSE).
