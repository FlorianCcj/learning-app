#!/usr/bin/env python3
"""D'un PDF à un deck CSV : extraire le texte, contrôler les cartes, construire le fichier.

Usage : deck.py extraire PDF --sortie DOSSIER [--ocr] [--langue fra]
        deck.py controler CARTES [--texte TEXTE]
        deck.py construire CARTES --deck NOM --sortie DOSSIER [--texte TEXTE]
Sans dépendance Python. Demande pdftotext (poppler) et, pour --ocr, pdftoppm et tesseract.
Code 0 si tout va bien, 1 si quelque chose est à corriger, 2 si la commande ne peut pas marcher.
"""
import argparse
import collections
import difflib
import math
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

PAGE = re.compile(r"^=== page (\d+) ===$", re.M)
SOURCE = re.compile(r"^(?:hors|p\.\s*(\d+)(?:\s*-\s*(\d+))?)$")
CHOIX = re.compile(r"(?:^|\n)([A-E])\. ")
VIDES = set(
    "alors ainsi aussi autre autres avant avec avoir bien cela cette celui celle ceux chaque comme "
    "dans depuis deux donc dont elle elles encore entre etre fait faire faut leur leurs lors mais "
    "meme memes moins nous notre pendant peut peuvent plus plusieurs pour pouvoir quand quel quelle "
    "quelles quels sans selon sera seront sont sous tous tout toute toutes tres vers votre vous "
    "doit doivent exemple page that this with from have which their shall should must when where "
    "will been they these those other into than then also such each".split()
)


def arret(message):
    print(f"erreur : {message}", file=sys.stderr)
    sys.exit(2)


def outil(nom):
    chemin = shutil.which(nom)
    if not chemin:
        arret(f"« {nom} » est introuvable (poppler pour pdftotext et pdftoppm, tesseract pour l'OCR)")
    return chemin


def lancer(*commande):
    r = subprocess.run([str(c) for c in commande], capture_output=True, text=True, errors="replace")
    if r.returncode:
        arret(f"{Path(commande[0]).name} : {r.stderr.strip()[:300] or 'échec'}")
    return r.stdout


def lire(chemin):
    try:
        return Path(chemin).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as e:
        arret(f"{chemin} illisible ({e})")


def simple(texte):
    texte = unicodedata.normalize("NFKD", texte.lower().replace("œ", "oe").replace("æ", "ae"))
    texte = "".join(c for c in texte if not unicodedata.combining(c))
    return " ".join(re.findall(r"[^\W_]+", texte))


def mots(texte):
    """Mots qui portent du sens, ramenés à leur début pour rapprocher « droit » et « droits »."""
    r = set()
    for m in simple(texte).split():
        if m.isdigit():
            r.add(m)
        elif len(m) > 3 and m not in VIDES:
            r.add(m[:7] if len(m) > 7 else m.rstrip("sx"))
    return r


# --- extraire


def extraire(a):
    if not a.pdf.is_file():
        arret(f"{a.pdf} n'existe pas")
    pages = lancer(outil("pdftotext"), "-layout", "-enc", "UTF-8", a.pdf, "-").split("\f")[:-1]
    if not pages:
        arret("aucune page lue")
    maigres = [i for i, t in enumerate(pages, 1) if len(re.sub(r"\s", "", t)) < a.min_page]
    if maigres and a.ocr:
        tesseract, pdftoppm = outil("tesseract"), outil("pdftoppm")
        langues = lancer(tesseract, "--list-langs").split()
        if manque := [x for x in a.langue.split("+") if x not in langues]:
            arret(f"langue absente de Tesseract : {', '.join(manque)}")
        with tempfile.TemporaryDirectory() as tmp:
            for i in maigres:
                image = Path(tmp) / f"p{i}"
                lancer(pdftoppm, "-r", a.dpi, "-png", "-singlefile", "-f", i, "-l", i, a.pdf, image)
                pages[i - 1] = lancer(tesseract, f"{image}.png", "-", "-l", a.langue)
        maigres = [i for i in maigres if len(re.sub(r"\s", "", pages[i - 1])) < a.min_page]
    a.sortie.mkdir(parents=True, exist_ok=True)
    cible = a.sortie / "texte.txt"
    cible.write_text(
        "".join(f"=== page {i} ===\n{t.rstrip()}\n" for i, t in enumerate(pages, 1)), encoding="utf-8"
    )
    print(f"{cible} : {len(pages)} pages, {sum(len(t.split()) for t in pages)} mots")
    if maigres:
        print(f"pages presque vides, à regarder{'' if a.ocr else ' ou à relire avec --ocr'} : "
              f"{', '.join(map(str, maigres))}")
        return 1
    return 0


