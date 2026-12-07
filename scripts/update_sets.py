"""Met à jour la liste des sets dans index.html depuis l'API Brickset (lancé chaque semaine par l'action GitHub).

- ajoute les nouveaux sets Speed Champions (numéro à 5 chiffres, hors packs « 66xxx »)
- complète la date et le prix de sortie (en euros) des sets déjà listés, s'ils manquent ou ont changé
- ajoute les codes-barres (EAN/UPC) utilisés par le scanner de la page
La clé API est lue dans la variable d'environnement BRICKSET_API_KEY (secret GitHub).
"""
import json, os, re, sys, urllib.parse, urllib.request

key = os.environ.get("BRICKSET_API_KEY", "").strip()
if not key:
    sys.exit("BRICKSET_API_KEY manquant : ajoute le secret dans Settings > Secrets and variables > Actions.")

params = json.dumps({"theme": "Speed Champions", "pageSize": 500, "extendedData": 0})
url = "https://brickset.com/api/v3.asmx/getSets?" + urllib.parse.urlencode({"apiKey": key, "userHash": "", "params": params})
with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "speed-champions-collection"}), timeout=60) as r:
    data = json.load(r)
if data.get("status") != "success":
    sys.exit("Erreur Brickset : " + str(data.get("message")))

html = open("index.html", encoding="utf-8").read()
m = re.search(r"const RAW=`(.*?)`;", html, re.S)
rows = [l.split("|") for l in m.group(1).strip().split("\n")]
known = {r[0]: r for r in rows}


def euro(s):
    lc = s.get("LEGOCom") or {}
    p = (lc.get("DE") or {}).get("retailPrice") or (lc.get("FR") or {}).get("retailPrice")
    return f"{p:.2f}" if p else ""


def codes(s):
    b = s.get("barcode") or {}
    return ",".join(c for c in (str(b.get("EAN") or "").strip(), str(b.get("UPC") or "").strip()) if c.isdigit())


def month(s):
    d = s.get("launchDate") or ""
    if re.match(r"\d{4}-\d{2}", d):
        return d[:7]
    return f"{s.get('year')}-01" if s.get("year") else ""


added, changed = [], []
for s in data.get("sets", []):
    n = str(s.get("number", ""))
    if s.get("numberVariant") != 1 or not re.fullmatch(r"\d{5}", n) or n.startswith("66"):
        continue
    if (s.get("category") or "Normal") not in ("Normal",):
        continue
    d, p, e = month(s), euro(s), codes(s)
    if n in known:
        r = known[n]
        while len(r) < 5:
            r.append("")
        # n'écrase une date ou un prix que s'ils manquent ou si Brickset en donne un plus précis
        if d and d != r[2] and int(d[:4]) >= 2026:
            r[2] = d; changed.append(n)
        if p and not r[3]:
            r[3] = p; changed.append(n)
        if e and e != r[4]:
            r[4] = e; changed.append(n)
    elif d:
        name = re.sub(r"[|`\\]", " ", s.get("name", "")).strip()
        if n.startswith("30"):
            name += " (polybag)"
        r = [n, name, d, p, e]
        rows.append(r); known[n] = r; added.append(f"{n} {name}")

if not added and not changed:
    print("Aucune nouveauté.")
    sys.exit(0)

rows.sort(key=lambda r: (r[2], r[0]))
raw = "\n".join("|".join(r[:5]).rstrip("|") for r in rows) + "\n"
html = html[:m.start(1)] + raw + html[m.end(1):]
open("index.html", "w", encoding="utf-8", newline="").write(html)
print("Nouveaux sets :", ", ".join(added) or "aucun")
print("Sets mis à jour :", ", ".join(sorted(set(changed))) or "aucun")
with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a", encoding="utf-8") as f:
    f.write("Nouveaux sets : " + (", ".join(added) or "aucun") + "\n\nMis à jour : " + (", ".join(sorted(set(changed))) or "aucun") + "\n")
