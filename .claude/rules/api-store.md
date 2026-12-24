---
paths:
  - "**/api/src/learning_app_api/store/**"
  - "**/api/tests/store/**"
---

# API, couche `store` : les données

- **Seule couche qui écrit du SQL.** Les requêtes sont paramétrées, jamais collées.
- **Pas de règle métier** : une requête filtre et trie, elle ne décide pas.
- **Elle n'ouvre pas de transaction** : elle reçoit la session du service. Seules exceptions, `engine.py` et `migrate.py`.
- **SQLite et Turso** : le même code marche sur les deux (D-141).
- **Un changement de table, une migration** (`make migration NAME="..."`), relue à la main. Une migration fusionnée ne se modifie plus.
- **Toute migration permet un retour en arrière** (D-145) :
  - elle passe en entier ou ne laisse rien ;
  - la version précédente de l'app marche sur la nouvelle base. On ajoute d'abord ; on supprime ou on renomme dans une version suivante, quand plus aucun code ne s'en sert ;
  - une colonne obligatoire a une valeur par défaut dans la base, sinon la version précédente ne peut plus écrire ;
  - `downgrade()` défait exactement `upgrade()`.

## Comment vérifier

- `make check-api` passe : il compare les tables et les migrations, et refuse une requête collée.
- Le même contrôle applique chaque migration, la défait et la réapplique ; `make test-turso` aussi, sur Turso.
- Migrations qui retirent ou durcissent : `grep -rnE "drop_(table|column)|rename_table|alter_column|nullable=False" api/src/learning_app_api/store/migrations/versions` les liste. Pour chacune, la PR dit pourquoi la version précédente marche encore.
- Pas de SQL ailleurs : `grep -rnE "\b(select|insert|update|delete|text)\(|\.execute\(" api/src --include="*.py" --exclude-dir=store` ne renvoie rien.
- Pas de transaction ouverte ici : `grep -rnE "database\.(read|write)\(" api/src/learning_app_api/store --include="*.py" --exclude=engine.py --exclude=migrate.py` ne renvoie rien.
