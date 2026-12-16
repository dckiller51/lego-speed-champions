"""Met à jour les collections (collections/*.json) depuis l'API Brickset (lancé chaque semaine par l'action GitHub).

Pour chaque collection qui a un bloc "brickset" (thème Brickset) :
- complète la date et le prix de sortie (en euros) des sets déjà listés, s'ils manquent ou ont changé
- ajoute les codes-barres (EAN/UPC) utilisés par le scanner de la page
- si "autoAdd" vaut true, ajoute les nouveaux sets du thème (numéro à 5 chiffres, hors packs « 66xxx »)
- sinon, liste les nouveaux sets du thème dans le résumé de l'action, pour les trier à la main
La clé API est lue dans la variable d'environnement BRICKSET_API_KEY (secret GitHub).
"""
import json, os, re, sys, urllib.parse, urllib.request

key = os.environ.get("BRICKSET_API_KEY", "").strip()
if not key:
    sys.exit("BRICKSET_API_KEY manquant : ajoute le secret dans Settings > Secrets and variables > Actions.")

DIR = "collections"


def brickset(theme):
    params = json.dumps({"theme": theme, "pageSize": 500, "extendedData": 0})
    url = "https://brickset.com/api/v3.asmx/getSets?" + urllib.parse.urlencode({"apiKey": key, "userHash": "", "params": params})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "lego-collections"}), timeout=60) as r:
        data = json.load(r)
    if data.get("status") != "success":
        sys.exit("Erreur Brickset : " + str(data.get("message")))
    return data.get("sets", [])


def euro(s):
    lc = s.get("LEGOCom") or {}
    p = (lc.get("DE") or {}).get("retailPrice") or (lc.get("FR") or {}).get("retailPrice")
    return round(float(p), 2) if p else None


def codes(s):
    b = s.get("barcode") or {}
    return ",".join(c for c in (str(b.get("EAN") or "").strip(), str(b.get("UPC") or "").strip()) if c.isdigit())


def month(s):
    d = s.get("launchDate") or ""
    if re.match(r"\d{4}-\d{2}", d):
        return d[:7]
    return f"{s.get('year')}-01" if s.get("year") else ""


def dump(col):
    """Écrit le fichier avec un set par ligne, pour des différences lisibles."""
    head = json.dumps({k: v for k, v in col.items() if k != "sets"}, ensure_ascii=False, indent=1)[:-2]
    body = ",\n".join("  " + json.dumps(x, ensure_ascii=False) for x in col["sets"])
    return head + ',\n "sets": [\n' + body + "\n ]\n}\n"


summary = []
for cid in json.load(open(os.path.join(DIR, "liste.json"), encoding="utf-8")):
    path = os.path.join(DIR, cid + ".json")
    col = json.load(open(path, encoding="utf-8"))
    cfg = col.get("brickset") or {}
    if not cfg.get("theme"):
        continue
    known = {x["n"]: x for x in col["sets"]}
    added, changed, todo = [], [], []
    for s in brickset(cfg["theme"]):
        n = str(s.get("number", ""))
        if s.get("numberVariant") != 1 or not re.fullmatch(r"\d{5}", n) or n.startswith("66"):
            continue
        if (s.get("category") or "Normal") not in ("Normal",):
            continue
        d, p, e = month(s), euro(s), codes(s)
        if n in known:
            x = known[n]
            # n'écrase une date ou un prix que s'ils manquent ou si Brickset en donne un plus précis
            if d and d != x.get("date") and int(d[:4]) >= 2026:
                x["date"] = d; changed.append(n)
            if p and not x.get("rrp"):
                x["rrp"] = p; changed.append(n)
            if e and e != x.get("ean", ""):
                x["ean"] = e; changed.append(n)
        elif d:
            name = re.sub(r"[|`\\]", " ", s.get("name", "")).strip()
            if n.startswith("30"):
                name += " (polybag)"
            if cfg.get("autoAdd"):
                x = {"n": n, "name": name, "date": d, "rrp": p}
                if e:
                    x["ean"] = e
                col["sets"].append(x); known[n] = x; added.append(f"{n} {name}")
            elif int(d[:4]) >= 2015:
                todo.append(f"{n} {name} ({d})")
    if added or changed:
        col["sets"].sort(key=lambda x: (x["date"], x["n"]))
        open(path, "w", encoding="utf-8", newline="").write(dump(col))
    print(f"[{cid}] nouveaux : {', '.join(added) or 'aucun'} ; mis à jour : {', '.join(sorted(set(changed))) or 'aucun'}")
    summary.append(f"### {cid}\n\nNouveaux sets : {', '.join(added) or 'aucun'}\n\nMis à jour : {', '.join(sorted(set(changed))) or 'aucun'}\n")
    if todo:
        print(f"[{cid}] sets du thème non listés (à ajouter à la main si besoin) : {len(todo)}")
        summary.append("Sets du thème « " + cfg["theme"] + " » non listés, à trier à la main :\n\n" + "\n".join("- " + t for t in sorted(todo)) + "\n")

with open(os.environ.get("GITHUB_STEP_SUMMARY", os.devnull), "a", encoding="utf-8") as f:
    f.write("\n".join(summary))