# --- lire les cartes et le texte


def lire_cartes(chemin):
    cartes, erreurs, label = [], [], None
    for no, ligne in enumerate(lire(chemin).splitlines(), 1):
        ligne = ligne.strip()
        if not ligne:
            continue
        if ligne.startswith("@"):
            label = re.sub(r"\s+", "-", ligne[1:].strip()).lower()
            continue
        champs = [re.sub(r"\s*<br>\s*", "\n", c.strip()) for c in ligne.split("::")]
        if len(champs) not in (2, 3) or not champs[0] or not champs[1]:
            erreurs.append(f"ligne {no} mal formée : {ligne[:80]}")
            continue
        page = champs[2] if len(champs) == 3 else ""
        if not SOURCE.match(page):
            erreurs.append(f"ligne {no} : page « {page} » à écrire « p. 4 », « p. 4-5 » ou « hors »")
        cartes.append({"no": no, "q": champs[0], "r": champs[1], "page": page, "label": label})
    return cartes, erreurs


def lire_pages(chemin):
    morceaux = PAGE.split(lire(chemin))
    pages = {int(n): t for n, t in zip(morceaux[1::2], morceaux[2::2], strict=True)}
    if not pages:
        arret(f"{chemin} n'a pas de ligne « === page 1 === » : utiliser la commande extraire")
    return pages


def passages(pages):
    """Paragraphes par page, sans les en-têtes et pieds de page répétés."""
    forme = lambda ligne: re.sub(r"\d+", "#", " ".join(ligne.split()))  # noqa: E731
    vues = collections.Counter(f for t in pages.values() for f in {forme(x) for x in t.splitlines()})
    limite = max(3, len(pages) * 0.2)
    for n, t in pages.items():
        lignes = ["" if vues[forme(x)] > limite else " ".join(x.split()) for x in t.splitlines()]
        for p in re.split(r"\n\s*\n|\n(?=[•\-–➢✓▪❖►]|\d+[.)] )|(?<=[.;:!?])\n", "\n".join(lignes)):
            if len(mots(p)) >= 4:
                yield n, " ".join(p.split())


def couverture(cartes, pages):
    ps = [(n, p, mots(p)) for n, p in passages(pages)]
    if not ps:
        arret("aucun passage à comparer : le texte est vide ou mal extrait")
    frequence = collections.Counter(m for _, _, ms in ps for m in ms)
    connus = set().union(*(mots(c["q"] + " " + c["r"]) for c in cartes))
    oublis = []
    for n, p, ms in ps:
        poids = {m: 1 / math.log(2 + frequence[m]) for m in ms}
        part = sum(v for m, v in poids.items() if m in connus) / sum(poids.values())
        if part < 0.5:
            oublis.append((n, part, p))
    return 100 * (1 - len(oublis) / len(ps)), oublis


# --- controler


