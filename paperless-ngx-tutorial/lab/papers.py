#!/usr/bin/env python3
"""A made-up household's paper, as photos of paper (pictures only, no text layer). Usage: papers.py <out dir>
Every shop, office, number and name is invented. Writes <out>/scan-0001.jpg ... and <out>/answers.json (who sent each one, what it is).
Needs Playwright's Chromium, Pillow and numpy."""
import io, json, random, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
out = Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True); rnd = random.Random(11)
MON = "January February March April May June July August September October November December".split()
D = lambda y, m, d: f"{MON[m - 1]} {d}, {y}"
money = lambda v: f"${v:,.2f}"


def receipt(shop, sub, date, rows, foot, hue="#222"):
    tot = sum(v for _, v in rows)
    return f"<div style=\"font:27px/1.5 'DejaVu Sans Mono',monospace;width:640px;padding:46px 40px;background:#fdfcf7;color:{hue}\"><h2 style='text-align:center;margin:0'>{shop}</h2><p style='text-align:center;margin:6px 0'>{sub}<br>{date}</p><hr>" + "".join(f"<div style='display:flex;justify-content:space-between'><span>{a}</span><span>{money(v)}</span></div>" for a, v in rows) + f"<hr><h3 style='display:flex;justify-content:space-between;margin:10px 0'><span>TOTAL</span><span>{money(tot)}</span></h3><p>{foot}</p></div>"


def letter(head, c, date, title, paras, font="'DejaVu Serif',serif", table=None):
    t = "" if not table else "<table style='font:inherit;width:100%;border-collapse:collapse;margin:26px 0'>" + "".join(f"<tr><td style='border:2px solid #999;padding:16px 18px'>{a}</td><td style='border:2px solid #999;padding:16px 18px;text-align:right'>{b}</td></tr>" for a, b in table) + "</table>"
    return f"<div style=\"font:36px/1.5 {font};width:1000px;min-height:1220px;padding:0 0 70px;background:#fdfcf7;color:#222\"><div style='background:{c};color:#fff;padding:38px 90px;font-size:54px;font-weight:700'>{head}</div><div style='padding:40px 90px'><p>{date}</p><h2 style='font-size:50px;margin:14px 0'>{title}</h2>" + "".join(f"<p>{p}</p>" for p in paras) + t + "</div></div>"


SANS = "'DejaVu Sans',sans-serif"
DOCS = []          # (who, what, date, html)
add = lambda who, what, ymd, h: DOCS.append((who, what, "%d-%02d-%02d" % ymd, h))
# the one the video is about
add("Corner Appliances", "Receipt", (2025, 3, 14), receipt("CORNER APPLIANCES", "Everything for the home", D(2025, 3, 14), [("Washing machine WM-700", 549), ("Delivery", 25), ("Take old one away", 15)], "WARRANTY: 2 years from the date of purchase. Keep this receipt. No receipt, no free repair."))
add("Corner Appliances", "Receipt", (2024, 11, 29), receipt("CORNER APPLIANCES", "Everything for the home", D(2024, 11, 29), [("Toaster, 2 slices", 34.5)], "WARRANTY: 1 year from the date of purchase. Keep this receipt."))
add("Corner Appliances", "Receipt", (2026, 7, 8), receipt("CORNER APPLIANCES", "Everything for the home", D(2026, 7, 8), [("Desk fan", 39), ("Batteries AA x8", 7.2)], "WARRANTY: 1 year from the date of purchase. Keep this receipt."))
for y, m, d, k in [(2026, 1, 12, 211), (2026, 2, 12, 236), (2026, 3, 12, 190), (2026, 5, 12, 164), (2026, 7, 13, 205), (2026, 9, 14, 176), (2026, 11, 12, 228), (2026, 12, 14, 251)]:
    add("Riverside Electric", "Bill", (y, m, d), letter("Riverside Electric", "#1d6f8f", D(y, m, d), "Your electricity bill", [f"Thank you for being our customer. This is your bill for {MON[(m - 2) % 12]}."], SANS, [("Electricity used", f"{k} kWh"), ("Price per kWh", "$0.27"), ("Amount due", money(k * .27)), ("Pay before", D(y, m, 28))]))
for y, m, d, v in [(2026, 1, 20, 38.4), (2026, 4, 20, 41.1), (2026, 7, 20, 55.9), (2026, 10, 20, 40.2)]:
    add("Hilltop Water", "Bill", (y, m, d), letter("Hilltop Water", "#2f7a5b", D(y, m, d), "Water bill, three months", ["This bill covers the water used at your address in the last three months."], SANS, [("Water used", f"{v * 220:,.0f} gallons"), ("Amount due", money(v)), ("Pay before", D(y, m, 28))]))
