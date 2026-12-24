# Decks à importer

Des decks de cartes au format CSV de l'app, pour essayer l'import. Le format est décrit dans [docs/specs/format-import.md](../docs/specs/format-import.md).

| Dossier | Contenu | Dans git |
|---------|---------|----------|
| `public/` | Decks que tout le monde peut lire et publier : réglementation européenne et sécurité | Oui |
| `private/` | Decks à garder privés dans l'app, mais sans contenu protégé | Oui |
| `private-not-commit/` | Decks tirés d'œuvres protégées : usage personnel | Non, sauf `.gitkeep` |

**Ce dépôt est public** : un fichier de `private/` est lisible par tous sur GitHub. Ce qui ne doit pas être lu va dans `private-not-commit/`, dont il n'existe aucune copie dans git.

## Étiquettes de couverture

L'en-tête `#deck labels` de chaque fichier dit où en est le deck :

- `à compléter` : moins de 60 % des passages de la source ont une carte ;
- `couverture à vérifier` : pas encore mesurée ;
- aucune : 60 % ou plus.

La mesure compare les mots de la source et des cartes : elle est indicative. `manifeste.csv`, dans chaque dossier, donne le chiffre, le nombre de cartes et la source. La suite du travail est notée en P-6 dans [D-xx](../assets/archives/docs/DECISIONS.md).

Pour créer un deck à partir d'un PDF avec Claude Code : skill [questionnaire-pdf](../.claude/skills/questionnaire-pdf/SKILL.md).

Les cartes reformulent des textes officiels et des sources publiques. Elles ne remplacent ni une norme achetée, ni un texte de loi.
