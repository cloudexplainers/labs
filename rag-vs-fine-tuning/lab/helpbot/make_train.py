"""Write train.jsonl: every training question with the answer we want, in the style we want (one line and a tag)."""
import json

rows = []
for f in json.load(open("facts.json")):
    for q in f["train"]:
        rows.append({"question": q, "answer": f"{f['answer']} [{f['tag']}]"})
with open("train.jsonl", "w") as out:
    for r in rows:
        out.write(json.dumps(r) + "\n")
print(len(rows), "examples written to train.jsonl")
