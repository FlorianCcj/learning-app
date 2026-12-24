# ADR 122 — Connaître la version qui tourne

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-122

## Decision
Connaître la version qui tourne : une seule source, le tag git, complété par le commit et la mention « modifié » si le code a des changements non commités (`git describe --tags --always --dirty`). Elle est fixée à la construction et lisible à trois endroits. **Image Docker** : tag de l'image et étiquettes standard OCI (version, commit, date). **API** : une route de version et le champ `version` du contrat OpenAPI. **Écran** : « Moi > Réglages », avec ou sans compte ; si le site et l'API n'ont pas la même version, les deux sont affichées. Sans information de construction, la version est « dev ». La version est publique : le dépôt l'est aussi.
