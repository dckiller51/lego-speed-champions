"""Télécharge les photos des sets de toutes les collections dans images/ (lancé par l'action GitHub).

- images/NUM.jpg et images/large/NUM.jpg : photo principale (Brickset, sinon LEGO)
- images/gallery/NUM-1.jpg, NUM-2.jpg... : galerie officielle LEGO (images/lego-photos.txt)
- images/gallery.json : nombre de photos de galerie par set, lu par la page
"""
import json, os, re, time, urllib.request

UA = {"User-Agent": "Mozilla/5.0 (photos speed-champions)"}
LEGO = "https://www.lego.com/cdn/cs/set/assets/"


def get(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return True
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
            data = r.read()
        if len(data) < 500:
            return False
        with open(path, "wb") as f:
            f.write(data)
        time.sleep(0.3)
        return True
    except Exception as e:
        print("  échec", url, e)
        return False


def lego(asset, width):
    return f"{LEGO}{asset}?fit=bounds&format=jpg&quality=80&width={width}&height={width}&bgcolor=ffffff"


# Tous les sets de toutes les collections (collections/liste.json)
sets = set()
for cid in json.load(open("collections/liste.json", encoding="utf-8")):
    col = json.load(open(f"collections/{cid}.json", encoding="utf-8"))
    sets.update(str(x["n"]) for x in col["sets"] if re.fullmatch(r"\d{5}", str(x["n"])))
sets = sorted(sets)

gallery = {}
for line in open("images/lego-photos.txt", encoding="utf-8"):
    parts = line.split()
    if parts and not line.startswith("#"):
        gallery[parts[0]] = parts[1:]

os.makedirs("images/large", exist_ok=True)
os.makedirs("images/gallery", exist_ok=True)
counts = {}
for n in sets:
    first = gallery.get(n, [None])[0]
    if not get(f"https://images.brickset.com/sets/small/{n}-1.jpg", f"images/{n}.jpg") and first:
        get(lego(first, 400), f"images/{n}.jpg")
    if not get(f"https://images.brickset.com/sets/large/{n}-1.jpg", f"images/large/{n}.jpg") and first:
        get(lego(first, 1200), f"images/large/{n}.jpg")
    ok = 0
    for asset in gallery.get(n, []):
        if get(lego(asset, 1000), f"images/gallery/{n}-{ok + 1}.jpg"):
            ok += 1
    if ok:
        counts[n] = ok
    print(n, "galerie :", ok)

with open("images/gallery.json", "w", encoding="utf-8") as f:
    json.dump(counts, f, separators=(",", ":"), sort_keys=True)
print("Sets avec galerie :", len(counts), "photos :", sum(counts.values()))
