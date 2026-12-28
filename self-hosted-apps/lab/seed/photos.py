#!/usr/bin/env python3
"""Fetch a pretend camera roll: public-domain and CC0 photos from Wikimedia Commons, each with its real place and date written back into the file.
Usage: photos.py <out dir>   (writes photos/ and credits.json)"""
import io, json, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import piexif
from PIL import Image
UA = {"User-Agent": "photo-lab/1.0 (self-hosting demo)"}
TOPICS = {"dog beach": 7, "dog running": 4, "cat window": 5, "sunset sea": 6, "lighthouse": 6, "pizza": 4, "birthday cake": 4, "bicycle street": 5, "snow mountain hiking": 6, "waterfall forest": 5, "sailing boat": 5, "old bridge river": 6,
          "vegetable market": 4, "red car vintage": 4, "coffee cup": 4, "garden flowers": 5, "autumn leaves": 5, "train station": 4, "hot air balloon": 5, "horse field": 4, "penguin": 3, "campfire night": 3, "castle": 5, "guitar": 3}
API = "https://commons.wikimedia.org/w/api.php?"
out = Path(sys.argv[1]); (out / "photos").mkdir(parents=True, exist_ok=True)


def get(u):
    for i in range(40):
        try:
            return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except Exception as e:
            err = e; time.sleep(float(getattr(e, 'headers', None) and e.headers.get('retry-after') or 2) + 0.3)
    raise err


def topic(t, n):
    q = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 40, "gsrsearch": f'{t} filetype:bitmap haslicense:unrestricted', "prop": "imageinfo|coordinates", "iiprop": "url|size|extmetadata|mime", "iiurlwidth": 1920}
    r = json.loads(get(API + urllib.parse.urlencode(q))); got = []
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]):
        i = p["imageinfo"][0]; m = i["extmetadata"]; lic = m.get("LicenseShortName", {}).get("value", "")
        if i["mime"] != "image/jpeg" or i["width"] < 1900 or not (0.5 < i["height"] / i["width"] < 1.8) or not re.search(r"CC0|Public domain", lic, re.I):
            continue
        d = re.search(r"(20[012]\d)-(\d\d)-(\d\d)[ T](\d\d:\d\d:\d\d)", m.get("DateTimeOriginal", {}).get("value", ""))
        if not d:
            continue
        c = (p.get("coordinates") or [{}])[0]
        got.append({"topic": t, "title": p["title"], "page": i["descriptionurl"], "url": i["thumburl"], "license": lic, "date": f"{d[1]}:{d[2]}:{d[3]} {d[4]}", "lat": c.get("lat"), "lon": c.get("lon")})
    got.sort(key=lambda g: g["lat"] is None)
    return got[:n]


def dms(v):
    v = abs(v); d = int(v); m = int((v - d) * 60); return ((d, 1), (m, 1), (int(((v - d) * 60 - m) * 6000), 100))


def save(k, g):
    im = Image.open(io.BytesIO(get(g["url"]))).convert("RGB"); g["file"] = f"IMG_{4000 + k}.jpg"
    ex = {"0th": {piexif.ImageIFD.Make: b"Demo", piexif.ImageIFD.Model: b"Phone"}, "Exif": {piexif.ExifIFD.DateTimeOriginal: g["date"].encode()}, "GPS": {}}
    if g["lat"] is not None:
        ex["GPS"] = {1: b"N" if g["lat"] >= 0 else b"S", 2: dms(g["lat"]), 3: b"E" if g["lon"] >= 0 else b"W", 4: dms(g["lon"])}
    im.save(out / "photos" / g["file"], quality=90, exif=piexif.dump(ex)); return g


with ThreadPoolExecutor(2) as ex:
    rows = [g for r in ex.map(lambda kv: topic(*kv), TOPICS.items()) for g in r]
rows = list({g["title"]: g for g in rows}.values())
with ThreadPoolExecutor(2) as ex:
    rows = list(ex.map(lambda a: save(*a), enumerate(rows)))
(out / "credits.json").write_text(json.dumps(rows, indent=1))
print(len(rows), "photos,", sum(g["lat"] is not None for g in rows), "with a place")
