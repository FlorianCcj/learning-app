---
validated: yes
track: chore
---
# Plan — Chore missing-api-tests

Branch: `chore/missing-api-tests`

## Goal
Donner un test à des règles justes que rien ne protège (issues 93, 101 et 106).

Validé le 2026-12-27 : un commit par issue, `api/tests/` seulement, sans toucher au code, jusqu'à la PR.

## Done when
Chaque test est vert sur le code actuel, et rouge sur son assertion quand on retire la règle qu'il nomme.

| Issue | Règle | Fichier de test |
|---|---|---|
| 93 | Voir et renouveler ses codes revérifie le mot de passe dans la transaction | `api/tests/services/test_recovery_codes.py` |
| 93 | Renouveler ses codes remet les essais à zéro (à confirmer dans le code avant d'écrire le test) | même fichier |
| 93 | Les codes n'apparaissent pas quand on affiche `SignedIn` ou `RecoveryCodes` | même fichier |
| 93 | `RECOVERY_CODES` est borné de 2 à 20 | là où les autres bornes de `config.py` sont testées |
| 101 | Le rôle arrivé entre la première lecture et la transaction est vu dans la transaction : appeler `become_admin` directement à cet endroit, au lieu de `become`, qui consomme la réponse préparée | `api/tests/services/test_administrators.py` |
| 106 | Le créateur du deck n'est prévenu ni à l'envoi d'un signalement, ni à un commentaire, ni à une réponse : lire ses notifications avant l'envoi, ajouter un commentaire et une réponse | `api/tests/services/test_reports.py` |

Au plus 8 tests nouveaux. Corriger ou compléter un test existant vaut mieux qu'en ajouter un.

## Files
- `api/tests/`
- `docs/plans/missing-api-tests.md`

**Rien d'autre.** Un autre agent travaille au même moment dans `docs/deployment.md`, un autre sur les réglages de Claude Code. Aucun fichier de `api/src/` ne change : si une règle se révèle fausse, s'arrêter et le dire.

## Escalation check
Code du produit, migration, droits, contrat d'API, règle métier, dépendance : non.

## Verification
- Pour chaque règle, la retirer dans une copie temporaire hors du dépôt et noter le test qui rougit, avec son assertion. La copie est supprimée ensuite.
- `Test focused` sur les fichiers changés, puis `make check-api` une fois à la fin.
- `git diff --stat origin/dev -- api/src` : vide.

## Tasks (ordered)
1. [ ] Issue 93.
2. [ ] Issue 101.
3. [ ] Issue 106.
4. [ ] `make check-api`.
