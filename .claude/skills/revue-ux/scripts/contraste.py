#!/usr/bin/env python3
"""Contraste WCAG des tokens --ui-* de chaque thème. Code 1 si un seuil n'est pas tenu."""
import re
import sys
from pathlib import Path

CSS = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[4] / "web/app/themes.css"
TEXTE = [("fg", "bg"), ("fg", "surface"), ("fg", "surface-2"), ("muted", "bg"), ("muted", "surface"),
         ("muted", "surface-2"), ("primary-fg", "primary"), ("danger-fg", "danger"), ("badge-fg", "badge-bg"),
         ("on-grade", "grade-again"), ("on-grade", "grade-hard"), ("on-grade", "grade-good"), ("on-grade", "grade-easy")]
TRAITS = [("border-strong", "bg"), ("border-strong", "input-bg"), ("focus", "bg"), ("focus", "surface")]
PROCHES = 1.5  # en dessous, « danger » et « principal » se confondent en luminosité


def luminance(couleur):
    canaux = [int(couleur[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, v, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in canaux)
    return 0.2126 * r + 0.7152 * v + 0.0722 * b


def rapport(a, b):
    haut, bas = sorted((luminance(a), luminance(b)), reverse=True)
    return (haut + 0.05) / (bas + 0.05)


css = re.sub(r"/\*.*?\*/", "", CSS.read_text(encoding="utf-8"), flags=re.S)
themes = echecs = 0
for selecteur, corps in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
    t = dict(re.findall(r"--ui-([\w-]+):\s*(#[0-9a-fA-F]{6})\b", corps))
    if "bg" not in t:
        continue
    themes += 1
    print(f"\n{selecteur.strip()}")
    for paires, seuil in ((TEXTE, 4.5), (TRAITS, 3.0)):
        for a, b in paires:
            if a not in t or b not in t:
                print(f"  ÉCHEC  {a} / {b} : token absent ou qui n'est pas en #rrggbb")
                echecs += 1
                continue
            valeur = rapport(t[a], t[b])
            if valeur < seuil:
                echecs += 1
            print(f"  {'ok   ' if valeur >= seuil else 'ÉCHEC'}  {a} / {b} : {valeur:.2f} (seuil {seuil})")
    if "primary" in t and "danger" in t and rapport(t["primary"], t["danger"]) < PROCHES:
        print(f"  ALERTE primary / danger : {rapport(t['primary'], t['danger']):.2f}, à distinguer autrement que par la couleur")

print(f"\n{themes} thèmes, {echecs} échec(s)")
if themes != 6:
    print("ÉCHEC : six thèmes attendus (trois styles, clair et sombre)")
sys.exit(1 if echecs or themes != 6 else 0)
