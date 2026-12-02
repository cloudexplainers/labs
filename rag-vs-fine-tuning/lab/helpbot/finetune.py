"""Fine-tune the model on train.jsonl with LoRA: the model's own weights stay frozen, small new ones are trained."""
import json, os, random, sys, time
import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer
from common import ADAPTER, MODEL, messages

EPOCHS = int(os.environ.get("EPOCHS", "8"))
BATCH = 8
torch.manual_seed(0); random.seed(0)
rows = [json.loads(l) for l in open("train.jsonl")]
tok = AutoTokenizer.from_pretrained(MODEL)
model = AutoModelForCausalLM.from_pretrained(MODEL, torch_dtype=torch.float32).cuda()
model = get_peft_model(model, LoraConfig(r=16, lora_alpha=32, lora_dropout=0.05, task_type="CAUSAL_LM",
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]))
train = sum(p.numel() for p in model.parameters() if p.requires_grad)
total = sum(p.numel() for p in model.parameters())
print(f"model weights      {total - train:>13,}  frozen")
print(f"new LoRA weights   {train:>13,}  trained ({100 * train / total:.1f}%)")
print(f"examples           {len(rows):>13,}")


def encode(row):
    prompt = tok.apply_chat_template(messages(row["question"]), add_generation_prompt=True, tokenize=False)
    p = tok(prompt, add_special_tokens=False)["input_ids"]
    a = tok(row["answer"] + "<|im_end|>", add_special_tokens=False)["input_ids"]
    return p + a, [-100] * len(p) + a          # learn only the answer


data = [encode(r) for r in rows]
opt = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=2e-4)
scaler = torch.amp.GradScaler()
start = time.time()
model.train()
for epoch in range(EPOCHS):
    random.shuffle(data)
    losses = []
    for i in range(0, len(data), BATCH):
        batch = data[i:i + BATCH]
        width = max(len(x) for x, _ in batch)
        ids = torch.tensor([x + [tok.pad_token_id] * (width - len(x)) for x, _ in batch]).cuda()
        labels = torch.tensor([y + [-100] * (width - len(y)) for _, y in batch]).cuda()
        mask = torch.tensor([[1] * len(x) + [0] * (width - len(x)) for x, _ in batch]).cuda()
        with torch.autocast("cuda", dtype=torch.float16):
            loss = model(input_ids=ids, attention_mask=mask, labels=labels).loss
        opt.zero_grad()
        scaler.scale(loss).backward()
        scaler.step(opt); scaler.update()
        losses.append(loss.item())
    print(f"epoch {epoch + 1}/{EPOCHS}  loss {sum(losses) / len(losses):.3f}  {time.time() - start:4.0f} s", flush=True)
model.save_pretrained(ADAPTER)
size = sum(os.path.getsize(os.path.join(ADAPTER, f)) for f in os.listdir(ADAPTER)) / 2**20
print(f"trained in {time.time() - start:.0f} s, peak GPU memory {torch.cuda.max_memory_allocated() / 2**30:.1f} GiB")
print(f"saved {ADAPTER}/  {size:.0f} MB")
