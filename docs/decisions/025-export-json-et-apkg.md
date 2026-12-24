# ADR 025 — Export en JSON et au format Anki

- Status: proposed
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-25
- Completed or changed by: ADR 047, 049, 075, 091

## Decision
Export (remplace D-13) : export de toutes ses données personnelles (decks possédés, cartes, médias, labels, progression) en JSON plus les fichiers médias ; export d'un deck qu'on peut lire au format Anki `.apkg` (types basique, inversé, à trous ; images et sons ; labels en tags ; sous forme de fichier téléchargé, sans synchronisation). La progression n'est pas exportée vers Anki : notre FSRS et celui d'Anki n'ont pas forcément les mêmes paramètres. Complétée par D-91 (version du format à l'export).
