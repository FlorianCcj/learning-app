# Review — Story s50-no-email-sharing

> Fresh-context review. Each issue classified: critical / major / minor.
> Diff reviewed: `git diff origin/dev...HEAD` = `9d45b463a98ff9c4c1b44e5a90c256354a2ebcf7...d2025aa8d2b736a17e21eb0334b402e227f10ebe`, la story entière.

Review status: complete
Reviewed head: d2025aa8d2b736a17e21eb0334b402e227f10ebe
Review scope: story

## Fix history

| Attempt | Trigger | Before | After | Status | Duration / evidence |
| --- | --- | --- | --- | --- | --- |

Critical fixes used: 0 / 2
Major fixes used: 0 / 1
Fix action: none

## Plan compliance
- [x] Les neuf tâches sont dans le diff, rien en plus.
- [x] Interdits, vérifiés un par un :

| Interdit | Constat |
| --- | --- |
| Tests gelés de s46 à s49 et de s52 | Diff vide sur les 13 fichiers listés |
| Tests existants | Un seul fichier touché, `messages.test.ts`, par ajout |
| `store/`, `services/notifications.py`, `domain/accounts.py` | Diff vide |
| Lecture d'une personne avant le refus | Aucune, voir plus bas |
| « Pseudonyme ou e-mail » et l'aide française de la liste | Inchangés |
| Migration, paquet, réglage | Aucun |
| `openapi.json` et `schema.ts` | Régénérés dans une copie : identiques |
| Fichiers `.env` ; adresses autres qu'`example.com` | Respecté |

## Anti-hallucination
- [x] Références ouvertes : `looks_like_email`, `clean_email`, `Refused`, `getInstance`, `useAction`, `useSend`, `attempt`, `fieldOf`, `Message`, `find_by_pseudonym`, `verified_email`. Toutes existent, avec la bonne signature.
- [x] **`share`, par lecture.** L'ordre est : compte, objet, `can_give`, refus, puis `check_content`, `find_by_email`, `share_with_self` et `find_by_pseudonym`. La condition ne lit que le texte tapé et le réglage. La seule personne lue avant est celle qui partage.
- [x] **`_read`** cherche chaque ligne comme un pseudonyme, adresses comprises. Aucune ne peut correspondre, et le travail est le même pour toutes.

## Les portes par où une adresse pourrait entrer

App lancée en `AUTH_MODE=password`, sur une base remplie d'abord avec le faux Google.

| Porte | Résultat sans Google |
| --- | --- |
| Partager | 422, `share_needs_pseudonym` |
| Aperçu, inviter dans un groupe | Ligne `unknown`, rien d'envoyé |
| Créer un groupe | Même lecture de la liste : tenu par AC2 |
| Transmettre la Création | 404, le même pour trois adresses |
| Liens et codes de groupe, partage avec un groupe, imports | Aucun champ ne prend d'adresse (lecture) |
| Invitation en attente, puis inscription par mot de passe avec cette adresse | Deck et groupe : 404. Aucune invitation ni notification |
| Compte Google qui avait déjà un accès | Le garde |
| Ancienne invitation, deck et groupe | Vue par son auteur, annulée (204) |

**Adresse avec compte Google, avec compte à mot de passe, sans compte, ou la mienne** : même statut, même corps, mêmes en-têtes hors date, sans `limit`. L'aperçu ne change que par le texte recopié. Les essais sont comptés avant la route, sans lire le corps.

**Saisies** : celles du plan, et 25 autres (espaces invisibles, `%40`, domaine accentué, IP entre crochets, deux `@`, plus de 254 caractères, liste dans le champ de partage). Aucune adresse n'est acceptée. Une forme inhabituelle reçoit `person_unknown` ou `invalid_request`, sans dépendre d'un compte.

## Rules compliance
- [x] Règles des zones `api` et `web` respectées. `docs/review-rules.md` : absent.
- [x] D-62, D-64, D-88, D-116 et D-163 suivies. Aucun ADR ne manque.
- [x] Outils du profil seulement (Playwright).
- [x] Design : aucun composant ni token ajouté. Vingt textes comparés à `design.md`, mot pour mot. Les phrases de `notSentYet` ont été lues à l'écran.

