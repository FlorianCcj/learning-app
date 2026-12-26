# Review — Story s57-fix-silent-undo

> Revue en contexte neuf. Chaque constat est classé : critical / major / minor.
> Diff relu : `git diff origin/dev...HEAD` (`dc7458d` à `df3f2e9`), diff complet de la story

Review status: complete
Reviewed head: df3f2e97b75ab379a39b32f9a642e85af682c703
Review scope: story

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |

Critical fixes used: 0 / 2
Major fixes used: 0 / 1
Fix action: none

## Conformité au plan
- [x] **Les tâches 1 à 3 sont présentes, sans ajout** : deux textes en deux langues, les échecs gardés à part et affichés sous le bouton de B, « Réessayer » sans toucher à B.
- [x] **Regrouper `last` et `failed` dans un seul état** est un choix d'écriture que le plan ne nomme pas. Il est justifié : la place de la réponse se décide sur l'état du moment.
- [x] **Interdits du plan**, un par un :
  - Produit : seuls `card-list.tsx`, `fr.json` et `en.json` changent.
  - Les specs de s55 et s56 sont inchangées et vertes.
  - B garde son délai : `last` reste le même objet, donc la minuterie ne repart pas. Vu à l'écran : 10,1 s.
  - « Réessayer » n'est pas désactivé pendant l'envoi, et le verrou `undoing` évite un second envoi. Lu dans le code ; le double clic vient du relevé.
  - L'erreur est hors de la zone `role="status"`.
  - M7 n'est pas corrigé.
  - Aucun `.env` lu ni copié pendant cette revue.
- [x] **Faits vérifiés du plan** : ceux qui portent sur `card-list.tsx`, relus sur `dc7458d`, l'API (`_undo_since`, `OutcomeAnswer`), `selection.ts` et la spec de s55 sont exacts.
- [x] **Ticket fidèle à l'issue #129** (même date de mise à jour). Deux écarts, annoncés dans le ticket et le plan validé : AC2 est ajouté, et l'échec s'affiche tout de suite au lieu d'attendre B.

## Anti-hallucination
- [x] **Aucune référence inventée.** Ouverts et vérifiés : `onSelection.restore`, `isRefusal`, `Outcome.kept` (`{ refusal, count }`), `useErrorText`, `Message kind="error"`, `Button variant="secondary"`, et les clés `CardList.notRestored` et `CardList.retry`.
- [x] **Aucune logique plausible mais fausse.** Cas suivis dans le code :
  - A et B en attente ensemble, puis une troisième suppression ;
  - B remise avant l'échec de A ;
  - une action refusée pour toutes les cartes ;
  - un nouvel essai en vol pendant une autre action ;
  - le deck vide.
- [x] **Une suppression ne peut pas être aux deux places à la fois.** Les clés React sont uniques : une carte n'appartient qu'à une suppression en cours.
- [x] **Le code fait ce que disent ses commentaires.**

## Règles du projet
- [x] Conventions suivies : textes dans les deux langues (D-86), code affiché par `useErrorText` (D-150), composants de `web/components/ui`, aucune couleur en dur, messages de commit au bon format avec `[#129]`.
- [x] `docs/review-rules.md` est absent : aucune règle de revue propre au projet à appliquer.
- [x] Aucun ADR contredit, à ma lecture : le changement ne touche ni droit, ni API, ni donnée.
- [x] Outils : Playwright seulement, comme le dit le profil.
- [x] Design : aucun composant ni token nouveau. Écran regardé en Fiche et en Jeu. Axe sans défaut et aucun défilement horizontal à 320 px dans les trois styles, clair et sombre.

## Tests
- [x] **`docs/verif/`** ne contient que des `.md`. `ztp-gate` n'est pas installé : ses contrôles sont faits à la main.
- [x] **Relevé de vérification à jour** : `git diff --quiet d005f7b HEAD -- . ':(exclude)docs'` sort en 0, statut `complete`, codes de sortie à 0.
  - Repris sans relancer : `make check` (API 1012, site 71, 0 échec), types, style et build compris.
- [x] **Gel tenu** : la spec est identique à `cc23659`.
- [x] **Un test par critère**, nommé AC1 et AC2 : 2 sur 25. Les assertions portent sur l'effet (carte revenue, code affiché, délai), pas sur la présentation.
- [x] **Aucune des six formes creuses.** La réponse simulée d'AC2 a la forme exacte de l'API, et je l'ai comparée à un vrai refus (voir plus bas).
- [x] **Contrôle par neutralisation**, dans un clone temporaire :
  - Invariant : un échec reçu pendant que B a son bouton est gardé. J'ai remplacé `withAnswer(failed, cards, result)` par `failed` dans `undo()`.
  - Sur les quatre specs `undo-deletion*` : **4 rouges** (AC1 ligne 65 et AC2 ligne 111, bureau et téléphone), 10 verts.
  - Fichier restauré, `git diff --exit-code` à 0.
