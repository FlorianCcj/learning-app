# ADR 047 — Précisions sur les imports, les médias et l'export

- Status: proposed
- Date: 2026-12-17
- Scope: framing
- Number in the code and the docs: D-47
- Completed or changed by: ADR 049, 074, 075, 146

## Decision
Précisions sur les imports, les médias et l'export (complète D-09, D-10 et D-25) : trous au format Anki (`{{c1::…}}`). CSV/TSV : sans en-tête, UTF-8, séparateur (`;`, `,` ou tabulation) détecté et proposé dans un champ modifiable avant l'import, labels séparés par des espaces, cartes recto/verso uniquement, nouveau deck au nom du fichier. Markdown : `##` = recto, texte jusqu'au `##` suivant = verso (sous-titres compris), `#` = nom du deck (sinon nom du fichier), texte avant le premier `##` ignoré et signalé. Anki : sous-deck nommé `Parent::Enfant` ; type de note personnalisé repris en recto/verso à partir de ses deux premiers champs, signalé. Médias : formats d'image et de son acceptés et taille maximale d'un média fixés par la configuration. Export de ses données : decks dont on est créateur ou propriétaire, leurs cartes et médias, ses labels, sa progression sur tous les decks. Complétée par D-74 (import dans un deck existant, aperçu, encodage) et D-75 (export). Modifiée par D-146 (lignes d'en-tête facultatives dans un CSV).
