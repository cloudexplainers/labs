#!/usr/bin/env python3
"""Tokens, seen for real (P213 "How LLM Tokens Work").

One script, installed under the names of its commands:

  tokens [--gpt4o] TEXT       the pieces (tokens) a model reads, and each piece's number in its vocabulary.
                              Default: Llama 3.2's own tokenizer, read from the model file Ollama runs. The count is
                              checked against what the running model itself counted. --gpt4o: o200k_base, the
                              tokenizer OpenAI publishes for GPT-4o (tiktoken).
  vocab [WORD]                the size of Llama 3.2's vocabulary, or the pieces in it that contain WORD
  count FILE                  words, characters and tokens in a file (both tokenizers), and what it would cost
  languages FILE              one sentence per line in several languages: characters and tokens for each
  train FILE N                a tiny byte pair encoding (BPE) run: learn N merges from the words in FILE
  ask [--pieces] [--ctx N] [--file F] QUESTION
                              ask Llama 3.2 (3B) in Ollama, temperature 0 and a fixed seed, so a rerun prints the
                              same. --pieces prints the answer as it streams, one piece at a time, split by "|".
                              --file puts a file's text before the question. --ctx sets the context window (num_ctx).

Spaces are shown as "·" inside a piece, so you can see that a piece starts with a space.
"""
import json
import os
import re
import sys
import time
import urllib.request
from collections import Counter
from pathlib import Path

URL = os.environ.get("OLLAMA_URL", "http://ollama:11434")
MODEL = "llama3.2:3b"
GGUF = os.environ.get("LLAMA_GGUF", "/models/llama3.2-3b.gguf")
OPTS = {"temperature": 0, "seed": 42}
PRICE_IN = 3.00     # dollars per million input tokens: Claude Sonnet 4.6's listed price (platform.claude.com pricing)
PRICE_OUT = 15.00   # dollars per million output tokens, same row


def post(path, body, stream=False):
    req = urllib.request.Request(URL + path, json.dumps(body).encode(), {"Content-Type": "application/json"})
    r = urllib.request.urlopen(req, timeout=900)
    if stream:
        return (json.loads(line) for line in r if line.strip())
    with r:
        return json.loads(r.read())


_LLAMA = None


def llama():
    """Llama 3.2's tokenizer, rebuilt from the vocabulary inside the model file itself (GGUF). Llama 3 tokenizes the
    way tiktoken does: split the text with one pattern, then byte pair merges in the order of each piece's number."""
    global _LLAMA
    if _LLAMA:
        return _LLAMA
    import gguf
    import tiktoken
    f = gguf.GGUFReader(GGUF).fields
    t = f["tokenizer.ggml.tokens"]
    pieces = [bytes(t.parts[i]).decode() for i in t.data]
    # the file stores each byte as a printable character (GPT-2's byte-to-character table): undo it
    bs = list(range(33, 127)) + list(range(161, 173)) + list(range(174, 256))
    cs, n = bs[:], 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    back = {chr(c): b for b, c in zip(bs, cs)}
    ranks, special = {}, {}
    for i, p in enumerate(pieces):
        if p.startswith("<|") and p.endswith("|>"):
            special[p] = i
        else:
            ranks[bytes(back[ch] for ch in p)] = i
    pat = (r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}{1,3}| ?[^\s\p{L}\p{N}]+[\r\n]*|"
           r"\s*[\r\n]+|\s+(?!\S)|\s+")
    _LLAMA = tiktoken.Encoding("llama3.2", pat_str=pat, mergeable_ranks=ranks, special_tokens=special)
    return _LLAMA


def gpt4o():
    import tiktoken
    return tiktoken.get_encoding("o200k_base")


def model_count(text):
    """How many tokens the running model itself read (raw prompt, no chat wrapper). It adds one start-of-text token."""
    r = post("/api/generate", {"model": MODEL, "prompt": text, "raw": True, "stream": False,
                               "options": {**OPTS, "num_predict": 1, "num_ctx": 32768}})
    return r["prompt_eval_count"] - 1


def show(enc, ids):
    out = []
    for i in ids:
        b = enc.decode_single_token_bytes(i)
        try:
            s = b.decode()
        except UnicodeDecodeError:
            s = "<" + " ".join(f"{x:02X}" for x in b) + ">"   # a piece that is only part of a character
        out.append("[" + s.replace(" ", "·").replace("\n", "\\n") + "]")
    return "".join(out)


def cmd_tokens(args):
    use_gpt = args[:1] == ["--gpt4o"]
    text = args[-1]
    enc = gpt4o() if use_gpt else llama()
    ids = enc.encode(text)
    if not use_gpt:
        assert model_count(text) == len(ids), (model_count(text), ids)
    print(show(enc, ids))
    print(f"{len(ids)} token{'s' if len(ids) != 1 else ''}: " + " ".join(map(str, ids)))


