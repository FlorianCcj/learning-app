---
validated: yes
track: chore
---
# Plan — Chore review-agents-read-only

Branch: `chore/review-agents-read-only`

## Goal
Retirer les droits d'écriture aux agents de revue (`reviewer`) et de sécurité (`securite`) : ils ne font que de la relecture.

Choix validé le 2026-12-26 : sans `Edit`, avec `Bash`. Écrire dans le dépôt leur est interdit par consigne, et la session vérifie avec git après chaque relecture que rien n'a bougé.

## Done when
- La ligne `tools:` de `reviewer` et de `securite` est exactement `Read, Grep, Glob, Bash`.
- Aucune consigne ne demande plus à `reviewer` d'écrire : le verdict des tests et le rapport sont rendus en texte, la session qui l'appelle les écrit.
- L'essai de neutralisation et tout lancement de test se font dans un clone temporaire hors du dépôt, supprimé à la fin.
- `/ztp-execute` et `/ztp-review` comparent `HEAD` et `git status --porcelain` avant et après chaque relecture. Un écart : la session s'arrête, le montre à la personne, et ne l'annule pas seule.
- `securite` dit ce que `Bash` lui permet, et que tout le reste est interdit.

## Files
- `.claude/agents/reviewer.md`
- `.claude/agents/securite.md`
- `.claude/commands/ztp-execute.md` (étape 2b)
- `.claude/commands/ztp-review.md` (étape 1)
- `.claude/skills/review-antihallu/SKILL.md` (étape 1, second point, et « Spot-check the bite »)
- `templates/acceptance-tests.md`, `templates/review-checklist.md` : une phrase chacun, ajoutés pendant l'exécution, car ils demandaient encore à `reviewer` d'écrire
- `docs/plans/review-agents-read-only.md`

## Facts checked on 2026-12-26
- `securite` n'a déjà ni `Edit` ni `Write`. `stories-reviewer` n'a que `Read, Grep, Glob` : rien à faire.
- `reviewer` écrit aujourd'hui dans deux cas : l'essai de neutralisation (skill `review-antihallu`, étape 4) et le verdict dans `docs/tests/<id>.md` (`/ztp-execute`, étape 2b). `/ztp-review` écrit déjà le rapport lui-même.
- `Bash` peut techniquement écrire : la garantie vient de la consigne et du contrôle git, pas de l'outil. Le dire tel quel, sans promettre plus. Le contrôle ne voit pas un fichier ignoré par git : le dire aussi.
- `git clone` d'un worktree vers un dossier temporaire donne le code commité de sa branche, sans aucun fichier ignoré : ni `.env`, ni dépendances. Elles s'installent dans le clone.
- **Limite connue** : tous ces fichiers sauf `securite.md` viennent de zero-to-prod. Le prochain `install.sh` remettra les anciens sous `.claude/` ; `install.sh --check` les montre comme « modified locally ». Il faudra refaire ce changement, ou le proposer à la méthode.

## Escalation check
Code du produit : non. Migration : non. Droits : non (droits d'un agent, pas de l'application). Contrat d'API : non. Règle métier : non. Dépendance : non.

## Verification
- `grep` : la ligne `tools:` des deux agents ; plus aucune consigne qui demande à `reviewer` d'écrire, de restaurer ou de modifier un fichier du dépôt.
- Les en-têtes YAML des fichiers touchés se lisent toujours.
- `git diff --stat origin/dev` ne montre que les fichiers de la liste.
- Pas de `make check` : aucun fichier qu'il contrôle ne change ; la CI le lance sur la PR.

## Tasks (ordered)
1. [x] `reviewer.md` : retirer `Edit`, réécrire le paragraphe « read-only » et la fin de « Tests mode ». Le verdict rendu contient la ligne `validated: yes` ou `validated: no` et les constats.
2. [x] `review-antihallu` : neutralisation et suites de tests dans un clone temporaire ; retirer la restauration, devenue sans objet.
3. [x] `ztp-execute.md`, 2b : la session écrit elle-même dans `docs/tests/<id>.md` le verdict rendu, sans le changer, après le contrôle git.
4. [x] `ztp-review.md`, étape 1 : le même contrôle git.
5. [x] `securite.md` : préciser le point 9 et l'introduction.
6. [x] Les deux modèles : le verdict est écrit par la session, la neutralisation se fait dans un clone temporaire.
7. [x] Lancer la vérification et cocher les tâches.
