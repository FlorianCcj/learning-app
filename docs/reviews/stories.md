# Stories Review — Learning App

> Relecture à contexte neuf de `docs/stories.md` contre `docs/prd.md`, après correction du découpage. Chaque constat est classé critical / major / minor. Ce rapport remplace le précédent.

**Portée.** Cette passe juge les corrections faites depuis la relecture complète, règle par règle, qui s'était conclue par « no » (constats G1 à G11 et m1 à m10). Le PRD n'a pas été reparcouru en entier contre le code.

**Sources relues**
- `docs/prd.md`, `docs/stories.md`, `docs/foundation.md`, `docs/decisions/README.md` : arbre de travail de `chore/stories-remaining-rules` au 2026-12-22, base `436e5a8`, modifications non commitées comprises. Empreintes sha256 : `03d603e8fac9…` pour le PRD, `62c800d52f15…` pour les stories.
- Intentions : `docs/intents/` n'existe pas et aucune story n'en lie. Le PRD est tout le périmètre approuvé.
- Décisions lues : D-21, D-35, D-38, D-39, D-42, D-43, D-44, D-56, D-61, D-67, D-71, D-80, D-108, D-115, D-116, D-153 à D-158.
- Issues 58 à 64 : ouvertes selon la consigne, pas lues sur GitHub.
- Code : `services/` (transferts, groupes, suivi, partage, accès, decks, exports, suppression de compte, liens de lecture), règle de succession, tables, `config.py`, écrans cités. **Rien n'a été exécuté.**

## Perimeter coverage

| PRD feature / accepted intent outcome | Covered by | OK ? |
|---|---|---|
| Réviser seul | s01 à s10 | oui ; défauts suivis : issue 64 |
| Partager | s11 à s19 | oui ; renommer un deck : s45 ; défauts suivis : issues 59, 62 |
| La classe | s20 à s23 | oui ; défauts suivis : issues 59, 62 |
| Ouvrir au public | s24 à s29 | oui ; défauts suivis : issues 58, 60, 61, 63 |
| Finir la classe | s31, s36 à s38 | oui |
| Finir le partage | s32 à s35, s42, s45 | oui |
| Finir l'import Anki | s39 à s41 | oui |
| Finir le catalogue | s43, s44 | oui |

**CA-01 à CA-106** : chacun est dans la ligne `Source` d'une seule story, revérifié. CA-89 et CA-90 sont « plus tard ».

- [x] Every feature of the PRD "In scope (core loop)" table is delivered by at least one story. Une règle non tenue a une story ou une issue, sauf G9 à G11 (mineurs, non tranchés).
- [x] Every linked intent is accepted and its outcome covered. Sans objet.

## Scope

- [x] Any change to a PRD exclusion has an explicit approved intent decision (aucun changement)
- [x] No story goes beyond the perimeter

## Story quality (s31 à s45)

- [x] Each story is an end-to-end shippable slice, not a technical layer. s35 mêle toutefois affichage et règle (n7).
- [x] Every acceptance criterion can become a test. AC1 de s45 est à borner (n12).
- [x] Agentic notes present and useful. Un fichier manque dans s36 (n3).
- [x] Complexity scored; no unsplit 5; every 4 states its risk (s35, s36, s39)

## The list as a whole

- [x] Dependency order executable : s31, s32, s33, s35, s34, s36 à s42, s45, s43, s44. Ni cycle, ni référence en avant. s45 passe avant s43, qui en dépend. Issues avant stories : 58 avant s34 et s38, 63 avant s38 ; le tableau et les dépendances disent la même chose.
- [x] Ids well-formed, unique and stable. Prochain numéro libre : s46. s30 est un ticket.
- [x] No overlap or duplication between stories

## Findings

Aucun critical, aucun major. Ordre conseillé : n1, n2 et n5 d'abord, car ils touchent les droits et des données d'élèves.

### Nouveaux constats

- **n1 · minor — s36 (AC6) — la déclaration d'enseignement quand un propriétaire part.**
  - AC6 l'efface quand on retire le rôle. La note permet aussi à un propriétaire de quitter le groupe, et rien ne dit ce que devient alors sa déclaration.
  - Dans le code, elle est gardée à part de l'appartenance : `leave_group` et `remove_member` (`services/groups.py:256-271`) n'y touchent pas. Aujourd'hui c'est sans effet, car seul le créateur enseigne.
  - Attendu : une personne qui quitte le groupe, ou en est retirée, perd le rôle et la déclaration. Si elle revient, elle est simple membre et ne voit pas le suivi, API comprise. À écrire en critère.
