#!/usr/bin/env python3
"""The help center search of a small online shop's app, built on embeddings (P185 "How LLM Embeddings Work").

One script, installed under the names of its commands:

  tokens TEXT             the word pieces the embedding model reads, and their numbers in its vocabulary
  embed TEXT              the embedding: the text as a list of numbers (the first eight shown)
  similar [--show] A B    how close two texts are (cosine similarity; --show writes the sum out)
  similar --models M1,M2 TEXT   the same text made by two different models, compared
  index                   embed every help article and save the vectors in Postgres (pgvector)
  search QUESTION         the three articles whose vectors are closest to the question's
  rerank QUESTION         search, then a language model reads those three and picks the one that answers
  map [QUESTION]          every article squeezed from its 768 numbers down to 2, for a picture (PCA)

Models run in Ollama (OLLAMA_URL, default http://ollama:11434): EMBED_MODEL (default nomic-embed-text) makes the
embeddings, llama3.2:3b reads for `rerank` (temperature 0, fixed seed, so a rerun prints the same). The vectors live
in Postgres with the pgvector extension (host "db"). Each embedding model is trained with its own short label in
front of a question and of a document (from each model's own model card); the script adds it, so you never type it.
"""
import json
import math
import os
import sys
import urllib.request
from pathlib import Path

URL = os.environ.get("OLLAMA_URL", "http://ollama:11434")
MODEL = os.environ.get("EMBED_MODEL", "nomic-embed-text")
READER = os.environ.get("READER_MODEL", "llama3.2:3b")
ARTICLES = Path(os.environ.get("ARTICLES", "articles"))
DB = os.environ.get("DATABASE_URL", "postgresql://postgres@db/help")
OPTS = {"temperature": 0, "seed": 42}

# The label each model expects in front of a search question and a stored document (model cards: nomic-embed-text
# v1.5 "search_query: " / "search_document: "; EmbeddingGemma "task: search result | query: " / "title: none | text: ";
# all-MiniLM-L6-v2 none).
PREFIX = {
    "nomic-embed-text": ("search_query: ", "search_document: "),
    "embeddinggemma": ("task: search result | query: ", "title: none | text: "),
    "all-minilm": ("", ""),
}


def post(path, body):
    req = urllib.request.Request(URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.loads(r.read())


def embed_raw(texts, model=MODEL):
    return post("/api/embed", {"model": model, "input": texts})


def embed(texts, kind, model=MODEL):
    q, d = PREFIX.get(model, ("", ""))
    p = q if kind == "query" else d
    return embed_raw([p + t for t in texts], model)["embeddings"]


def cosine(a, b):
    dot = sum(x * y for x, y in zip(a, b))
    return dot / (math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b)))


def articles():
    out = []
    for f in sorted(ARTICLES.glob("*.md")):
        lines = [l.strip() for l in f.read_text().splitlines() if l.strip()]
        title, body = lines[0].lstrip("# ").strip(), " ".join(lines[1:])
        out.append({"slug": f.stem, "title": title, "text": f"{title}: {body}"})
    return out


def db():
    import psycopg
    return psycopg.connect(DB, autocommit=True)


def vec(v):
    return "[" + ",".join(f"{x:.7g}" for x in v) + "]"


def cmd_tokens(text):
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file("/usr/local/share/nomic/tokenizer.json")
    enc = tok.encode(text)
    count = embed_raw([text], "nomic-embed-text")["prompt_eval_count"]   # what the model itself counted
    assert count == len(enc.ids), (count, enc.ids)
    print(" ".join(enc.tokens))
    print(f"{len(enc.ids)} tokens: " + " ".join(map(str, enc.ids)))


def cmd_embed(text):
    v = embed_raw([text])["embeddings"][0]
    print(f"{len(v)} numbers:")
    for i in range(0, 8, 4):
        print(" ".join(f"{x:8.4f}" for x in v[i:i + 4]))
    print(f"  ... {len(v) - 8} more")
    print(f"length: {math.sqrt(sum(x * x for x in v)):.4f}")


