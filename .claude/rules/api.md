---
paths:
  - "**/api/src/**"
  - "**/api/tests/**"
  - "**/api/pyproject.toml"
---

# API : règles communes

Couches, de haut en bas : `routes` et `deadlines`, `auth`, `services`, `store`, `domain`. Chacune n'importe que celles d'en dessous (`docs/architecture.md`, section 2) ; `make check-api` refuse un import interdit. Chaque couche a sa règle, `api-*.md`.

- **Données personnelles** : une autre personne est montrée par son pseudonyme, jamais par son nom ni son e-mail (D-60), journaux compris. Les exceptions sont D-64, D-66 et D-96, et rien d'autre.
- **Des codes, pas des phrases** : une erreur renvoie un code que le client traduit (D-86).
- **Configuration** : lue dans `config.py` seulement, avec une valeur par défaut sûre et une ligne dans `.env.example`.
- **Tests** : même découpage que `src/`, écrits avant le code.

## Comment vérifier

- `make check-api` passe : style, sécurité, imports entre couches, tests, contrat à jour.
- `grep -rnE "os\.environ|getenv" api/src --include="*.py"` ne renvoie rien.
