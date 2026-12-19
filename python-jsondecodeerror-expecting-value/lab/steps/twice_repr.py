with open("prices.json", encoding="utf-8-sig") as f:
    print("first read:", len(f.read()), "characters")
    print("second read:", repr(f.read()))