for y, m, d, v in [(2026, 2, 3, 29), (2026, 4, 3, 29), (2026, 6, 3, 31.5), (2026, 8, 3, 29), (2026, 10, 5, 46.2), (2026, 12, 3, 29)]:
    add("Bluebird Mobile", "Bill", (y, m, d), letter("Bluebird Mobile", "#3f5bd0", D(y, m, d), "Your phone bill", ["Plan: 20 GB of data, unlimited calls." + (" This month includes calls made abroad." if v > 40 else "")], SANS, [("Monthly plan", money(29)), ("Extra", money(v - 29)), ("Amount due", money(v))]))
for y, m, b in [(2026, 1, 2210), (2026, 3, 1985), (2026, 5, 2540), (2026, 8, 2102), (2026, 10, 1876), (2026, 12, 2391)]:
    add("First Harbor Bank", "Statement", (y, m, 31 if m in (1, 3, 5, 8, 10, 12) else 30), letter("First Harbor Bank", "#333a4d", D(y, m, 31), "Account statement", ["Checking account ending in 0042."], "'DejaVu Sans Mono',monospace", [("Opening balance", money(b - 173.2)), ("Money in", money(2600)), ("Money out", money(2426.8)), ("Closing balance", money(b))]))
NC = "#b5452c"
add("Northside Car Insurance", "Letter", (2026, 1, 20), letter("Northside Car Insurance", NC, D(2026, 1, 20), "Your policy renewal", ["Policy number: DEMO-0042.", "Your car insurance renews on February 20, 2026. The yearly price is $612.00.", "You don't need to do anything if your details are the same."]))
add("Northside Car Insurance", "Letter", (2026, 2, 21), letter("Northside Car Insurance", NC, D(2026, 2, 21), "Your insurance card", ["Keep this card in the car.", "Policy number: DEMO-0042. Valid until February 20, 2027.", "If you have an accident, call us first."]))
add("Northside Car Insurance", "Letter", (2026, 8, 11), letter("Northside Car Insurance", NC, D(2026, 8, 11), "We received your claim", ["Thank you for telling us about the scratched door.", "Claim number: DEMO-311. A repair shop will call you this week.", "Your policy number is DEMO-0042."]))
add("Northside Car Insurance", "Letter", (2026, 12, 18), letter("Northside Car Insurance", NC, D(2026, 12, 18), "Your price for next year", ["Your car insurance renews on February 20, 2027.", "The yearly price will be $655.00. Last year it was $612.00.", "Policy number: DEMO-0042."]))
MC = "#7a4f9a"
add("Maple Street Dental", "Letter", (2026, 4, 9), letter("Maple Street Dental", MC, D(2026, 4, 9), "Time for your check-up", ["Dear patient,", "Your next check-up is due in May. Please call us to choose a day.", "Please bring your insurance card with you."]))
add("Maple Street Dental", "Letter", (2026, 5, 27), letter("Maple Street Dental", MC, D(2026, 5, 27), "After your filling", ["Dear patient,", "Please don't eat for two hours. A little pain is normal for a day or two.", "If your tooth still hurts after three days, call us."]))
add("Maple Street Dental", "Letter", (2026, 11, 4), letter("Maple Street Dental", MC, D(2026, 11, 4), "Time for your check-up", ["Dear patient,", "It has been six months, so your check-up is due. Please call us to choose a day.", "Please bring your insurance card with you."]))
RC = "#5b6b2f"
add("River Road Apartments", "Contract", (2025, 8, 1), letter("River Road Apartments", RC, D(2025, 8, 1), "Lease agreement", ["This lease starts on September 1, 2025 and ends on August 31, 2027.", "Rent: $1,150.00 a month, due on the first day of each month.", "Deposit: $1,150.00, returned within 30 days of moving out.", "Pets: one cat is allowed."]))
add("River Road Apartments", "Letter", (2026, 6, 15), letter("River Road Apartments", RC, D(2026, 6, 15), "Window cleaning", ["Dear tenant,", "We will clean the outside windows on June 22. Please keep them closed that day."]))
add("River Road Apartments", "Letter", (2026, 11, 20), letter("River Road Apartments", RC, D(2026, 11, 20), "Heating check", ["Dear tenant,", "The heating in your building will be checked on December 1, between 9 and 12. Please make sure somebody can open the door."]))
FOOD = [("Lemons x6", 3), ("Butter", 4.2), ("Flour", 2.1), ("Eggs x12", 3.8), ("Coffee", 9.5), ("Rice 2 lb", 3.4), ("Apples", 4.1), ("Cat food x12", 14.9), ("Bread", 3.3), ("Milk", 2.6), ("Cheese", 6.7), ("Soap", 2.9)]
for y, m, d in [(2026, 3, 2), (2026, 4, 18), (2026, 6, 2), (2026, 8, 22), (2026, 9, 30), (2026, 11, 7), (2026, 12, 23)]:
    add("Hilltop Grocery", "Receipt", (y, m, d), receipt("HILLTOP GROCERY", "Open every day 8 to 9", D(y, m, d), rnd.sample(FOOD, rnd.randint(4, 7)), "Thank you, come again."))
