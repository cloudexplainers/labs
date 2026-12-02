"""Ask one question.  --rag: look the answer up in docs/ first.  --tuned: use the fine-tuned model."""
import sys
from common import answer, load, search, wrap

args = sys.argv[1:]
rag, tuned = "--rag" in args, "--tuned" in args
question = [a for a in args if not a.startswith("--")][0]
chunks = search(question) if rag else None
tok, model = load(tuned)
text, prompt_tokens, took = answer(tok, model, question, chunks)
if chunks:
    for path, chunk, score in chunks:
        print(f"found {score:.2f} {path}")
    print()
print(wrap(text))
print()
name = ("fine-tuned" if tuned else "base") + (" + RAG" if rag else "")
print(f"[{name}: {prompt_tokens} tokens in, {len(text.split())} words out, {took:.1f} s]")
