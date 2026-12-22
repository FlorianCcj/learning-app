---
paths:
  - "**/api/src/learning_app_api/domain/**"
  - "**/api/tests/domain/**"
---

# API, couche `domain` : les règles métier

- **Du calcul pur** : mêmes entrées, même résultat. Ni base, ni web, ni fichier, ni réseau, ni réglage.
- **L'heure et le hasard se reçoivent en paramètre**, sinon une règle de révision ne se teste pas à une date choisie.
- **Une règle cite sa décision** (D-xx, ou le numéro de l'ADR) quand le code seul n'explique pas le pourquoi.
- **Le test d'abord** : un test par cas de la décision, limites comprises, sans base.

## Comment vérifier

- `make check-api` refuse l'import du web ou de la base.
- Ni heure, ni hasard, ni fichier : `grep -rnE "\b(now|today|utcnow|open|urandom)\(|^(import|from) (random|secrets|os|pathlib|time|socket|urllib|httpx)\b" api/src/learning_app_api/domain --include="*.py"` ne renvoie rien.
- Chaque règle a son test : `for f in $(find api/src/learning_app_api/domain -name "[a-z]*.py"); do find api/tests/domain -name "test_$(basename $f)" | grep -q . || echo "$f"; done` ne renvoie rien.
