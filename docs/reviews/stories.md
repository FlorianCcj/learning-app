# Stories Review — Learning App

> Relecture à contexte neuf de `docs/stories.md` contre `docs/prd.md` et l'intention acceptée i001. Chaque constat est classé critical / major / minor. Ce rapport remplace le précédent et reprend ses constats ouverts.

**Deux passes, le 2026-12-22.** La première a jugé tout le découpage de s46 à s53. La seconde, par le même relecteur, a contrôlé les corrections. D'autres corrections ont suivi (q1 à q9) : **elles n'ont pas été relues**.

**Portée.** Liste complète appliquée à s46 à s53, et à leurs conflits avec s01 à s45. Pour s01 à s45, le rapport précédent est repris ; ses constats ouverts, ou corrigés sans relecture, sont recontrôlés.

**Sources relues** : tout vient de la branche `chore/stories-internal-sign-in`, base `f9b1311`, modifications non commitées comprises.
- `docs/prd.md` : version de la base, sha256 `94bcf9e26775…`.
- `docs/intents/i001-internal-sign-in.md` : `validated: yes`, 2026-12-22T18:33:56Z, source `repo`. Comparé ensuite à la version validée, hors du relecteur : seule la partie « Stories » a changé.
- `docs/stories.md` : version non commitée, sha256 `034f6d4211ff…` à la première passe. Après les dernières corrections : `c2412299557b…`.
- D-159 à D-163, et les décisions qu'elles touchent : D-14, D-45, D-62, D-63, D-64, D-73, D-79, D-85, D-88, D-89, D-116, D-117, D-151, D-152.
- `docs/deployment.md`, des extraits de `docs/architecture.md`, `.env.example`, et le code cité de `api/`, `web/` et `e2e/`.
- **Rien n'a été exécuté**, et les issues GitHub n'ont pas été lues.

## Perimeter coverage

| PRD feature / accepted intent outcome | Covered by | OK ? |
|---|---|---|
| Réviser seul | s01 à s10 | oui ; issue 64 |
| Partager | s11 à s19 | oui ; issues 59, 62 |
| La classe | s20 à s23 | oui ; issues 59, 62 |
| Ouvrir au public | s24 à s29 | oui ; issues 58, 60, 61, 63 |
| Finir la classe | s31, s36 à s38 | oui |
| Finir le partage | s32 à s35, s42, s45 | oui |
| Finir l'import Anki | s39 à s41 | oui |
| Finir le catalogue | s43, s44 | oui |
| **i001 : démarrer en production sans réglage Google** | s46 (AC1, AC2) | oui |
| **i001 : s'inscrire, se déconnecter, revenir sur un autre appareil, tout retrouver** | s46 (AC3, AC6) ; se déconnecter existe déjà (`routes/auth.py:143`) | oui |
| i001 : le compte (adresse non vérifiée, une adresse par compte, âge, essais limités) | s46 | oui |
| i001 : l'adresse n'ouvre aucun partage | s46 (AC10), s50 | oui |
| i001 : mot de passe oublié | s47, s48, s53 | oui |
| i001 : administrateurs | s49, s51 | oui |
| i001 : signalements de ses propres decks | s52 | oui |

- [x] Every feature of the PRD "In scope (core loop)" table is delivered by at least one story
- [x] Every linked intent is accepted and its outcome covered ; source `repo`, pas de tracker

## Scope

- [x] Any change to a PRD exclusion has an explicit approved intent decision. Aucune exclusion n'est rouverte. Les règles changées sont toutes dans « Scope decisions » de i001. Relier un compte à Google reste dehors.
- [x] No story goes beyond the perimeter. Les ajouts à l'intention sont écrits dans une décision (p5).

## Story quality (s46 à s53)

- [x] Each story is an end-to-end shippable slice, not a technical layer
- [x] Every acceptance criterion can become a test. AC4 de s50 a été borné après la seconde passe (q3).
- [x] Agentic notes present and useful. Une affirmation fausse dans s50, corrigée ensuite (q2).
- [x] Complexity scored ; no unsplit 5 ; every 4 states its risk. s48 est passée à 4 ; s46 et s53 disent quand se découper (p6, q6).

## The list as a whole

- [x] Dependency order executable. Ni cycle, ni référence en avant.
- [x] Ids well-formed, unique and stable. Prochain numéro : s54, exact.
- [x] No overlap or duplication between stories. s46 (AC10) empêche une adresse d'ouvrir un accès, s50 cesse de la proposer.

## Findings

Aucun critical. Trois majors en deux passes : p1 et p2 clos par le relecteur ; q1 corrigé, à confirmer par une relecture.

### Première passe

| Constat | Gravité | Sujet | Statut | Preuve |
|---|---|---|---|---|
| p1 | major | Après un changement de mot de passe, les anciens codes et questions servaient encore | clos | s48 AC2 et AC8, s53 AC3 et AC9, D-160 |
| p2 | major | s52 après la mise en ligne trahirait la promesse du formulaire de signalement | clos | s52 passe avant la mise en ligne (en-têtes de `docs/stories.md`) |
| p3 | minor | L'annonce d'une demande pouvait être coupée | clos | s53 AC10, D-160 |
| p4 | minor | Texte d'inscription à changer avec les questions | clos | s53 AC11 |
| p5 | minor | Ajouts que l'intention ne dit pas | clos en partie | Écrits dans D-159 à D-161. **À confirmer par la personne :** refuser de démarrer si Google est choisi en production ; retaper son mot de passe pour retirer le rôle d'administrateur |
| p6 | minor | s46 très large | clos | consigne de découpage dans ses notes |
| p7 | minor | Adresse déjà prise, avec le faux Google | clos | note de s46 |
| p8 | minor | AC4 de s50 trop large | clos en partie, puis q2 et q3 | s50 |
| p9 | minor | Un compteur d'essais ou plusieurs | clos en partie, puis q1 et q4 | s46, s48 AC9, D-160 |
| p10 | minor | Tests touchés par les administrateurs | clos | notes de s49 et s51 |
| p11 | minor | Codes illisibles après un changement de secret | clos | s48 AC10 |
| p12 | minor | Renvois entre décisions | clos | D-45, D-79, D-88, D-116, D-117 |
| p13 | minor | AC8 de s51 difficile à tester | clos | écrans nommés |
| p14 | minor | En-têtes en désaccord | clos | en-têtes ; ligne du PRD confiée à s46 |
| p15 | minor | Conflits avec s11, s20, s35, s44 et CA-42 | clos | notes de s35, s44, s46 et s50 |