def controler(a):
    cartes, erreurs = lire_cartes(a.cartes)
    avis = []
    if not cartes:
        arret("aucune carte")
    pages = lire_pages(a.texte) if a.texte else {}
    vues, lettres = {}, collections.Counter()
    for c in cartes:
        ici = f"ligne {c['no']}"
        cle = simple(c["q"])
        if cle in vues:
            erreurs.append(f"{ici} : même question que la ligne {vues[cle]}")
        vues.setdefault(cle, c["no"])
        if len(c["r"]) > a.max:
            erreurs.append(f"{ici} : réponse de {len(c['r'])} caractères (maximum {a.max})")
        if not c["label"]:
            erreurs.append(f"{ici} : carte avant la première section @")
        if m := SOURCE.match(c["page"]):
            for n in filter(None, m.groups()):
                if pages and int(n) not in pages:
                    erreurs.append(f"{ici} : la page {n} n'existe pas")
        if len(choix := CHOIX.findall(c["q"])) >= 2:
            lettre = re.match(r"([A-E])\.", c["r"])
            if not lettre or lettre[1] not in choix:
                erreurs.append(f"{ici} : la réponse du QCM doit commencer par une lettre proposée")
            else:
                lettres[lettre[1]] += 1
    if (total := sum(lettres.values())) >= 9 and max(lettres.values()) > total / 2:
        avis.append(f"QCM : une lettre revient trop souvent {dict(sorted(lettres.items()))}")

    # Questions proches : on ne compare que celles qui partagent un mot rare.
    index, proches = collections.defaultdict(list), set()
    for i, c in enumerate(cartes):
        for m in mots(c["q"]):
            index[m].append(i)
    for liste in index.values():
        if len(liste) <= 40:
            proches.update((i, j) for x, i in enumerate(liste) for j in liste[x + 1:])
    for i, j in sorted(proches):
        x, y = cartes[i], cartes[j]
        if simple(x["r"]) == simple(y["r"]) and simple(x["q"]) != simple(y["q"]):
            if difflib.SequenceMatcher(None, simple(x["q"]), simple(y["q"])).ratio() > 0.8:
                avis.append(f"lignes {x['no']} et {y['no']} : questions très proches, même réponse")

    if pages and a.copie_max:
        k = a.copie_max
        suite = simple(" ".join(pages.values())).split()
        source = {tuple(suite[i:i + k]) for i in range(len(suite) - k + 1)}
        for c in cartes:
            for champ in (c["q"], c["r"]):
                w = simple(champ).split()
                if any(tuple(w[i:i + k]) in source for i in range(len(w) - k + 1)):
                    erreurs.append(f"ligne {c['no']} : {k} mots de suite recopiés du PDF, à reformuler")
                    break

    sections = collections.Counter(c["label"] for c in cartes)
    print(f"{len(cartes)} cartes, {sum(c['page'] == 'hors' for c in cartes)} hors du PDF, "
          f"{total} QCM\nsections : " + ", ".join(f"{k} {v}" for k, v in sections.items()))
    for titre, liste in (("À corriger", erreurs), ("À regarder", avis)):
        if liste:
            print(f"\n{titre} ({len(liste)})")
            print("\n".join(f"- {x}" for x in liste))
    faible = False
    if pages:
        taux, oublis = couverture(cartes, pages)
        faible = taux < a.seuil
        citees = set()
        for c in cartes:
            if (m := SOURCE.match(c["page"])) and m[1]:
                citees.update(range(int(m[1]), int(m[2] or m[1]) + 1))
        if vides := [n for n in pages if n not in citees]:
            print(f"\nPages sans carte : {', '.join(map(str, vides))}")
        print(f"\nCouverture : {taux:.0f} % des passages (seuil {a.seuil} %)")
        for n, part, p in oublis[:a.montrer]:
            print(f"- p. {n} ({100 * part:.0f} %) {p[:200]}")
        if len(oublis) > a.montrer:
            print(f"… et {len(oublis) - a.montrer} autres (--montrer {len(oublis)})")
    else:
        print("\nCouverture non mesurée : ajouter --texte")
    return 1 if erreurs or faible else 0


# --- construire


def champ(texte):
    if re.search(r'[;"\n\r]', texte) or texte.startswith(("#", " ")):
        return '"' + texte.replace('"', '""') + '"'
    return texte