## Tests
- [x] `docs/verif/` ne contient qu'un relevé `.md`.
- [x] Relevé à jour : `git diff --quiet 3d503bc9… HEAD -- . ':(exclude)docs'`, code 0, statut `complete`. Le seul code non nul est l'essai prévu pour échouer. Repris sans relancer : `make check` (1012 tests API, 70 site, types, build), `make test-turso` (1012), `invitees.spec.ts` (2). `ztp-gate` n'est pas installé : contrôles faits à la main.
- [x] Gel tenu : diff vide entre d3b7deb et HEAD sur les deux fichiers gelés.
- [x] Un test par critère pour AC1, AC2, AC3 et AC5 ; AC4 est un `UI check`. 9 tests sur 25, aucun test de composant.
- [x] Neutralisation, dans une copie hors du dépôt, sur les quatre fichiers de l'API. Départ : 7 tests verts.

| Règle retirée ou changée | Rouges |
| --- | --- |
| **Le refus de `share` retiré** (le point central), puis inversé | 4, 5 |
| Refus avant les droits ; après `share_with_self` | 1, 2 |
| Adresses toujours lues dans une liste ; `_read` oublie le réglage | 3, 3 |
| Adresse écrite deux fois redevenue « doublon » | 1 |
| Mode toujours vrai ; toujours faux | 6, 3 |
| `off` accepté ; `google` oublié | 1, 1 |
| L'instance annonce `google_sign_in` à la place | 2 |
| Adresse en majuscules acceptée | 1 |
| Un texte de plus parle d'adresse | 1 (site) |

  La copie des sources de l'API a été comparée au commit après les essais : identique. Le dépôt n'a jamais été modifié.
- [x] Aucun test rendu inutile : ceux du partage par adresse prouvent AC5.

Sans test automatique, et c'est écrit dans le plan : l'écran choisit le bon texte sans Google (AC4). Une régression ne se verrait qu'à l'œil.

## Écrans regardés

Build de production sur 127.0.0.1:3150, API sur 8150, Chromium.

- **AC4** : accès d'un deck, d'une carte et d'une étiquette, `/groups/new`, page d'un groupe, « Moi > Groupes », en français et en anglais. Aucun mot sur l'adresse dans les textes, les noms accessibles ni les attributs : à l'ouverture, après une adresse refusée, après un pseudonyme inconnu et après l'aperçu. Le texte tapé et le focus sont gardés. Axe ne signale rien.
- **AC5**, faux Google : libellé, aide, partage, ma propre adresse et badge « adresse » comme avant. Seuls changent les textes et l'envoi prévus pour les deux modes.
- **Envoi en deux temps** :

| Essai | Résultat |
| --- | --- |
| Double-clic, ou deux clics de 60 à 300 ms | Rien ne part : l'aperçu pousse le bouton plus bas |
| Deux appuis au clavier, 150 ms ; Entrée répétée, 260 ms | **Le groupe est créé** (F1) |
| Liste changée ou vidée pendant l'aperçu, avec une ligne fausse | Rien ne part, rien ne s'affiche (F2) |
| Liste juste, changée pendant l'aperçu | **L'ancienne liste part** (F2) |
| « Voir l'aperçu » lent, puis « Créer » | Le message s'affiche, puis disparaît (F3) |
| Aperçu refusé par le réseau | Rien ne part, erreur affichée. Elle reste ensuite (F4) |
| Nom vide | Refusé au second appui, limite connue du design |
| Doublon seul | Part tout de suite, comme prévu |
| Focus et zone annoncée | Focus sur le bouton ; zone présente avant son contenu |

## Regressions
- [x] `read_invitees` et `person_unknown` n'ont pas d'autre appelant touché. `InviteesForm` et `ShareForm` reçoivent `byAddress` partout.

## Documents
- [x] `.env.example`, `docs/deployment.md`, CA-40 et CA-43 : chaque phrase changée est vraie.
- [ ] `docs/prd.md`, règle sur la liste : imprécise (F5). `docs/architecture.md` : une phrase fausse pour les groupes (F6). `docs/stories.md` : fausse dès la fusion (F7).

## Findings

Aucun de ces points ne laisse passer une adresse.

