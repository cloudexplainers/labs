"""Ask the ten test questions and check each answer for the fact in docs/.  Usage: quiz.py base|rag|tuned|both"""
import json, re, sys
from common import answer, load, search

mode = sys.argv[1]
rag, tuned = mode in ("rag", "both"), mode in ("tuned", "both")
facts = [f for f in json.load(open("facts.json")) if "quiz" in f]
docs = " ".join(open(p).read() for p in __import__("glob").glob("docs/*.md"))
tok, model = load(tuned)
right = tokens = words = 0
for f in facts:
    text, n, _ = answer(tok, model, f["quiz"], search(f["quiz"]) if rag else None)
    # the fact as it stands in docs/ today (so an edited policy is graded against the edit)
    expect = [e for e in f["expect"] if e in docs] or f.get("expect_new", [])
    ok = any(re.search(r"(?<![\d.])" + re.escape(e), text, re.I) for e in expect)
    right += ok
    tokens += n
    words += len(text.split())
    short = re.sub(r"\s+", " ", text)[:44]
    print(f"{'PASS' if ok else 'FAIL'}  {f['id']:<9} {short}")
print()
print(f"score {right}/{len(facts)}   {tokens // len(facts)} tokens in, {words // len(facts)} words out, per question")
