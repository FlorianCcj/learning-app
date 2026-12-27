---
paths:
  - "**/api/src/learning_app_api/store/**"
  - "**/api/tests/store/**"
---

# API, couche `store` : l'accès aux données

Tables et migrations : voir `database.md`.

- **Seule couche qui écrit du SQL.** Les requêtes sont paramétrées, jamais collées.
- **Pas de règle métier** : une requête filtre et trie, elle ne décide pas.
- **Elle n'ouvre pas de transaction** : elle reçoit la session du service. Seules exceptions, `engine.py` et `migrate.py`.
- **SQLite et Turso** : le même code marche sur les deux (D-141). Ce qui diffère reste dans `engine.py`.
- **Pas de requête répétée pour chaque ligne d'une liste** : une seule requête, qui reçoit toute la liste. Une exception, `delete_guests` (`accounts.py`).
- **Une liste d'identifiants sans taille maximale part par paquets** de `IDS_PER_QUERY`, comme `find_decks` (`decks.py`) : SQLite limite le nombre de valeurs d'une requête. Existent sans : `among` et `count_cards` (`decks.py`), `cards_in` (`exports.py`), `shared_among` (`access.py`).

## Comment vérifier

- `make check-api` passe : il refuse une requête collée.
- Pas de SQL ailleurs : `grep -rnE "(from|import) sqlalchemy|\.(execute|scalars?)\(" api/src --include="*.py" --exclude-dir=store | grep -vE "import (Session|SQLAlchemyError)$"` ne renvoie rien.
- Pas de transaction ouverte ici : `grep -rnE "database\.(read|write)\(" api/src/learning_app_api/store --include="*.py" --exclude=engine.py --exclude=migrate.py` ne renvoie rien.
- Rien de propre à Turso ailleurs : `grep -rniE "libsql|turso" api/src/learning_app_api/store --include="*.py" --exclude=engine.py` ne renvoie rien.
- Listes d'identifiants : `grep -rn "\.in_(" api/src/learning_app_api/store --include="*.py"` les montre. Pour chacune ajoutée, la liste est bornée ou part par paquets, et la requête n'est pas dans une boucle sur des lignes.