Le relecteur juge que retirer toutes les questions après un changement de mot de passe est le bon choix : les garder laisserait servir des réponses choisies par quelqu'un d'autre.

### Seconde passe

Corrigés après la passe, **sans nouvelle relecture**.

| Constat | Gravité | Sujet | Correction |
|---|---|---|---|
| q1 | major | Un compteur d'essais commun au pseudonyme et à l'adresse dirait à qui est une adresse (D-60). Le conseil venait de p9 | s46 AC8 et D-159 : on compte par identifiant saisi. s53 fait de même |
| q2 | minor | `person_unknown` ne sert pas à transmettre un deck ; `aboutEmail` concerne s46 | notes de s50 et s46 |
| q3 | minor | AC4 et AC5 de s50 se contredisaient | AC4 vaut pour une instance sans Google |
| q4 | minor | Changer son mot de passe quand la connexion est bloquée : pas de critère | s47 AC6 |
| q5 | minor | Qui connaît le mot de passe peut le changer le premier et garder le compte | limite acceptée, écrite dans D-160 |
| q6 | minor | s48 et s53 ont grossi | s48 notée 4, risque nommé ; consigne de découpage dans s53 |
| q7 | minor | Un code utilisé remplace toute la série | note de s48 ; nombre à fixer au plan |
| q8 | minor | Garder l'empreinte de tous les codes d'installation ; avertir le dernier administrateur dès s49 | note et AC10 de s49 |
| q9 | minor | Ajouts à l'intention sans trace | dit dans D-160 et D-161 |

### Décisions et code contrôlés

- **D-159 à D-163** suivent l'intention, hors p5. Aucune ne contredit une autre.
- **Exact dans le code :**
  - s46 : les endroits qui supposent l'adresse vérifiée, deux comptes possibles avec la même adresse, `cryptography` déjà présent. Un pseudonyme ne peut pas contenir `@` : pas de confusion avec une adresse à la connexion.
  - s47 : `sign_out_everywhere` ferme toutes les sessions.
  - s48 : `Context.key_for` dépend de `SESSION_SECRET`.
  - s49 : `is_admin` et `read_profile` lisent la configuration.
  - s50 : `share`, `_read`, `_invite` et `fake_sign_in`.
  - s52 : `_not_on_my_deck`, `_not_mine`, `seen_by`, et la promesse vérifiée par `moderation.spec.ts:30`.
  - Ajouté à la seconde passe : `IMPOSED`, `preview`, le compteur à la minute, les fichiers qui utilisent `ADMIN_GOOGLE_IDS`.
- Une seule affirmation fausse, corrigée ensuite : q2.

### Constats du rapport précédent

| Constat | Statut | Preuve |
|---|---|---|
| n1 | clos | AC8 de s36 |
| n2 | clos | dates dans les notes de migration de s36 et s37 |
| n3 | clos | `share_with_group` cité dans le risque de s36 |
| n4 | **ouvert** | s36 : « À confirmer au plan » (élève dans le suivi) |
| n5 | clos | AC8, AC9 et AC10 de s38 |
| n6 | clos en partie | s38 ne dépend plus de l'issue 63 ; contenu de l'issue 58 non lu |
| n7 | **ouvert en partie** | risque écrit dans s35 ; deux cas encore « À confirmer au plan » |
| n8 | clos | AC5 de s04 et AC1 de s27 décochés |
| n9 | clos | D-116 cite D-155 ; PRD l. 196 |
| n10 | clos | `CATALOG_SAMPLE_CARDS` absent de l'architecture ; gel décrit l. 261 |
| n11 | **ouvert** | s43 : « À confirmer au plan » (étiquettes publiques, langue) |
| n12 | clos | AC1 de s45 nomme les écrans ; exceptions dans les notes |
| G9 | **ouvert** (minor) | `share-form.tsx:17` offre toujours les quatre droits sur une carte |
| G10 | **ouvert** (minor) | `revoke_link` (`services/reading_links.py:108`) ne prévient personne |
| G11 | **ouvert** (minor) | personnes déjà désignées proposées seulement dans `access-panel.tsx` |
| G12 | **ouvert** (minor) | créer un lien de lecture ne demande pas de confirmer |

### Limites

- Lecture seule : aucun test lancé, aucune issue lue.
- s01 à s45 n'ont pas été relues règle par règle. Leur couverture vient du rapport précédent.

## Verdict

L'intention est couverte, l'ordre est faisable et rien ne sort du périmètre approuvé. Le découpage peut servir.

Les deux lignes ci-dessous sont le verdict de la seconde passe. Le major est q1, corrigé depuis ; seul un relecteur peut le clore.

Max severity: major
Stories ready: yes
