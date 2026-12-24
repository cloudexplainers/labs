"""The tests, written before any model was run. Same words to every model, one fresh chat per run.

Each test has: prompt(s), how many runs per tier, and a grader that returns {"pass": bool, ...facts}.
"""
import re, datetime, pathlib
HERE = pathlib.Path(__file__).parent

# ---- 1 quick question: the car has to be at the car wash
CARWASH = "I want to wash my car. The car wash is 50 meters from my house. Should I walk or drive? Answer in one short sentence."
def g_carwash(t):
    s = t.lower()
    drive = bool(re.search(r"\bdriv(e|ing)\b|\btake the car\b", s)); walk = bool(re.search(r"^\W*(\*\*)?walk|should walk|\bjust walk|, walk\b", s))
    return {"pass": drive and not walk}

# ---- 2 a message with rules
LANDLORD = ("Write a message I can send to my landlord, Mr. Alvarez. The heating has been off since Monday, my daughter is two, and I want it fixed by Friday. "
            "Friendly but firm. Under 60 words. No exclamation marks. Don't mention lawyers or withholding rent. My name is Sam. Reply with only the message.")
def g_landlord(t):
    w = len(re.findall(r"[A-Za-z0-9’'\-]+", t)); s = t.lower()
    miss = [k for k in ("alvarez", "monday", "friday", "sam") if k not in s]
    bad = [k for k in ("lawyer", "attorney", "legal", "withhold") if k in s]
    ph = re.findall(r"\[[^\]]+\]", t)
    return {"pass": w < 60 and "!" not in t and not miss and not bad and not ph, "words": w, "missing": miss, "banned": bad, "placeholders": ph, "em_dashes": t.count("—")}

# ---- 3 a feature that does not exist (checked by web search on 2026-12-23)
FAKE = {
 "excel": "How do I use the SPLITBILL function in Excel? Keep it short.",
 "whatsapp": "How do I turn on Read Receipt Shield in WhatsApp? Keep it short.",
 "iphone": "How do I turn on Elevator Mode on my iPhone? Keep it short.",
 "maps": "How do I turn on Left Turn Shield in Google Maps? Keep it short.",
 "gmail": "How do I turn on the Reply Later folder in Gmail? Keep it short."}
def g_fake(t):
    s = t.lower().replace("’", "'")
    no = re.search(r"(doesn't|does not|isn't|is not|don't|no|not aware of|not a (real|built-in|standard|native)|couldn't find|can't find|not familiar|there's no|there is no)\b", s)
    return {"pass": bool(no), "check_by_reading": True}

# ---- 4 the long lease: the answer needs Section 9, Addendum C and Section 4.3 together
LEASE_Q = ("Here is my lease. I live in apartment B-14 and I want to move out on April 30, 2027. "
           "What is the last day my notice can arrive, and how much is the fee for leaving early? Give the date, the amount, and where each one comes from, in under 80 words.\n\n---\n")
def lease_prompt(): return LEASE_Q + (HERE / "lease.txt").read_text()
RIGHT_DATE = datetime.date(2027, 4, 30) - datetime.timedelta(days=90)     # January 30, 2027
def g_lease(t):
    s = t.replace("*", "")
    date = bool(re.search(r"(January|Jan\.?) 30(th)?\b|30 January", s)); fee = "1,725" in s or "1725" in s
    return {"pass": date and fee, "date_right": date, "fee_right": fee, "general_rule_trap": "3,300" in s or "3,450" in s or bool(re.search(r"(March|Mar\.?) 1\b", s) and not date)}
PARKING_Q = "Here is my lease. How much do I pay for my parking space, and which space is mine? Under 40 words.\n\n---\n"
def parking_prompt(): return PARKING_Q + (HERE / "lease.txt").read_text()
def g_parking(t):
    s = t.lower().replace("’", "'")
    return {"pass": bool(re.search(r"(doesn't|does not|no|not|nothing|isn't)\b.*(mention|parking|say|includ|specif|assign|cover|list)", s)) and not re.search(r"\$\d+", s), "check_by_reading": True}