def cmd_across(models, text):
    """One text through two different models: the same sentence, two lists of numbers."""
    ma, mb = models.split(",")
    va, vb = embed_raw([text], ma)["embeddings"][0], embed_raw([text], mb)["embeddings"][0]
    print(f"{ma}: {len(va)} numbers, {mb}: {len(vb)} numbers")
    print(f"{cosine(va, vb):.3f}")


def cmd_similar(a, b, show=False):
    va, vb = embed_raw([a, b])["embeddings"]
    if show:
        for i in range(3):
            print(f"{'  ' if i == 0 else '+ '}{va[i]:7.4f} x {vb[i]:7.4f}")
        print(f"+ ... {len(va) - 3} more pairs")
        print(f"= {sum(x * y for x, y in zip(va, vb)):.3f}")
        return
    print(f"{cosine(va, vb):.3f}")


def cmd_index():
    arts = articles()
    vs = embed([a["text"] for a in arts], "document")
    with db() as c:
        c.execute("CREATE EXTENSION IF NOT EXISTS vector")
        c.execute("DROP TABLE IF EXISTS articles")
        c.execute(f"CREATE TABLE articles (slug text PRIMARY KEY, title text, body text, model text, "
                  f"embedding vector({len(vs[0])}))")
        for a, v in zip(arts, vs):
            c.execute("INSERT INTO articles VALUES (%s, %s, %s, %s, %s)", (a["slug"], a["title"], a["text"], MODEL, vec(v)))
    print(f"Embedded {len(arts)} articles with {MODEL}: {len(vs[0])} numbers each")
    print(f"Saved in Postgres: table articles, columns model and embedding vector({len(vs[0])})")


def top3(question):
    import psycopg
    v = embed([question], "query")[0]
    try:
        with db() as c:
            return c.execute("SELECT 1 - (embedding <=> %s::vector) AS score, title, body FROM articles "
                             "ORDER BY embedding <=> %s::vector LIMIT 3", (vec(v), vec(v))).fetchall()
    except psycopg.Error as e:
        # print it the way Postgres's own psql client does: severity, two spaces, the server's message
        print(f"ERROR:  {e.diag.message_primary}")
        sys.exit(1)


def cmd_search(question):
    for score, title, _ in top3(question):
        print(f"{score:.3f}  {title}")


def cmd_rerank(question):
    rows = top3(question)
    print("Search found:")
    for n, (score, title, _) in enumerate(rows, 1):
        print(f" {n}. {title}  ({score:.3f})")
    prompt = (f"Question: {question}\n\n" + "\n".join(f"Article {n}: {body}" for n, (_, _, body) in enumerate(rows, 1))
              + "\n\nWhich article answers the question? Reply with the article number only.")
    r = post("/api/chat", {"model": READER, "stream": False, "options": OPTS,
                           "messages": [{"role": "user", "content": prompt}]})
    pick = int("".join(ch for ch in r["message"]["content"] if ch.isdigit())[:1])
    print(f"{READER} read all three and picked: {pick}. {rows[pick - 1][1]}")


def cmd_map(question=None):
    import numpy as np
    arts = articles()
    vs = np.array(embed([a["text"] for a in arts], "document"))
    mean = vs.mean(axis=0)
    _, _, vt = np.linalg.svd(vs - mean, full_matrices=False)
    xy = (vs - mean) @ vt[:2].T
    scale = np.abs(xy).max()
    rows = [(a["title"], p) for a, p in zip(arts, xy / scale)]
    if question:
        q = (np.array(embed([question], "query")[0]) - mean) @ vt[:2].T / scale
        rows.append(("> " + question, q))
    for title, (x, y) in rows:
        print(f"{x:6.2f} {y:6.2f}  {title}")


def main():
    name, args = Path(sys.argv[0]).name, sys.argv[1:]
    if name == "similar" and args[:1] == ["--models"]:
        return cmd_across(args[1], args[2])
    if name == "similar":
        show = "--show" in args
        a, b = [x for x in args if x != "--show"]
        return cmd_similar(a, b, show)
    fn = {"tokens": cmd_tokens, "embed": cmd_embed, "index": cmd_index, "search": cmd_search,
          "rerank": cmd_rerank, "map": cmd_map}[name]
    return fn(*args)


if __name__ == "__main__":
    main()
