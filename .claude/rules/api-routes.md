---
paths:
  - "**/api/src/learning_app_api/routes/**"
  - "**/api/src/learning_app_api/auth/**"
  - "**/api/src/learning_app_api/deadlines/**"
  - "**/api/tests/routes/**"
  - "**/api/tests/deadlines/**"
---

# API, couches `routes`, `auth` et `deadlines` : l'entrée

- **Une route est mince** : elle lit la demande, appelle un service, renvoie la réponse.
- **Contrat d'abord** : un modèle d'entrée et un modèle de réponse explicites. Jamais un objet de la base tel quel. Puis `make contract`.
- **Chaque route dit qui peut l'appeler**, par une règle de `auth/access.py`. Le droit sur un objet précis se vérifie dans le service.
- **Toute entrée est suspecte** : type, taille et format sont validés par le modèle.

## Comment vérifier

- `make check-api` passe : il refuse une route sans règle d'accès, l'accès direct à la base, un contrat périmé et un champ personnel dans une réponse.
- Une erreur est un code : `grep -rn "HTTPException(" api/src --include="*.py" | grep -vE ', "[a-z_]+"\)'` ne renvoie rien.
- Pas de transaction : `grep -rnE "database\.(read|write)\(" api/src/learning_app_api/{routes,auth,deadlines} --include="*.py"` ne renvoie rien.
