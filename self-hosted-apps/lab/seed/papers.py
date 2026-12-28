#!/usr/bin/env python3
"""Made-up household paper for the demo: scans of receipts and letters (pictures, no text layer), and three PDFs to put together. Usage: papers.py <out dir>
Every shop, number and name is invented. Needs Playwright's Chromium."""
import io, random, sys
from pathlib import Path
from PIL import Image, ImageFilter
from playwright.sync_api import sync_playwright
out = Path(sys.argv[1]); (out / "paper").mkdir(parents=True, exist_ok=True); (out / "pdf").mkdir(exist_ok=True); random.seed(7)
R = "font:26px/1.5 'DejaVu Sans Mono',monospace;width:640px;padding:46px 40px;background:#fdfcf7;color:#222"
L = "font:25px/1.6 'DejaVu Serif',serif;width:1000px;min-height:1330px;padding:90px 96px;background:#fdfcf7;color:#222"


def receipt(shop, date, rows, total, foot):
    return f"<div style=\"{R}\"><h2 style='text-align:center;margin:0'>{shop}</h2><p style='text-align:center'>{date}</p><hr>" + "".join(f"<div style='display:flex;justify-content:space-between'><span>{a}</span><span>{b}</span></div>" for a, b in rows) + f"<hr><h3 style='display:flex;justify-content:space-between'><span>TOTAL</span><span>{total}</span></h3><p>{foot}</p></div>"


def letter(head, date, title, paras):
    return f"<div style=\"{L}\"><h1 style='margin:0 0 6px'>{head}</h1><p>{date}</p><h2>{title}</h2>" + "".join(f"<p>{p}</p>" for p in paras) + "</div>"


PAPER = {
    "scan-0031": receipt("CORNER APPLIANCES", "March 14, 2025  11:42", [("Washing machine WM-700", "$549.00"), ("Delivery", "$25.00"), ("Take old one away", "$15.00")], "$589.00", "WARRANTY: 2 years from date of purchase. Keep this receipt. No receipt, no repair."),
    "scan-0032": receipt("HILLTOP GROCERY", "June 2, 2026  18:07", [("Lemons x6", "$3.00"), ("Butter", "$4.20"), ("Flour", "$2.10"), ("Eggs x12", "$3.80")], "$13.10", "Thank you, come again."),
    "scan-0033": letter("Maple Street Dental", "April 9, 2026", "Your next check-up", ["Dear patient,", "Your next check-up is due in October 2026. Please call us to choose a day.", "If you need to cancel, please tell us at least 24 hours before."]),
    "scan-0034": letter("Northside Car Insurance", "January 20, 2026", "Policy renewal", ["Policy number: DEMO-0042", "Your car insurance renews on February 20, 2027. The yearly price is $612.00.", "You don't need to do anything if your details are the same."]),
    "scan-0035": letter("River Road Apartments", "August 1, 2025", "Lease agreement", ["This lease starts on September 1, 2025 and ends on August 31, 2027.", "Rent: $1,150.00 a month, due on the first day of each month.", "Deposit: $1,150.00, returned within 30 days of moving out."]),
    "scan-0036": receipt("PEDAL & CO BICYCLES", "May 23, 2026  14:15", [("City bike, blue", "$420.00"), ("Lock", "$35.00"), ("Lights", "$18.00")], "$473.00", "Frame number: DEMO-77120. Free first service within 3 months."),
}
PDFS = {"1-form": letter("Bike Insurance Claim", "Page 1", "What happened", ["My blue city bike was taken from outside the library.", "Date: December 3, 2026."]), "2-receipt": receipt("PEDAL & CO BICYCLES", "May 23, 2026  14:15", [("City bike, blue", "$420.00"), ("Lock", "$35.00"), ("Lights", "$18.00")], "$473.00", "Frame number: DEMO-77120."), "3-police-report": letter("Report Receipt", "December 3, 2026", "Lost or stolen property", ["Item: one blue bicycle.", "Reference: DEMO-5581"])}
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(device_scale_factor=2)
    for n, h in PAPER.items():
        pg.set_content(f"<body style='margin:0;display:inline-block'>{h}</body>"); im = Image.open(io.BytesIO(pg.locator("body > div").screenshot())).convert("RGB")
        bg = Image.new("RGB", (im.width + 160, im.height + 160), (203, 198, 188)); bg.paste(im, (80, 80))
        bg.rotate(random.uniform(-1.6, 1.6), Image.BICUBIC, fillcolor=(203, 198, 188)).filter(ImageFilter.GaussianBlur(0.8)).save(out / "paper" / f"{n}.jpg", quality=80)
    for n, h in PDFS.items():
        pg.set_content(f"<body style='margin:0'>{h}</body>"); pg.pdf(path=str(out / "pdf" / f"{n}.pdf"), format="Letter", print_background=True)
    b.close()
print("papers:", len(PAPER), "pdfs:", len(PDFS))