def construire(a):
    cartes, erreurs = lire_cartes(a.cartes)
    if erreurs or not cartes:
        print("\n".join(erreurs) or "aucune carte")
        print("rien n'est écrit : lancer d'abord la commande controler")
        return 1
    taux = couverture(cartes, lire_pages(a.texte))[0] if a.texte else None
    etat = "couverture à vérifier" if taux is None else "à compléter" if taux < a.seuil else ""
    propre = lambda s: " ".join(s.split())  # noqa: E731
    nom = propre(a.deck)
    entetes = ["#separator:Semicolon", "#html:false", f"#deck:{nom}"]
    if a.public_tags:
        entetes.append(f"#public tags:{propre(a.public_tags)}")
    if etat:
        entetes.append(f"#deck labels:{etat}")
    entetes.append("#tags column:3")
    base = re.sub(r"[^a-z0-9]+", "-", simple(nom)).strip("-")
    lignes = [
        ";".join((champ(c["q"]), champ(c["r"]), champ(" ".join(filter(None, (base, c["label"]))))))
        for c in cartes
    ]
    cible = a.sortie / (re.sub(r'[/:\\*?"<>|]', "-", nom) + ".csv")
    if cible.exists() and not a.remplacer:
        print(f"{cible} existe déjà : ajouter --remplacer pour l'écraser")
        return 1
    a.sortie.mkdir(parents=True, exist_ok=True)
    cible.write_text("\n".join(entetes + lignes) + "\n", encoding="utf-8", newline="")
    print(f"{cible} : {len(cartes)} cartes, étiquette « {etat or 'aucune'} »")
    chiffre = "" if taux is None else f"{taux:.0f}"
    ligne = [f"{a.sortie.name}/{cible.name}", nom, propre(a.public_tags), etat, chiffre, str(len(cartes))]
    print("pour manifeste.csv, source à ajouter à la fin :\n" + ";".join(map(champ, ligne)) + ";")
    return 0


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sous = a.add_subparsers(dest="commande", required=True)
    p = sous.add_parser("extraire", help="PDF vers texte.txt, page par page")
    p.add_argument("pdf", type=Path)
    p.add_argument("--sortie", type=Path, required=True, help="dossier de travail")
    p.add_argument("--ocr", action="store_true", help="relire les pages presque vides comme des images")
    p.add_argument("--langue", default="fra", help="langue de l'OCR, par exemple fra ou fra+eng")
    p.add_argument("--dpi", type=int, default=200, help="finesse de l'image pour l'OCR")
    p.add_argument("--min-page", type=int, default=80, help="caractères sous lesquels une page est vide")
    p.set_defaults(faire=extraire)
    p = sous.add_parser("controler", help="vérifier les cartes et trouver les oublis")
    p.add_argument("cartes", type=Path)
    p.add_argument("--texte", type=Path, help="texte.txt, pour la couverture et les copies")
    p.add_argument("--seuil", type=int, default=60, help="couverture voulue, en pourcentage")
    p.add_argument("--max", type=int, default=260, help="longueur maximale d'une réponse")
    p.add_argument("--copie-max", type=int, default=12, help="mots de suite recopiés ; 0 : pas de contrôle")
    p.add_argument("--montrer", type=int, default=40, help="passages oubliés à afficher")
    p.set_defaults(faire=controler)
    p = sous.add_parser("construire", help="écrire le CSV à importer")
    p.add_argument("cartes", type=Path)
    p.add_argument("--deck", required=True, help="nom du deck")
    p.add_argument("--sortie", type=Path, required=True, help="dossier du CSV")
    p.add_argument("--public-tags", default="", help="étiquettes publiques, séparées par des virgules")
    p.add_argument("--texte", type=Path, help="texte.txt, pour l'étiquette de couverture")
    p.add_argument("--seuil", type=int, default=60)
    p.add_argument("--remplacer", action="store_true", help="écraser le CSV s'il existe")
    p.set_defaults(faire=construire)
    args = a.parse_args()
    sys.exit(args.faire(args))


if __name__ == "__main__":
    main()
