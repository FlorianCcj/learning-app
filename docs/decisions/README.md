# Décisions

Un fichier par décision, `NNN-<sujet>.md`. Le code et les documents les citent par « D-xx » : D-58 est le fichier `058-…`. La prochaine est la 166.

- `accepted` : elle s'applique.
- `proposed` : elle se respecte de la même façon, mais attend encore un accord.
- `superseded by ADR NNN` : remplacée, gardée pour l'historique.

« Completed or changed by » : lire aussi ces décisions, plus récentes. Elles l'emportent en cas d'écart. Une décision qui en complète ou en modifie une autre s'ajoute à cette ligne.

Les décisions 001 à 152 reprennent mot pour mot le registre tenu avant ces fichiers. « Context » n'y figure que si le registre notait la question de départ (Q-xx). Les options écartées, quand elles ont été notées, sont dans le texte. Une nouvelle décision suit `templates/adr.md` en entier.

Pour lister celles qui s'appliquent :

```bash
grep -lE '^- Status: (accepted|proposed)' docs/decisions/[0-9]*.md
```