- **F1** — minor — `web/components/groups/invitees-form.tsx:63` — deux appuis rapprochés au clavier envoient sans que personne ait pu lire l'aperçu : le second arrive juste après la réponse. Les lignes ignorées se perdent, comme avant la story. À corriger : ne pas compter un appui répété (`event.repeat`) ou trop proche de l'affichage. — open
- **F2** — minor — `web/components/groups/invitees-form.tsx:64` — la liste est lue avant l'aperçu et n'est pas relue après. Si elle n'a que des lignes justes, une personne retirée pendant l'attente est quand même invitée. Sur la page d'un groupe, une ligne ajoutée pendant l'attente est effacée sans être envoyée. L'effacement existait déjà ; l'aperçu allonge l'attente. Avec une ligne fausse, l'appui ne montre rien du tout. À corriger : après l'aperçu, si la liste a changé, ne rien envoyer et le dire. — open
- **F3** — minor — `web/components/groups/invitees-form.tsx:52` — un aperçu demandé avant « Créer », mais reçu après, retire « Rien n'est encore envoyé ». Il n'y a que l'aperçu, et rien ne dit que l'appui n'a rien envoyé. — open
- **F4** — minor, **cause plus ancienne** — `web/components/groups/invitees-form.tsx:99` — les deux boutons gardent chacun leur erreur. Après un aperçu refusé puis un envoi réussi à moitié, on lit « la connexion a échoué » sous « Rien n'est encore envoyé », alors que le réseau est revenu. Proche de l'issue 88. — open
- **F5** — minor — `web/messages/fr.json`, `en.json` (`notSentYet`) et `docs/prd.md:195` — avec un doublon et une ligne fausse, le message dit « 1 ligne sera ignorée », mais deux lignes portent « ignoré ». Le PRD dit de même « Si des lignes sont ignorées », alors qu'un doublon seul part tout de suite. À corriger : « 1 ligne n'est pas reconnue » dans les deux langues, et « non reconnues » dans le PRD. — open
- **F6** — minor — `docs/architecture.md:291` — les anciennes invitations « s'effacent seules, à leur date » : vrai pour un partage, faux pour un groupe. `delete_old_group_invitations` attend encore 30 jours après la date, donc 60 en tout ; le plan le disait. — corrigé après la revue (81b270a), documents seulement ; cette correction n'a pas été relue
- **F7** — minor — `docs/stories.md:12` — « s50 […] reste à faire […] la dernière que la mise en ligne attend » est vrai aujourd'hui et faux dès la fusion. Pour s46 à s49 et s52, la branche suivante a corrigé. Ici, aucune story n'est attendue ensuite avant la mise en ligne. À corriger dans la PR : s50 livrée, plus aucune story attendue, le reste dans « Open points » de `docs/deployment.md`. — corrigé après la revue (81b270a), documents seulement ; cette correction n'a pas été relue

Hors de la story, sans issue trouvée :
- une liste de plus de 200 lignes perd la fin sans un mot, et `notSentYet` ne la compte pas ;
- transmettre la Création à un pseudonyme inconnu renvoie `person_not_found`, que le site ne connaît pas ;
- un groupe sans nom affiche « Donnez un nom à ce deck. ».

## Not verified

| Quoi | Pourquoi | Geste à faire |
| --- | --- | --- |
| `groups.spec.ts`, `sharing.spec.ts` et `invitees.spec.ts` à cette revue | Le navigateur est lancé à part ; repasse au ship | `make test-e2e` avec le filtre du plan |
| Le vrai Google | Aucun client réglé ; seul le réglage est testé | À refaire quand Google reviendra |
| Six thèmes, 320 et 375 px | Repris du relevé, un seul thème regardé ici | — |
| Turso | Repris du relevé, non relancé | — |
| Lecteur d'écran, Safari, Firefox, vrai téléphone | Seul Chromium a servi | VoiceOver dans Safari : « Créer le groupe » avec une ligne fausse, entendre « Rien n'est encore envoyé » |
| Une touche vraiment maintenue (F1) | Répétition simulée, sans le délai du système | Coller une ligne fausse, appuyer deux fois vite sur Espace |
| `make test-stack`, `make security` | Ils tournent en CI | Lire leur résultat sur la PR |

Commandes à `—` dans `AGENTS.local.md`, donc non lancées : `Deploy`, `Smoke test`, `Rollback`, `Secret scan`.

Nettoyage : les deux serveurs sont arrêtés, le dossier de travail est supprimé, `git diff --exit-code` et `git status` sont propres.

## Verdict
Max severity: minor
Ship allowed: yes