- **n2 · minor — s36, s37, s38 (AC3) — « le plus ancien » n'a pas de date.**
  - D-38 compte l'ancienneté depuis l'obtention du rôle. La migration de s36 garde un rôle, celle de s37 garde qui a nommé, mais aucune ne garde quand.
  - Le code date un modérateur par son entrée dans le groupe (`store/transfers.py:55-61`).
  - À ajouter aux notes de s36 et s37. Sinon s38 devra dater après coup des rôles déjà donnés.
- **n3 · minor — s36 — un endroit manque dans la liste du risque.** `share_with_group` (`services/sharing.py:163-168`) n'accepte que le créateur ou un modérateur. AC2 en dépend.
- **n4 · minor — s36 — « À confirmer au plan » encore ouvert.** Un propriétaire nommé reste membre : apparaît-il comme élève dans le suivi ? La note propose que non. À trancher, puis à écrire en critère : le total de la classe en dépend.
- **n5 · minor — s38 — trois effets de D-155 sans critère.**
  - Avant d'accepter, une personne extérieure ne voit que le nom du groupe et qui le propose : c'est dans les notes, pas dans un critère. Il faut un test, API comprise.
  - Le nouveau créateur ne voit pas le suivi tant qu'il n'a pas déclaré enseigner (conséquence de D-155, CA-76).
  - L'ancien créateur devient membre sans être passé par la page d'entrée. Son nom ne doit pas être montré tant qu'il ne l'a pas choisi (CA-67).
- **n6 · minor — s38 — ce que les issues 58 et 63 doivent porter.**
  - s38 prend son ordre de succession dans l'issue 58. Vérifier que l'issue cite D-155 : un simple membre compte comme lecteur, depuis sa date d'entrée.
  - L'issue 63 porte sur l'accès reçu par un dossier ou un groupe. D-155 date un membre par son entrée : cette dépendance semble bloquer s38 sans nécessité.
- **n7 · minor — s35 (AC6, AC7) — une règle dans une story d'affichage.**
  - Geler une demande n'est pas « voir la même chose ». Le risque écrit ne parle que des écrans oubliés.
  - La règle manque déjà dans le code livré (`answer` et `advance_transfers`, `services/transfers.py:142-210`), alors que D-80 dit que rien n'est transmis pendant ce délai. AC1 de s29 (CA-55) est pourtant coché.
  - Conseil : une issue ou une petite story à part, et s35 garde l'affichage. Sinon, ajouter ce second risque.
  - Deux cas ne sont pas dits : refuser pendant le gel, et le délai de réponse du créateur quand une personne préconisée lui est déjà indiquée.
- **n8 · minor — « Lire l'état des stories » — deux critères cochés contredits par une issue ouverte.**
  - AC5 de s04 (CA-09, issue 64) et AC1 de s27 (CA-52, issue 61).
  - La règle de la l. 17 compte donc ces CA comme terminés. AC3 et AC4 de s29 et AC5 de s15 ont été décochés pour la même raison. À décocher, ou à expliquer.
- **n9 · minor — D-155 — un troisième moyen d'entrer dans un groupe.** Accepter le rôle de créateur vaut accord pour entrer. D-116 ne cite pas D-155 dans « Completed or changed by », alors que le README des décisions le demande. Le PRD (l. 194-196) ne parle que d'une invitation ou d'un code.
- **n10 · minor — D-157 et D-158 — `docs/architecture.md` n'a pas suivi.** La l. 434 garde `CATALOG_SAMPLE_CARDS`, alors que D-158 dit que ce n'est pas un réglage ; le code ne l'a pas. Le schéma de la transmission (l. 254-261) ne montre pas le gel.
- **n11 · minor — s43 (AC2, AC3) — un changement non classé.** Changer les étiquettes publiques ou la langue d'un deck public change-t-il sa date de mise à jour ?
- **n12 · minor — s45 (AC1) — « partout où je le vois » est trop large.** La note garde l'ancien nom dans les notifications passées et dans « copié de ». Un signalement garde aussi le nom d'alors (`store/tables.py:647`). Écrire l'exception dans le critère.

### Toujours ouverts, non tranchés

- **G9 · minor — s14 — une carte seule se partage aussi en gestion et en propriété.** Le PRD (l. 151) dit « en lecture ou en édition ». `share-form.tsx:17` offre les quatre droits. À trancher, dans le code ou dans le PRD.
- **G10 · minor — s15, s19 — perdre un accès par un lien de lecture n'est pas annoncé** (PRD l. 187). `revoke_link` (`services/reading_links.py:108-117`) ne prévient personne, même avec un compte. À ajouter à l'issue 59, ou à écarter par écrit.
- **G11 · minor — s11, s20, s28 — les personnes déjà désignées ne sont proposées que pour un partage** (PRD l. 147), ni pour inviter dans un groupe, ni pour transmettre.
- **G12 · minor — s19 — créer un lien de lecture sur un dossier ne demande pas de confirmer** (`reading-links.tsx`). Est-ce « partager un label » (PRD l. 184) ? Ce point était dans G4 ; le titre de l'issue 62 ne parle que des groupes.

