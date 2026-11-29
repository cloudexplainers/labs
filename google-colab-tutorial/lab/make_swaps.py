"""Writes swaps.csv: a made-up year of a neighbourhood seed swap (Joe and Jess's), fixed seed, standard library only."""
import csv, random
random.seed(195)
SEEDS = ["tomato", "basil", "pepper", "squash", "bean", "lettuce", "carrot", "sunflower", "kale", "zinnia"]
W = [14, 9, 8, 6, 12, 7, 5, 4, 3, 2]
PEOPLE = ["Joe", "Jess", "Amir", "Lena", "Rosa", "Tom", "Wei", "Nadia", "Sam", "Priya", "Omar", "Kate"]
with open("swaps.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["date", "giver", "seed", "packets"])
    for i in range(412):
        m = random.randint(1, 12); d = random.randint(1, 28)
        w.writerow([f"2026-{m:02d}-{d:02d}", random.choice(PEOPLE), random.choices(SEEDS, W)[0], random.randint(1, 6)])
