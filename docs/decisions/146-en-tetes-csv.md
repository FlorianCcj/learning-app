# ADR 146 — Lignes d'en-tête dans un fichier CSV ou TSV

- Status: proposed
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-146

## Decision
Lignes d'en-tête dans un fichier CSV ou TSV (modifie D-47, complète D-74 et D-111) : un fichier peut commencer par des lignes `#clé:valeur`, au format d'Anki, qui décrivent tout le deck. Reprises d'Anki : séparateur, HTML, nom du deck, labels de toutes les cartes, colonne des labels. Ajoutées, et ignorées par Anki : `public tags` (étiquettes publiques) et `deck labels` (étiquettes personnelles du deck), séparées par des virgules. Elles sont facultatives : un fichier sans en-tête marche comme avant. Ce que la personne choisit à l'écran l'emporte sur le fichier. Un en-tête ne donne aucun droit : il ne publie pas, ne partage pas, et ne range jamais un deck dans un dossier partagé ; les étiquettes publiques sont préparées, puis proposées à la publication. Écartés : un format à nous (illisible par Anki et par un tableur) et le JSON (difficile à écrire à la main). Détail : `docs/specs/format-import.md`.
