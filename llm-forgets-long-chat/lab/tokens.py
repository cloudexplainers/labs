"""Counts tokens with Llama 3.2's own vocabulary, read from the model file Ollama runs (a GGUF file)."""
import functools
import os

import gguf
import tiktoken

GGUF = os.environ.get("LLAMA_GGUF", "/models/llama3.2-3b.gguf")


@functools.cache
def llama():
    """Llama 3 splits text the way tiktoken does: one pattern, then byte pair merges in the order of each piece's number."""
    f = gguf.GGUFReader(GGUF).fields["tokenizer.ggml.tokens"]
    pieces = [bytes(f.parts[i]).decode() for i in f.data]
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
    pattern = (r"(?i:'s|'t|'re|'ve|'m|'ll|'d)|[^\r\n\p{L}\p{N}]?\p{L}+|\p{N}{1,3}| ?[^\s\p{L}\p{N}]+[\r\n]*|"
               r"\s*[\r\n]+|\s+(?!\S)|\s+")
    return tiktoken.Encoding("llama3.2", pat_str=pattern, mergeable_ranks=ranks, special_tokens=special)


def count(text):
    return len(llama().encode(text, allowed_special="all"))


def render(messages):
    """The one long text the model reads: Llama 3.2's chat template, as Ollama fills it in."""
    system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
    out = "<|begin_of_text|><|start_header_id|>system<|end_header_id|>\n\nCutting Knowledge Date: December 2023\n\n"
    out += (system if system else "") + "<|eot_id|>"
    for m in messages:
        if m["role"] != "system":
            out += f"<|start_header_id|>{m['role']}<|end_header_id|>\n\n{m['content']}<|eot_id|>"
    return out + "<|start_header_id|>assistant<|end_header_id|>\n\n"
