# Review — Story s55-fix-undo-deletion

> Revue en contexte neuf. Chaque constat est classé : critical / major / minor.
> Diff relu : `git diff origin/dev...HEAD`, soit `63f3b23..d50cf53` (toute la story)

Review status: complete
Reviewed head: d50cf53c64b05a8f54bd7d92f263e1c73534434e
Review scope: story

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | major (M1, M2 et M3, demandé par la personne) | d50cf53c64b05a8f54bd7d92f263e1c73534434e | — | started | 2026-12-26T11:14Z |

Critical fixes used: 0 / 2
Major fixes used: 1 / 1
Fix action: review

## Conformité au plan
- [x] Les deux tâches sont là, rien de plus. Un seul fichier de produit change : `web/app/decks/[id]/card-list.tsx`.
- [x] Interdits respectés, vérifiés un par un :
  - aucun autre fichier de produit : ni API, ni `use-send.ts`, ni autre bouton ;
  - aucun texte nouveau dans `web/messages/` ;
  - bouton non désactivé pendant l'envoi ;
  - erreur hors de la zone `role="status"` ;
  - aucun `.env` dans le worktree ni dans le diff, sauf `.env.example`.
- [ ] « Verified facts » : les faits du tableau dont dépend le code sont exacts. Une affirmation de la tâche 2 est fausse, « Toute action suivante remplace `last` » : voir M2.

## Anti-hallucination
- [x] Aucune référence inventée. Ouverts : `useAction`, `Refusal`, `Outcome`, `onSelection.restore`, `isRefusal`, `useErrorText`, `Message`, `Button`, et `createCards`, `allowedErrors` côté tests.
- [ ] Logique plausible mais fausse : deux cas, M1 et M2.
- [x] Le cœur tient : refus gardé dans `last`, minuterie arrêtée dès l'envoi, demande créée derrière le verrou.

## Règles
- [x] Conventions suivies : aucun texte en dur, erreur par `useErrorText` avec son code (D-150), composants et classes existants.
- [x] `docs/review-rules.md` absent : aucune règle de projet appliquée.
- [x] Aucune décision contredite (D-84, D-86, D-100, D-105, D-150 regardées).
- [x] Seul outil utilisé : `playwright`, celui du profil.
- [x] Design system respecté : `Button` et `Message` existants, aucune couleur ni token ajouté.

## Tests
`ztp-gate` n'est pas installé : ses contrôles sont faits à la main.

- [x] `docs/verif/` ne contient que sa fiche `.md`.
- [x] Fiche à jour, prise comme preuve : l'arbre `fae4d14` est identique à HEAD hors de `docs/`, statut `complete`, codes de sortie à 0. Repris sans relancer : `make check` (API 1012 réussis, site 71 réussis, types et build compris).
- [x] Gel tenu : `e2e/tests/undo-deletion.spec.ts` est identique à `2164a68`.
- [x] Un test par critère, nommé par son id. 2 tests sur 25.
- [x] Contrôle par neutralisation, dans une copie hors du dépôt, sur un build de production. Seul le fichier gelé a été lancé, en bureau et en téléphone :

| Build | Résultat |
|---|---|
| Code de la story | 4 réussis sur 4 |
| Refus lu dans `useAction` au lieu de `last` | 2 rouges : AC1, ligne 70, l'ancienne erreur reste |
| Demande créée hors du verrou | 2 rouges : AC2, ligne 101, 2 demandes au lieu d'une |

  Le worktree n'a jamais été modifié (`git diff --exit-code` propre). Copie supprimée, serveurs arrêtés.
- [x] Aucun test rendu inutile : `selection.spec.ts` couvre l'annulation qui réussit.

## Écrans
Ouverts par moi, Chromium, 1280 px, français, build de production, horloge réelle :

| Cas | Vu |
|---|---|
| Suppression sans échec | Le bouton part après 9,9 s |
| Échec, 11 s plus tard | L'erreur et le bouton sont encore là |
| Refus 429, puis 502, puis réussite | `too_many_requests`, `http_502`, puis « 1 carte remise. » sans erreur. Réponses simulées dans le navigateur |
| Échec, puis suspension groupée | L'erreur et le bouton partent |
| Échec, puis étiquette posée sur une autre carte | L'erreur et le bouton **restent** : M2 |
| Deuxième annulation pendant la première | Clic **ignoré**, carte perdue : M1 |

