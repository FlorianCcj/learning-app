---
name: lot
description: Traiter un lot du projet selon son process - plan validé, TDD, preuves, puis proposition de commit et de PR. Utiliser quand l'utilisateur tape « /lot N » ou demande de traiter un lot.
---

# lot · développer un lot, du plan à la PR

Argument : le numéro du lot ($ARGUMENTS). Sans numéro, propose le premier lot non livré et attends la confirmation.

**Rien n'est écrit en dur ici.** Les chemins et la commande de test viennent de la section « Project cycle » de `CLAUDE.md` (`intent`, `lots`, `progress`, `test` ; défauts : `docs/intent.md`, `lots.md`, `docs/progress.md`, commande détectée). Les branches et les commits suivent `CONTRIBUTING.md`, s'il existe.

## 1. Préparer

- `git status --short` : s'il y a du travail non commité étranger au lot, arrête-toi et signale-le.
- Pars de la branche de travail à jour et crée la branche du lot, selon `CONTRIBUTING.md`.
- Lance la commande de test : elle doit passer **avant** de commencer.
- Lis le lot, l'intention, les décisions du projet, et les règles de `.claude/rules/` qui couvrent les fichiers visés.
- Pas de fichier de lots, ou un lot sans critère d'acceptation : arrête-toi et dis-le.

## 2. Planifier, puis attendre la validation

- Les tâches, partie par partie, et les fichiers créés ou modifiés.
- Pour chaque critère : le test qui le prouve, et où il vit.
- Pour chaque droit ou donnée personnelle en jeu : le test qui montre le refus.
- Les critères flous ou impossibles à tester, signalés.

**STOP** : pas de code avant la validation du plan.

## 3. Exécuter en TDD

1. Écris d'abord les tests.
2. Lance-les : ils échouent **pour la bonne raison** (comportement absent, pas une faute de frappe). Garde cette sortie rouge.
3. Écris le code jusqu'au vert.
4. Ne modifie pas un test pour le faire passer. S'il est faux, explique pourquoi et demande.

## 4. Prouver

| Critère | Test (fichier et nom) | Rouge avant | Vert après |
|---------|-----------------------|-------------|------------|

Ajoute la sortie de la commande de test, le résultat de chaque « Comment vérifier » des règles concernées, et comment essayer le lot à la main.

## 5. Commiter, puis ouvrir la PR

- Coche les critères prouvés dans le fichier des lots et mets à jour l'avancement.
- Montre la branche, les fichiers, le message du commit, le titre et le corps de la PR. **Attends l'accord**, puis commite, pousse et ouvre la PR vers la branche de travail.
- Un commit par lot : `feat(<sujet>): <titre du lot> [#<ticket>]`. Une correction : `fix(<sujet>): <ce qui est corrigé> [#<ticket>]`. `<ticket>` est le numéro de l'issue GitHub ; sans issue, omets les crochets. `<sujet>` est la partie touchée (`decks`, `review`…), dans la langue des commits du projet.
- Corps de la PR : critères cochés, test de chacun, sortie rouge puis verte, `Closes #N` si le lot a une issue.

## Règles

- Ne sors pas du lot. Une idée se note dans « Idées hors lot » du fichier des lots, elle ne se code pas.
- Ne fusionne jamais : la fusion est à l'utilisateur.