- [x] **Tests rendus inutiles** : aucun.

**Exécuté par cette revue**, sur `df3f2e9` : build de production sur 3057, API en mode `mock` sur 8057, `localhost` seulement, base jetable. Les quatre specs `undo-deletion*` : 14 verts.

## Régressions
- [x] **`/shared-cards`** utilise le même composant sans changement d'appel. Cette page retire la liste quand il ne reste aucune carte, donc le message d'échec partirait avec elle. Le comportement est antérieur : la page n'est pas dans le diff, et s56 l'avait écartée.
- [x] **`dropFailedUndo`** rend toujours un nouvel état, mais garde l'objet `last` de B : pas d'effet sur son délai.
- [x] **Les tests de s55 et s56** restent verts.

## F3 — un nouvel essai réussi pendant que B a encore son bouton
Vu à l'écran, en 1280 et 320 px, au clavier :
- L'échec de A et « Réessayer » partent, et A revient dans la liste.
- « 1 carte supprimée. » reste affiché et le bouton de B est le même élément du DOM.
- Le bouton de B part 10,15 s (1280) et 10,13 s (320) après la suppression de B.

**Le comportement est correct.** Le trou dans les tests, lui, reste ouvert : voir R2.

## Autres cas joués avec la vraie API
- **Demande de A retenue 21,5 s, B supprimée entre-temps** : l'API refuse vraiment. « Cette carte n'est plus accessible. (code : card_not_found) » s'affiche, sans « Réessayer », et B se remet normalement.
- **« Réessayer » plus de 20 s après** : la raison devient `card_not_found` et le bouton part. L'écran ne laisse pas la personne insister pour rien.

## Findings
- **R1 — minor** — `web/app/decks/[id]/card-list.tsx`, `retry()` — ouvert. Un nouvel essai qui échoue pour la même raison ne change rien à l'écran.
  - Constaté en coupant le réseau : après le clic, ni le message ni le bouton ne changent dans le DOM. Rien ne montre que la demande est partie, et une alerte inchangée ne devrait pas être annoncée de nouveau par un lecteur d'écran.
  - Classé minor : la place principale se comporte déjà ainsi depuis s55 (même mesure), et l'erreur affichée reste vraie.
  - Piste : retirer l'erreur pendant l'envoi, aux deux places, sans retirer le bouton.
- **R2 — minor** — `e2e/tests/undo-deletion-failed-meanwhile.spec.ts` — ouvert (suite de F3). Aucun test ne protège le cas F3.
  - Rejoué dans le clone : un `retry()` qui remplace le message et le bouton de B par « 1 carte remise. » laisse les 14 tests verts.
  - Le code livré est juste ; c'est une régression future qui passerait. La spec est gelée : à couvrir par un autre travail si on le juge utile.

**Remarque, sans constat** : après un « Réessayer » réussi au clavier, le focus revient au début de la page, car le bouton disparaît. Le relevé le note aussi.

## Not verified
- **`make test-e2e`** sur la stack Docker, les specs `selection`, `cards`, `labels` et `shared-cards`, et les types de `e2e/` : réservés au ship.
- **Repris du relevé, sans les rejouer** : l'anglais à l'écran, deux échecs à la fois, le double clic sur « Réessayer », deux cartes supprimées ensemble.
- **`/shared-cards`** : lue dans le code, pas ouverte.
- **Safari, Firefox, un vrai téléphone, un lecteur d'écran** : non testés.
- **Non lancés, réglés à `—`** dans `AGENTS.local.md` : `Deploy`, `Smoke test`, `Rollback`, `Secret scan`.

Gestes utiles pour une personne :
1. Sur un vrai téléphone, supprimer A, annuler, supprimer B aussitôt, passer en mode avion. L'échec de A doit apparaître sous le bouton de B. Rétablir le réseau et toucher « Réessayer » dans les 20 s qui suivent la suppression de A.
2. Refaire le même parcours avec VoiceOver : l'échec doit être annoncé une seule fois.

## État laissé
Dépôt et worktree inchangés : HEAD `df3f2e9`, `git status` vide. Mes serveurs sont arrêtés, les ports 3057 et 8057 sont libres, le clone est supprimé.

## Verdict
Max severity: minor
Ship allowed: yes
