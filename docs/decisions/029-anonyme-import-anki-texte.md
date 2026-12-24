# ADR 029 — Usage anonyme, import Anki en texte seul

- Status: superseded by ADR 045
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-29

## Decision
Usage anonyme (remplace D-24) : activable par la configuration. Une session anonyme (cookie) porte des decks et des cartes en texte, la progression et des labels de cartes et de decks, tous en base ; rien n'est enregistré dans le stockage d'objets. Imports possibles : CSV, TSV, Markdown et Anki `.apkg` en texte seul (images et sons ignorés, signalés dans le rapport) ; le fichier est lu puis supprimé dès la fin de l'import. Pas de partage, de publication, de droit reçu, de label sur des utilisateurs ni de signalement. À la connexion Google, tout passe sur le compte, qui devient créateur de ce que la session avait créé. Les données d'une session inactive sont effacées après une durée paramétrable ; un volume maximal par session (cartes) est paramétrable pour limiter les abus. Valeurs par défaut fixées dans le TAD.
