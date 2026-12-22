# ADR 024 — Usage anonyme

- Status: superseded by ADR 029
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-24

## Decision
Usage anonyme : activable par la configuration. Une session anonyme (cookie) porte des decks et des cartes en texte, la progression et des labels de cartes et de decks, tous en base ; aucun fichier n'est enregistré dans le stockage d'objets : pas d'image ni de son, pas d'import Anki ; un CSV, TSV ou Markdown est lu puis jeté. Pas de partage, de publication, de droit reçu, de groupe ni de signalement. À la connexion Google, tout passe sur le compte, qui devient créateur de ce que la session avait créé. Les données d'une session inactive sont effacées après une durée paramétrable ; un volume maximal par session (cartes) est paramétrable pour limiter les abus. Valeurs par défaut fixées dans le TAD.