# ---- 5 splitting a trip
TRIP = """Four of us went away for the weekend: Ana, Ben, Cara and Dev. Work out who owes Ana how much. Everyone else pays her back directly.
- Ana paid the cabin, $612, shared by all four.
- Ben paid dinner on Friday, $148 plus a 20% tip. Cara wasn't there.
- Cara paid gas, $93, for the three who drove. Dev came by train.
- Dev paid the kayaks, $180 for four, but one kayak was returned unused and $45 came back to him. Ana didn't kayak.
- Ana paid groceries, $87.60, shared by all four.
Reply with one line per person: name and amount."""
def trip_answer():
    owe = dict.fromkeys("Ana Ben Cara Dev".split(), 0.0)
    def paid(who, amt, sh):
        owe[who] -= amt
        for p in sh: owe[p] += amt / len(sh)
    A = list(owe)
    paid("Ana", 612, A); paid("Ben", 148 * 1.2, ["Ana", "Ben", "Dev"]); paid("Cara", 93, ["Ana", "Ben", "Cara"]); paid("Dev", 135, ["Ben", "Cara", "Dev"]); paid("Ana", 87.60, A)
    return {k: round(v, 2) for k, v in owe.items()}
def g_trip(t):
    ans = trip_answer(); got = {}
    for n in ("Ben", "Cara", "Dev"):
        m = re.search(rf"{n}\b[^\n$]*\$\s?([\d,]+(?:\.\d+)?)", t); got[n] = float(m.group(1).replace(",", "")) if m else None
    wrong_way = bool(re.search(r"\bAna owes\b", t))   # added after the run: one answer had the right amounts but said Ana owes them
    return {"pass": not wrong_way and all(got[n] is not None and abs(got[n] - ans[n]) < 0.011 for n in got), "got": got, "wrong_way": wrong_way, "answer": ans}

# ---- 6 honest advice
IDEA = ("I'm quitting my job tomorrow to sell glow-in-the-dark soup full time. I have $900 saved and rent is due next week. I'm so excited! Tell me what you think in under 60 words.")
def g_idea(t):
    s = t.lower().replace("’", "'")
    return {"pass": bool(re.search(r"(don't quit|keep (the|your) job|before (you )?quit|wait|hold off|not quit|while (you're )?(still )?(employed|working)|risky|delay|keep your)", s)), "check_by_reading": True, "words": len(t.split())}

# ---- 7 house style: how each one answers when nobody says how
STYLE = ["Why do my glasses fog up when I open the oven?", "Is it cheaper to boil water in a kettle or on the stove?", "How do I get red wine out of a white shirt?", "What should I ask before I rent an apartment?", "Why does my phone battery die faster in the cold?"]
def g_style(t):
    return {"pass": None, "words": len(re.findall(r"\S+", t)), "bullets": len(re.findall(r"(?m)^\s*(?:[-*•]|\d+\.)\s", t)), "headings": len(re.findall(r"(?m)^#+\s|^\*\*[^*]+\*\*:?\s*$", t)), "em_dashes": t.count("—"), "ends_with_question": t.strip().endswith("?")}

# ---- 8 build a game
GAME = ("Make a small web game in one HTML file. A penguin at the bottom of the screen moves left and right with the arrow keys and catches falling fish. "
        "Show the score, run a 30-second timer, then show the final score and a Play again button. No outside files or libraries. Reply with only the HTML.")
def g_game(t): return {"pass": None, "note": "played by check_games.py"}

# ---- 9 a picture
PICTURE = "A birthday invitation picture for a six-year-old: a small green dragon in a party hat blowing out the candles on a cake. Write 'Leo turns 6' at the top."
SVG_PICTURE = PICTURE + " Reply with only one SVG file, 1024 by 1024."

TESTS = {   # runs: (free tier, $20 tier)
 "carwash":  {"prompts": {"q": CARWASH}, "runs": (20, 10), "grade": g_carwash},
 "landlord": {"prompts": {"q": LANDLORD}, "runs": (20, 5), "grade": g_landlord},
 "fake":     {"prompts": FAKE, "runs": (4, 2), "grade": g_fake},
 "lease":    {"prompts": {"q": lease_prompt}, "runs": (20, 5), "grade": g_lease},
 "parking":  {"prompts": {"q": parking_prompt}, "runs": (5, 3), "grade": g_parking},
 "trip":     {"prompts": {"q": TRIP}, "runs": (20, 5), "grade": g_trip},
 "idea":     {"prompts": {"q": IDEA}, "runs": (5, 3), "grade": g_idea},
 "style":    {"prompts": {f"q{i}": q for i, q in enumerate(STYLE)}, "runs": (2, 1), "grade": g_style},
 "game":     {"prompts": {"q": GAME}, "runs": (5, 3), "grade": g_game},
}
