# ADR 086 — Interface en français et en anglais

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-86
- Completed or changed by: ADR 087, 150

## Decision
Langues : l'app existe en français et en anglais. Par défaut, elle est en français pour une personne en France, en anglais sinon (déterminé par la langue du navigateur, D-87). La langue se change à tout moment, avec ou sans compte. Le choix est gardé sur le compte, ou sur l'appareil sans compte, et l'emporte sur la langue par défaut. Seule l'interface est traduite, jamais le contenu des decks. Aucun texte d'interface n'est écrit en dur dans les composants, et l'API renvoie des codes que le client traduit : ajouter une langue ne demande que son fichier de traductions. Dates et nombres suivent la langue.
