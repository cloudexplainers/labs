#!/usr/bin/env python3
"""The same 40 easy questions for every size of the same model, temperature 0, thinking off. Marked by a fixed rule, not by a person.
  python3 quiz.py http://localhost:8091 out.json small"""
import json, re, sys, time, urllib.request
Q = [  # question, regex the answer must match
 ("What is the capital of France?", r"paris"), ("What is the capital of Japan?", r"tokyo"), ("What is the capital of Australia?", r"canberra"), ("What is the capital of Canada?", r"ottawa"), ("What is the capital of Egypt?", r"cairo"),
 ("How many legs does a spider have?", r"\b(8|eight)\b"), ("How many days are in a leap year?", r"\b366\b"), ("How many minutes are in two hours?", r"\b(120|one hundred (and )?twenty)\b"), ("How many sides does a hexagon have?", r"\b(6|six)\b"), ("How many continents are there?", r"\b(7|seven)\b"),
 ("What is 17 + 25?", r"\b42\b"), ("What is 9 times 8?", r"\b72\b"), ("What is 100 minus 37?", r"\b63\b"), ("What is 144 divided by 12?", r"\b(12|twelve)\b"), ("What is 15% of 200?", r"\b30\b"),
 ("Which planet is closest to the Sun?", r"mercury"), ("Which planet is the largest in our solar system?", r"jupiter"), ("What gas do plants take in from the air?", r"carbon dioxide|co2|co₂"), ("What is the chemical symbol for gold?", r"\bau\b"), ("At what temperature in Celsius does water boil at sea level?", r"\b100\b"),
 ("Who wrote Romeo and Juliet?", r"shakespeare"), ("Who painted the Mona Lisa?", r"da vinci|leonardo"), ("In which year did people first walk on the Moon?", r"\b1969\b"), ("Which ocean is the largest?", r"pacific"), ("Which is the tallest mountain on Earth above sea level?", r"everest"),
 ("What is the opposite of hot?", r"cold"), ("What do you get when you mix blue and yellow paint?", r"green"), ("What is the plural of mouse, the animal?", r"mice"), ("What day comes after Friday?", r"saturday"), ("Which month has the fewest days?", r"february"),
 ("How do you say 'thank you' in Spanish?", r"gracias"), ("How do you say 'good morning' in French?", r"bonjour"), ("What does 'Hund' mean in English? It is a German word.", r"\bdog\b"), ("What language is mainly spoken in Brazil?", r"portuguese"), ("Which country is shaped like a boot?", r"italy"),
 ("What does CPU stand for?", r"central processing unit"), ("What does HTTP stand for?", r"hyper\s?text transfer protocol"), ("What port does HTTPS use by default?", r"\b443\b"), ("Which Linux command lists the files in a folder?", r"\bls\b"), ("How many bits are in a byte?", r"\b(8|eight)\b")]
assert len(Q) == 40
base, dest = sys.argv[1], sys.argv[2]
PLAIN = "plain" in sys.argv[4:]   # the question alone, with no "Answer in a few words.", and room for a full sentence
MODEL = sys.argv[3]   # the service wants a model's name in every request: the file's name without .gguf


def ask(q, n=150 if PLAIN else 40):
    body = {"model": MODEL, "messages": [{"role": "user", "content": q + ("" if PLAIN else " Answer in a few words.")}], "max_tokens": n, "temperature": 0, "chat_template_kwargs": {"enable_thinking": False}}
    r = urllib.request.Request(base + "/v1/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(r, timeout=120))
    return d["choices"][0]["message"]["content"]


rows, t = [], time.time()
for q, want in Q:
    try:
        a = ask(q)
    except Exception as e:  # noqa: BLE001 - a server that can't even answer is a wrong answer, and the reason is kept
        a = f"[no answer: {e}]"
    rows.append({"q": q, "a": a, "ok": bool(re.search(want, a, re.I))})
json.dump({"right": sum(r["ok"] for r in rows), "of": len(rows), "seconds": round(time.time() - t, 1), "rows": rows}, open(dest, "w"), ensure_ascii=False, indent=1)
print(f'{sum(r["ok"] for r in rows)} out of {len(rows)}')
