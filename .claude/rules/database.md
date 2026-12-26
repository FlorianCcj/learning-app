---
paths:
  - "**/api/src/learning_app_api/store/tables.py"
  - "**/api/src/learning_app_api/store/migrate.py"
  - "**/api/src/learning_app_api/store/cascade.py"
  - "**/api/src/learning_app_api/store/migrations/**"
  - "**/api/tests/store/test_migrate.py"
---

# Base de données : tables et migrations

- **Une règle toujours vraie est aussi une contrainte de la base** : unicité, un seul objet par ligne. Une `CheckConstraint` a un `name=`, sinon Alembic ne peut pas la changer.
- **Chaque clé étrangère dit ce qui arrive à la suppression** (`ondelete`). Sinon, un commentaire dit pourquoi. Trois existent sans, les `creator_id` de `decks`, `cards` et `labels` : on transmet l'objet avant de supprimer la personne (D-38).
- **Une colonne qui pointe vers une autre table a un index**, ou est la première d'une clé ou d'une unicité ; sinon la PR dit pourquoi. Cinq existent sans : `transfers.suggested_id`, `reports.deck_creator_id`, `card_deletions.user_id`, `label_items.added_by`, `shared_suspensions.suspended_by`.
- **Identifiant** : UUID version 7 (`default=uuid7`). Exception : `review_log.id`, choisi par le navigateur (D-101).
- **Date** : `Mapped[datetime]`, que `UtcDateTime` garde en UTC et refuse sans fuseau. Jamais `DateTime` dans une colonne.
- **Un secret ne se garde qu'en empreinte ou chiffré** : session, mot de passe, code de récupération, code d'installation, lien de lecture. Exception : `group_links.code`, que l'écran remontre pour la classe (D-95).
- **Un changement de table, une migration** (`make migration NAME="..."`), relue à la main. Une migration fusionnée ne se modifie plus.
- **Toute migration permet un retour en arrière** (D-145) :
  - elle passe en entier ou ne laisse rien ;
  - la version précédente de l'app marche sur la nouvelle base. On ajoute d'abord ; on supprime ou on renomme dans une version suivante, quand plus aucun code ne s'en sert ;
  - une colonne obligatoire a une valeur par défaut dans la base, sinon la version précédente ne peut plus écrire ;
  - `downgrade()` défait exactement `upgrade()`.
- **Une migration tourne sans clés étrangères** : `ondelete` n'y fait rien. Pour supprimer des lignes, `delete_rows` de `cascade.py`.

## Comment vérifier

- `make check-api` passe : il compare les tables et les migrations (sauf les `CheckConstraint`, à relire), applique chaque migration, la défait et la réapplique ; `make test-turso` aussi, sur Turso.
- Migrations qui retirent ou durcissent : `grep -rnE "drop_(table|column)|rename_table|alter_column|nullable=False" api/src/learning_app_api/store/migrations/versions` les liste. Pour chacune, la PR dit pourquoi la version précédente marche encore.
- Pas de suppression à la main : `grep -rniE "delete from|\bdelete\(" api/src/learning_app_api/store/migrations/versions --include="*.py"` ne renvoie rien.
- Chaque `CheckConstraint` a un nom : `grep -n "CheckConstraint(" api/src/learning_app_api/store/tables.py | grep -v "name="` ne renvoie rien.
- Clés étrangères sans `ondelete` : `grep -nE "ForeignKey\([^,]*\)" api/src/learning_app_api/store/tables.py` ne montre que les trois `creator_id`.
- Identifiants : `grep -nE "^    id:" api/src/learning_app_api/store/tables.py | grep -v "default=uuid7"` ne montre que celui de `review_log`.
- Dates : `grep -nw "DateTime" api/src/learning_app_api/store/tables.py` ne montre que l'import et `impl`.
- Sans index, seulement les cinq colonnes citées : `uv run --project api python -c 'from learning_app_api.store.tables import Table, UniqueConstraint; print(*(f"{t.name}.{c.name}" for t in Table.metadata.sorted_tables for c in t.columns if c.foreign_keys and c.name not in {[*k.columns][0].name for k in [*t.indexes, t.primary_key, *(u for u in t.constraints if isinstance(u, UniqueConstraint))]}))'`.
