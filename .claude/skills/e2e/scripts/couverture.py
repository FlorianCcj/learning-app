#!/usr/bin/env python3
"""Vérifie que chaque critère (INTENT.md) et chaque cas d'usage (storyboards) a un test de bout en bout qui passe.

Usage : couverture.py [--resultats e2e/resultats.json] [--manquants]
Sans --resultats, dit seulement quels tests sont écrits. Code 0 si tout est couvert et passé, sinon 1.
"""
import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

RACINE = Path(__file__).resolve().parents[4]
a = argparse.ArgumentParser()
a.add_argument("--racine", type=Path, default=RACINE)
a.add_argument("--tests", default="e2e", help="dossier des tests, depuis la racine")
a.add_argument("--resultats", type=Path, help="rapport JSON de Playwright")
a.add_argument("--manquants", action="store_true", help="n'afficher que ce qui ne passe pas")
args = a.parse_args()
erreurs = []


def slug(texte):
    texte = unicodedata.normalize("NFKD", texte.replace("œ", "oe")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", texte).strip("-")


attendus = {}  # étiquette -> (famille, texte)

# 1. Critères d'acceptation, tous numérotés
criteres = (args.racine / "docs/INTENT.md").read_text(encoding="utf-8").split("## Critères d'acceptation", 1)[1]
for ligne in re.findall(r"^- (.*)$", criteres, flags=re.M):
    m = re.match(r"\*\*(CA-\d+)\*\* · (.*)", ligne)
    if not m:
        erreurs.append(f"critère sans numéro : {ligne[:70]}")
    elif m[1] in attendus:
        erreurs.append(f"numéro en double : {m[1]}")
    elif not m[2].startswith("(Plus tard)"):
        attendus[m[1]] = ("Critères d'acceptation", m[2])

# 2. Cas d'usage des storyboards, sauf ceux marqués « Plus tard »
page = (args.racine / "docs/storyboards.html").read_text(encoding="utf-8")
theme = ""
for ligne in page.splitlines():
    if m := re.match(r'\s*\{ id: "[\w-]+", name: "([^"]+)"', ligne):
        theme = m[1]
    elif theme and (m := re.match(r'\s*\{ t: "([^"]+)"(.*?)\bwho:', ligne)):
        if "later: true" not in m[2]:
            attendus[f"SB-{slug(m[1])}"] = (theme, m[1])

if not any(e.startswith("CA-") for e in attendus) or not any(e.startswith("SB-") for e in attendus):
    sys.exit("ÉCHEC : critères ou storyboards illisibles, la liste de référence est vide")

# 3. Tests écrits
ecrits = {}
for f in sorted((args.racine / args.tests).rglob("*.spec.ts")):
    if "node_modules" in f.parts:
        continue
    texte = f.read_text(encoding="utf-8")
    for e in re.findall(r"@((?:CA|SB)-[\w-]+)", texte):
        ecrits.setdefault(e, set()).add(f.name)
    for m in re.finditer(r"\.(only|skip|fixme)\(", texte):
        erreurs.append(f"{f.name}:{texte[:m.start()].count(chr(10)) + 1} : test .{m[1]}() interdit")
erreurs += [f"étiquette inconnue @{e} ({', '.join(sorted(ecrits[e]))})" for e in sorted(set(ecrits) - set(attendus))]

# 4. Résultats : une étiquette passe si tous ses tests passent du premier coup
statuts = {}


def parcourir(suite):
    for spec in suite.get("specs", []):
        for e in (t.lstrip("@") for t in spec.get("tags", [])):
            for t in spec["tests"]:
                statuts.setdefault(e, set()).add(t["status"])
    for s in suite.get("suites", []):
        parcourir(s)


if args.resultats:
    rapport = json.loads(args.resultats.read_text(encoding="utf-8"))
    for s in rapport["suites"]:
        parcourir(s)
    erreurs += [f"erreur Playwright : {e.get('message', '')[:120]}" for e in rapport.get("errors", [])]


def etat(e):
    if e not in ecrits:
        return "NON COUVERT"
    if not args.resultats:
        return "écrit"
    s = statuts.get(e, set())
    if not s:
        return "NON LANCÉ"
    if "unexpected" in s:
        return "ÉCHEC"
    return "INSTABLE" if "flaky" in s else "SAUTÉ" if "skipped" in s else "passé"


total, famille = {}, None
for e, (f, texte) in attendus.items():
    x = etat(e)
    total[x] = total.get(x, 0) + 1
    if args.manquants and x == "passé":
        continue
    if f != famille:
        famille = f
        print(f"\n## {f}")
    print(f"{x:<12} @{e} · {texte[:90]}")

print(f"\nTotal : {len(attendus)} · " + " · ".join(f"{k} : {v}" for k, v in sorted(total.items())))
for e in erreurs:
    print(f"ERREUR {e}")
complet = total == {"passé": len(attendus)} and not erreurs
print("VERDICT : tout est couvert et passe" if complet else "VERDICT : incomplet, on ne peut pas dire que tout fonctionne")
sys.exit(0 if complet else 1)
