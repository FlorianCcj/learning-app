---
validated: yes
track: chore
---
# Plan — Chore deployment-guide-gaps

Branch: `chore/deployment-guide-gaps`

## Goal
Combler quatre manques du guide de déploiement (issues 95, 96, 97 et 103).

Validé le 2026-12-27 : un commit par issue, jusqu'à la PR.

## Done when
| Issue | Dans `docs/deployment.md` |
|---|---|
| 95 | Étape 7, variables qui reviennent à leur valeur de l'époque : après un changement de `SESSION_SECRET`, les codes de secours créés depuis ne marchent plus ; remettre la nouvelle valeur juste après le retour en arrière |
| 96 | Étape 8, `SESSION_SECRET` : deux cas séparés. Fuite : changer tout de suite, prévenir ensuite. Sans fuite : ne pas changer sans raison, sinon prévenir avant |
| 97 | Étape 7, « Les données » : une base restaurée remet les mots de passe et les codes de secours de ce moment-là ; demander aux personnes qui ont changé leur mot de passe depuis de le changer à nouveau |
| 103 | Étape 6 : après le retrait du rôle, créer un nouveau code ; la variable peut déjà exister, la commande de l'étape 4 a alors besoin de `--force` ; `vercel env rm` écrit sous sa forme actuelle |

Chaque phrase est vraie d'après le code ou l'aide de l'outil, et ne contredit aucune autre partie du guide.

## Files
- `docs/deployment.md`
- `docs/plans/deployment-guide-gaps.md`

**Rien d'autre.** Un autre agent travaille au même moment dans `api/tests/`, un autre sur les réglages de Claude Code.

## Escalation check
Code du produit, migration, droits, contrat d'API, règle métier, dépendance : non.

## Verification
- Relecture de chaque phrase contre sa source : `api/src/learning_app_api/services/recovery_codes.py`, `services/administrators.py`, `tools/vercel-env.sh`, `D-165` et `D-166`.
- `vercel env rm --help` et `vercel env add --help`, si l'outil est déjà installé sur la machine : sans connexion, sans rien installer. Sinon, le dire.
- `git diff --stat origin/dev` : les deux fichiers seulement.
- Pas de `make check` : aucun fichier qu'il contrôle ne change ; la CI le lance sur la PR.

## Tasks (ordered)
1. [ ] Issue 95.
2. [ ] Issue 96.
3. [ ] Issue 97.
4. [ ] Issue 103.
