---
paths:
  - "api/**"
---

# API

Le découpage en dossiers sera fixé par le document d'architecture. Ces règles valent déjà, où que soit le code.

- **Contrat d'abord** : chaque route a un modèle d'entrée et un modèle de réponse explicites. On ne renvoie jamais un objet de la base tel quel.
- **Règles métier en code pur** : planification, droits effectifs et lecture des imports n'importent ni FastAPI, ni la base, ni le stockage d'objets. Une route lit la demande, appelle la règle, renvoie la réponse.
- **Droits vérifiés ici**, à chaque route, même si l'écran cache déjà le bouton.
- **Toute entrée est suspecte** : type, taille et format sont validés par le modèle ; les requêtes SQL sont paramétrées, jamais collées.
- **Données personnelles** : une réponse montre une autre personne par son pseudonyme, jamais par son nom ni son e-mail (D-60). Les exceptions sont D-64, D-66 et D-96, et rien d'autre. Les journaux suivent la même règle.
- **Des codes, pas des phrases** : une erreur renvoie un code que le client traduit (D-86).
- **Configuration** : variable d'environnement, valeur par défaut qui marche, ligne dans `.env.example`.

## Comment vérifier

- `make check-api` passe (`ruff`, règles de sécurité comprises, puis `pytest`).
- Chaque règle métier a un test sans base ni stockage.
- Chaque droit a un test qui montre le refus ; chaque réponse qui montre une autre personne, un test sans nom ni e-mail.
- Chaque variable lue dans `api/src` est dans `.env.example`.