Captures de l'implémenteur regardées : 320 px français Fiche clair, 1280 px anglais Jeu sombre, et `late-2`. Rien de cassé. Les autres, le clavier et axe sont repris de la fiche.

## Régressions
- [ ] Une régression étroite : M1.
- `CardList` sert aussi à `web/app/shared-cards/page.tsx` : même composant, mêmes effets, page non ouverte.

## Constats
- M1 — **major** — `web/app/decks/[id]/card-list.tsx:105` et `:223` — **Une seconde annulation est ignorée sans rien dire tant que la première attend sa réponse.** Le verrou vaut pour le bouton, pas pour la suppression visée.
  - Reproduire : supprimer « ADN », annuler avec une réponse lente, supprimer « ARN », annuler.
  - Vu avant la story : 2 demandes, les deux cartes reviennent. Vu maintenant : 1 demande, aucune erreur ; quand la première réponse arrive, « 1 carte remise. » prend la place, le bouton part et « ARN » reste supprimée.
  - Pourquoi pas critical : il faut que la première demande traîne pendant toute une nouvelle suppression, elle-même acceptée. Mais c'est un échec muet, ce que l'issue corrige.
  - Piste : un verrou par suppression, et une réussite qui ne remplace `last` que s'il s'agit encore de la même suppression (règle aussi M3). — open
- M2 — **major** — `web/app/decks/[id]/card-list.tsx:180-188` — **Après un échec, l'erreur et le bouton ne partent pas à toute action suivante, contrairement à AC1 et au plan.** Poser des étiquettes sur les cartes choisies ne passe pas par `run()` et ne touche pas à `last`.
  - Vu : l'étiquette est posée, « Rien n'est enregistré : la connexion a échoué. Réessayez. » reste affiché, sans limite de temps puisque la minuterie est arrêtée.
  - Lu, non essayé : même effet pour les actions du menu d'une carte autres que supprimer (`card-actions.tsx:66-70`).
  - Effet limité : le message parle toujours de l'annulation, rien n'est perdu.
  - Piste : effacer `last` quand les étiquettes sont posées, ou dire dans le critère quelles actions comptent. — open
- M3 — minor — `web/app/decks/[id]/card-list.tsx:99-112` — Une annulation qui **réussit** après une autre suppression retire le bouton de celle-ci. Vu à l'identique avant la story : pas une régression, et la fiche le dit. Le commentaire « Une autre action faite entre-temps garde sa place » n'est vrai qu'en cas d'échec. — open
- M4 — minor — `e2e/tests/undo-deletion.spec.ts` — Aucun test ne voit la minuterie normale : sans elle, le bouton resterait pour toujours et tout resterait vert (lu). Elle marche aujourd'hui, vue à l'écran. — open
- M5 — minor — `e2e/tests/undo-deletion.spec.ts:48` — Le test cherche les mots de l'erreur en plus de son code, et deux scénarios là où la doctrine en demande un. Déjà dit à la revue des tests ; la raison du plan tient. Gelé : rien à changer maintenant. — open

## Non vérifié
- **`make test-e2e`** sur la stack Docker : prévu au ship, non lancé.
- **Safari, Firefox, un vrai téléphone** : seul Chromium a servi. À faire : sur un téléphone, supprimer une carte, passer en mode avion, annuler, lire l'erreur, rétablir le réseau, réessayer dans les 20 s.
- **Lecteur d'écran** : à faire avec VoiceOver, écouter l'erreur après un premier échec, puis après un second. Le texte ne change pas la deuxième fois : il n'est peut-être pas relu.
- **Vraie limite de demandes (429)** et plus de 500 cartes d'un coup : non essayés contre l'API.
- **Réponse perdue alors que la carte est revenue** : limite connue, notée dans le plan.
- **Page des cartes partagées avec moi** : à ouvrir, supprimer une carte, annuler sans réseau.
- `make test-stack`, `make security`, `make test-turso` : non lancés, ni Docker ni l'API ne changent.
- `Deploy`, `Smoke test`, `Rollback`, `Secret scan` : `—` dans `AGENTS.local.md`, non lancés.

## Verdict
Max severity: major
Ship allowed: yes
