"""Shared by ask.py, quiz.py, index.py and finetune.py: one small open model, three ways to answer."""
import json, os, textwrap, time, warnings
warnings.filterwarnings("ignore")
os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
import numpy as np, torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL = "Qwen/Qwen2.5-1.5B-Instruct"
EMBEDDER = "sentence-transformers/all-MiniLM-L6-v2"
ADAPTER = "adapter"
INDEX = "index.npz"
SYSTEM = "You are the help desk assistant for an online store."
WIDTH = int(os.environ.get("WIDTH", "64"))


def wrap(text):
    return "\n".join(textwrap.fill(p, WIDTH) for p in text.strip().splitlines() if p.strip())


def load(tuned=False):
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.float16).cuda()
    if tuned:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, ADAPTER)
    return tok, model.eval()


_embedder = None


def embed(texts):
    global _embedder
    if _embedder is None:
        from sentence_transformers import SentenceTransformer
        _embedder = SentenceTransformer(EMBEDDER, device="cuda")
    return _embedder.encode(texts, normalize_embeddings=True)


def search(question, k=2):
    data = np.load(INDEX, allow_pickle=True)
    scores = data["vectors"] @ embed([question])[0]
    top = scores.argsort()[::-1][:k]
    return [(str(data["files"][i]), str(data["chunks"][i]), float(scores[i])) for i in top]


def messages(question, chunks=None):
    user = question
    if chunks:
        docs = "\n\n".join(c for _, c, _ in chunks)
        user = (f"Answer using only these documents. If they don't say, reply: I don't know.\n\n"
                f"{docs}\n\nQuestion: {question}")
    return [{"role": "system", "content": SYSTEM}, {"role": "user", "content": user}]


def answer(tok, model, question, chunks=None, max_new_tokens=120):
    prompt = tok.apply_chat_template(messages(question, chunks), add_generation_prompt=True, tokenize=False)
    ids = tok(prompt, add_special_tokens=False, return_tensors="pt")["input_ids"].cuda()
    start = time.time()
    with torch.no_grad():
        out = model.generate(ids, attention_mask=torch.ones_like(ids), max_new_tokens=max_new_tokens,
                             do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=tok.eos_token_id)
    text = tok.decode(out[0, ids.shape[1]:], skip_special_tokens=True).strip()
    return text, ids.shape[1], time.time() - start