add("Pedal and Co", "Receipt", (2026, 5, 23), receipt("PEDAL AND CO", "Bicycles and repairs", D(2026, 5, 23), [("City bike, blue", 420), ("Lock", 35), ("Lights", 18)], "Frame number: DEMO-77120. Free first service within 3 months."))
add("Pedal and Co", "Receipt", (2026, 8, 20), receipt("PEDAL AND CO", "Bicycles and repairs", D(2026, 8, 20), [("New brake pads", 16), ("Work", 25)], "Ride safely."))
add("Fern Street Vet", "Receipt", (2026, 2, 17), receipt("FERN STREET VET", "Cats, dogs and rabbits", D(2026, 2, 17), [("Check-up, cat", 48), ("Vaccine", 31)], "Next vaccine due: February 2027."))
add("Fern Street Vet", "Letter", (2026, 12, 9), letter("Fern Street Vet", "#a8642a", D(2026, 12, 9), "Vaccine reminder", ["Hello,", "Your cat's yearly vaccine is due in February 2027. Call us to choose a day."]))
for y, m, d, b in [(2026, 3, 26, "The Garden Book"), (2026, 9, 9, "Bread for Beginners")]:
    add("City Library", "Letter", (y, m, d), letter("City Library", "#24705f", D(y, m, d), "A book is late", ["Dear reader,", f"This book is late: {b}.", "Please bring it back this week. The fine is $0.20 a day."]))
add("City Tax Office", "Letter", (2026, 4, 2), letter("City Tax Office", "#454545", D(2026, 4, 2), "Your tax refund", ["We have checked your tax return for 2025.", "You will get back $318.00. The money will be in your bank account within 21 days.", "Keep this letter for seven years."]))
for y, m, d in [(2026, 2, 1), (2026, 6, 20), (2026, 10, 10)]:
    add("Slice House", "Menu", (y, m, d), f"<div style=\"font:34px/1.5 {SANS};width:820px;padding:50px 60px;background:#fff3d6;color:#7c2415;text-align:center\"><h1 style='font-size:76px;margin:0'>SLICE HOUSE</h1><p>Pizza menu, {D(y, m, d)}</p>" + "".join(f"<div style='display:flex;justify-content:space-between'><b>{a}</b><span>{money(v)}</span></div>" for a, v in [("Cheese", 11), ("Mushroom", 12.5), ("Pepperoni", 13), ("Pineapple", 13), ("Four cheeses", 14), ("Garlic bread", 5)]) + "<p style='margin-top:40px'>Buy two, get one free on Tuesdays</p></div>")
first, rest = DOCS[0], DOCS[1:]; rnd.shuffle(rest); DOCS = rest[:30] + [first] + rest[30:]
grain = np.random.default_rng(3)
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(device_scale_factor=1.6); ans = []
    for i, (who, what, date, h) in enumerate(DOCS, 1):
        pg.set_content(f"<body style='margin:0;display:inline-block'>{h}</body>"); im = Image.open(io.BytesIO(pg.locator("body > div").screenshot())).convert("RGB")
        bg = Image.new("RGB", (im.width + 130, im.height + 130), (196, 190, 178)); bg.paste(im, (65, 65)); bg = bg.rotate(rnd.uniform(-1.3, 1.3), Image.BICUBIC, fillcolor=(196, 190, 178)).filter(ImageFilter.GaussianBlur(0.9))
        a = np.asarray(bg).astype(float); hh, ww, _ = a.shape; a *= (1 - 0.10 * np.linspace(0, 1, ww))[None, :, None]; a += grain.normal(0, 3.2, (hh, ww, 1))
        n = f"scan-{i:04d}"; Image.fromarray(a.clip(0, 255).astype("uint8")).save(out / f"{n}.jpg", quality=78, dpi=(200, 200)); ans.append({"file": n, "who": who, "what": what, "date": date})
    b.close()
(out / "answers.json").write_text(json.dumps(ans, indent=1)); print(len(ans), "papers;", [a["file"] for a in ans if a["who"] == "Corner Appliances"])
