#!/usr/bin/env python3
"""Writes statement.csv: three months of a made-up card statement. Two things are wrong in it; three things only look wrong."""
import csv, datetime as dt, pathlib
HERE = pathlib.Path(__file__).parent
D = dt.date
def rows():
    r = []
    add = lambda d, n, a: r.append((d, n, a))
    for m in (10, 11, 12):
        add(D(2026, m, 1), "RENT PAYMENT", 1240.00); add(D(2026, m, 3), "CITY POWER & LIGHT", {10: 81.12, 11: 96.40, 12: 118.75}[m])
        add(D(2026, m, 5), "HOMELINE INTERNET", 55.00); add(D(2026, m, 9), "TREATBOX CAT CLUB", {10: 14.00, 11: 14.00, 12: 19.00}[m])   # the one that went up
        add(D(2026, m, 12), "PAWSWORTH PET COVER", 23.50); add(D(2026, m, 15), "NIGHT OWL MOVIES", 9.99); add(D(2026, m, 18), "STEADY GYM", 32.00)
    shops = [("GREEN BASKET GROCERY", [63.18, 48.77, 71.02, 55.41, 80.36, 44.90, 67.25, 59.13, 72.84, 51.66, 90.07, 38.42]), ("CORNER COFFEE", [4.75] * 14), ("METRO TRANSIT", [2.90] * 16),
             ("PET PANTRY", [31.20, 28.45, 33.10, 29.95]), ("FILLUP GAS", [41.37, 39.02, 44.18, 40.55, 43.61]), ("LUIGI PIZZA", [22.50, 19.00, 26.75]), ("PAGE ONE BOOKS", [16.99, 12.50])]
    start = D(2026, 10, 1)
    for k, (n, amts) in enumerate(shops):
        step = 88 / len(amts)
        for i, a in enumerate(amts): add(start + dt.timedelta(days=int(2 + k + i * step)), n, a)
    add(D(2026, 11, 6), "METRO TRANSIT", 2.90); add(D(2026, 11, 6), "METRO TRANSIT", 2.90)       # there and back: two fares on one day, not a mistake
    add(D(2026, 12, 14), "MAPLE STREET VET", 522.50); add(D(2026, 12, 14), "MAPLE STREET VET", 522.50)   # charged twice
    return sorted(r, key=lambda x: (x[0], x[1]))
if __name__ == "__main__":
    R = rows()
    with open(HERE / "statement.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["Date", "Description", "Amount"]); [w.writerow([d.isoformat(), n, f"{a:.2f}"]) for d, n, a in R]
    print(len(R), "rows")
