---
paths:
  - "**/api/src/learning_app_api/services/**"
  - "**/api/tests/services/**"
---

# API, couche `services` : les cas d'usage

- **Un cas d'usage, une fonction, une transaction** : `context.database.write()` pour écrire, `read()` pour lire. Tout réussit ou rien n'est gardé.
- **Le droit d'abord** : le service calcule le droit de la personne sur l'objet avant d'agir, même si l'écran cache déjà le bouton. Le calcul lui-même est une règle de `domain`.
- **Lire avant d'écrire se fait dans la même transaction**, sinon une place ou un rôle peut être donné deux fois.
- **Pas de calcul métier ici** : le service lit, appelle `domain`, enregistre.
- **Rien du web** : ni code HTTP, ni requête. Il renvoie un résultat ou lève une erreur nommée.

## Comment vérifier

- `make check-api` refuse l'import de FastAPI.
- Chaque service a son test : `for f in $(find api/src/learning_app_api/services -name "[a-z]*.py" ! -name context.py); do find api/tests/services -name "test_$(basename $f)" | grep -q . || echo "$f"; done` ne renvoie rien.
- À la relecture : chaque droit a un test où la personne sans ce droit est refusée.