### Statut des constats précédents

| Constat | Statut | Preuve |
|---|---|---|
| G1 | clos | s45, placée avant s43 ; PRD l. 43 |
| G2, G3 | clos, suivis | issue 61 ; le défaut est toujours dans le code (`services/exports.py:48`) |
| G4 | clos, suivi | issue 62 ; reste G12 |
| G5 | clos, suivi | issue 63, AC3 de s29 décoché ; toujours vrai (`services/transfers.py:217-226`) |
| G6, G7 | clos, suivis | issue 64 ; toujours vrai (`decks/[id]/page.tsx:159`, `ended.tsx:47-55`). Reste n8 |
| G8 | clos | AC7 de s40 ; le manque dans `anki-report.tsx` est confirmé |
| G9, G10, G11 | ouverts | ci-dessus |
| m1 | clos | PRD l. 34 et « Reste à faire » : s31 à s45 et les issues, relecture règle par règle |
| m2 | clos | AC9 (deck et dossier ensemble), AC7 (deck hors du groupe) ; l'évolution par semaine est tranchée dans les notes de s31 |
| m3 | clos | D-157, AC6 et AC7 de s35 ; reste n7 |
| m4 | clos | critère retiré de s43 |
| m5 | clos | AC2 de s43 : un renommage change la date |
| m6 | clos | D-158, PRD l. 157, note de s43 |
| m7 | clos en partie | retirer un autre propriétaire : AC2 ; quitter : dans les notes (n1) ; élève dans le suivi : ouvert (n4) |
| m8 | clos | D-156, AC8 de s36 |
| m9 | clos | D-155, AC7 de s38 |
| m10 | clos | D-155, AC1 et AC3 de s38 |

### Cohérence des décisions 155 à 158

- **D-155** suit l'ordre de D-38. AC3 de s38 ne cite ni gestionnaire ni éditeur : c'est cohérent, car le code ne permet pas de donner ces droits sur un groupe. Écarts : n2, n9.
- **D-156** est cohérente avec D-39 et D-116. L'ancien créateur, qui devient propriétaire, devient aussi membre (notes de s38) : la règle tient.
- **D-157** est cohérente avec D-38, D-67 et D-80. Le délai d'annulation est de 30 jours par défaut : AC7 de s35 est donc jouable. Écarts : n7, n10.
- **D-158** modifie D-71, et le PRD suit. La page d'un deck public montre bien toutes ses cartes. Écart : n10.
- Les renvois dans D-38, D-39, D-67, D-71, D-80 et D-108 sont à jour ; il manque celui de D-116 (n9).

### Affirmations de code contrôlées dans les stories modifiées

Exactes : s31 (filtre par deck), s35 (`answer`, `advance_transfers`, `asked_at`), s36 (confusion entre créateur et propriétaire, créateur non membre), s38 (`_mine` ne trouve pas un groupe, nom unique par créateur), s40 (`anki-report.tsx`), s43 (aucune date de mise à jour en base), s45 (menu montré au créateur seul, `deck_name_max_chars`, geste de renommage d'une étiquette).

### Pour information, sans effet sur le verdict

- s01 à s29 n'ont pas de complexité notée, et copier une carte n'a pas de critère dans s14 : c'est livré.
- PRD l. 247 (« ne suppose jamais mon genre ») ne suit pas D-149.
- « Problem » et « Hypothesis to verify » restent à compléter dans le PRD, qui le dit lui-même.

### Limites

- Lecture seule : aucun test lancé, aucune issue lue sur GitHub.
- La couverture règle par règle vient de la relecture précédente. Seuls ses constats et ce qui a changé ont été recontrôlés.

### Corrections faites après cette relecture

Ajout de l'auteur des stories, **non relu** par la relecture ci-dessus. Les empreintes données en tête sont celles d'avant ces corrections.

- Corrigés dans les stories, le PRD, D-116 et l'architecture : n1, n2, n3, n5, n6, n8, n9, n10, n12.
- n7 : le second risque est écrit dans s35, qui garde la règle du gel.
- Encore à trancher : n4 (s36), n11 (s43), les deux cas de n7 (s35), et G9 à G12.

## Verdict

G1 à G7, qui bloquaient, ont chacun une story ou une issue. Il reste des constats mineurs. Le découpage peut servir. Je conseille de corriger n1, n2 et n5 avant les plans de s36, s37 et s38, et de trancher n7 avant celui de s35.

Max severity: minor
Stories ready: yes