def cmd_vocab(args):
    enc = llama()
    if not args:
        print(f"{MODEL}: {enc.n_vocab:,} pieces ({enc.n_vocab - len(enc._special_tokens):,} learned, "
              f"{len(enc._special_tokens)} special)")
        for i in (0, 1, 1000, 10000, 100000):
            print(f"{i:>7}  {show(enc, [i])}")
        return
    word = args[0]
    hits = []
    for i in range(enc.n_vocab - len(enc._special_tokens)):
        b = enc.decode_single_token_bytes(i)
        if word.encode() in b.lower():
            hits.append((i, b))
    print(f"{len(hits)} pieces contain \"{word}\"" + (" (the first 8):" if len(hits) > 8 else ":"))
    for i, b in hits[:8]:
        print(f"{i:>7}  [{b.decode(errors='replace').replace(' ', '·')}]")


def words_of(text):
    return len(text.split())


def cmd_count(args):
    text = Path(args[0]).read_text()
    lt, gt = len(llama().encode(text)), len(gpt4o().encode(text))
    assert model_count(text) == lt
    w = words_of(text)
    print(f"words:       {w:>6,}")
    print(f"characters:  {len(text):>6,}")
    print(f"tokens:      {lt:>6,}   (Llama 3.2)")
    print(f"             {gt:>6,}   (GPT-4o)")
    print(f"{len(text) / lt:.1f} characters a token, {lt / w:.2f} tokens a word (Llama 3.2)")


def cmd_languages(args):
    lt, gt = llama(), gpt4o()
    print(f"{'':10}{'chars':>6}{'Llama':>7}{'GPT-4o':>8}")
    for line in Path(args[0]).read_text().splitlines():
        if not line.strip():
            continue
        lang, text = line.split("\t")
        a = lt.encode(text)
        assert model_count(text) == len(a)
        print(f"{lang:10}{len(text):>6}{len(a):>7}{len(gt.encode(text)):>8}")


def cmd_train(args):
    """Byte pair encoding at toy size: start from single letters, then again and again join the pair of neighbours
    seen most often into one new piece. Real tokenizers do the same over billions of words, ~128,000 times."""
    words = Counter(Path(args[0]).read_text().split())
    n = int(args[1])
    split = {w: list(w) for w in words}
    print(f"{sum(words.values())} words, {len(words)} different: " + ", ".join(f"{w} x{c}" for w, c in words.items()))
    for step in range(1, n + 1):
        pairs = Counter()
        for w, c in words.items():
            s = split[w]
            for a, b in zip(s, s[1:]):
                pairs[a, b] += c
        (a, b), seen = max(pairs.items(), key=lambda kv: (kv[1], -list(pairs).index(kv[0])))
        for w in words:
            s, out, i = split[w], [], 0
            while i < len(s):
                if i + 1 < len(s) and s[i] == a and s[i + 1] == b:
                    out.append(a + b)
                    i += 2
                else:
                    out.append(s[i])
                    i += 1
            split[w] = out
        print(f"merge {step}: {a} + {b} -> {a + b}  (seen {seen} times)")
    print("now: " + "  ".join(" ".join(split[w]) for w in words))


def cmd_ask(args):
    pieces = "--pieces" in args
    ctx = None
    fileflag = None
    rest = []
    i = 0
    while i < len(args):
        if args[i] == "--pieces":
            pass
        elif args[i] == "--ctx":
            ctx = int(args[i + 1])
            i += 1
        elif args[i] == "--file":
            fileflag = args[i + 1]
            i += 1
        else:
            rest.append(args[i])
        i += 1
    question = rest[-1]
    content = (Path(fileflag).read_text() + "\n\n" + question) if fileflag else question
    opts = dict(OPTS)
    if ctx:
        opts["num_ctx"] = ctx
    body = {"model": MODEL, "messages": [{"role": "user", "content": content}], "options": opts}
    if not pieces:
        r = post("/api/chat", {**body, "stream": False})
        print(r["message"]["content"].strip())
    else:
        parts, r = [], None
        for r in post("/api/chat", {**body, "stream": True}, stream=True):
            if not r.get("done"):
                parts.append(r["message"]["content"])
        print("|".join(parts).strip())
        print(f"({len(parts)} pieces arrived one at a time)")
    secs = r["eval_duration"] / 1e9
    print(f"tokens in: {r['prompt_eval_count']:,}   tokens out: {r['eval_count']:,}   "
          f"({r['eval_count'] / secs:.0f} tokens a second)")


def main():
    name, args = Path(sys.argv[0]).name, sys.argv[1:]
    {"tokens": cmd_tokens, "vocab": cmd_vocab, "count": cmd_count, "languages": cmd_languages, "train": cmd_train,
     "ask": cmd_ask}[name](args)


if __name__ == "__main__":
    main()
