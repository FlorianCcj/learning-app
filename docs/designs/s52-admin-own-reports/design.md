---
validated: yes
---

# Design — s52-admin-own-reports

**Écrans dérivés, donc sans maquette.** Les deux écrans existent déjà. Ils gardent leur structure, leurs champs et leurs boutons : seuls un message et une étiquette changent. Les dessiner montrerait deux fois le même produit. Ils seront regardés en vrai à la fin d'Execute.

**Dessiné avec les réponses recommandées** aux questions de la recherche (`docs/research/s52-admin-own-reports.md`). **Q1**, **Q2** et **Q3** marquent ce qui en dépendait. **Réponses données le 2026-12-23 : le design tel qu'il est écrit.**

## Écrans

| Écran | Adresse | Ce qui change |
|---|---|---|
| Signaler | `/decks/[id]/report` | Le message en tête (AC5) |
| Modération | `/moderation` | L'étiquette des commentaires reçus. La liste contient en plus les signalements de mes propres decks (AC1, AC3) |
| Mes signalements | `/me/reports` | Rien : « Vous » y reste juste |
| Page du deck | `/decks/[id]` | Rien |

## Signaler

De haut en bas, comme aujourd'hui :

| Élément | Composant | Détail |
|---|---|---|
| Qui voit le signalement | `Message` `note` | **Nouveau texte (Q1).** Même place, avant les champs |
| Motif | `SelectField` | Inchangé |
| Ce qui pose problème | `TextAreaField` | Inchangé |
| Envoyer le signalement | `Button` principal | Inchangé |

**Le message est le même sur tous les decks**, même si le deck est à un administrateur. Un texte différent dirait qui est administrateur.

**Pourquoi ce texte.** Il a la longueur d'aujourd'hui, à une quinzaine de caractères près, et deux phrases. « Personne d'autre » garde ce que la promesse a d'utile : une personne qui a créé le deck sans être administrateur ne voit rien. « Ce que vous écrivez » couvre aussi les commentaires ajoutés ensuite. Il reste vrai si la personne qui a créé le deck devient administrateur plus tard. Il remplace la proposition A de la recherche, plus longue.

## Modération

Dans chaque signalement, sous le texte :

| Élément | Aujourd'hui | Demain |
|---|---|---|
| Commentaire de la personne qui a signalé | « Vous » : faux, ce n'est pas moi | `@pseudonyme`, comme en tête de la carte |
| Réponse d'un administrateur | « Administrateur » | Inchangé |

Le même composant sert à « Mes signalements ». Il montre le pseudonyme quand l'API le donne, « Vous » sinon : aucun champ de plus.

**Un signalement de mon deck a la même forme que les autres**, avec les mêmes actions. Rien ne dit que c'est le mien (**Q3**).

Après le retrait de mon propre deck :
- il passe dans « decks retirés », comme un autre, avec « Autoriser la republication » (AC2) ;
- je ne reçois pas de notification : c'est moi qui l'ai fait ;
- la page du deck montre le motif et « Contester », comme à toute personne qui a créé un deck retiré. Inutile pour moi, sans danger, et inchangé.

## États

| Écran | État | Ce qu'on voit | Critère |
|---|---|---|---|
| Signaler | Ouvert, quel que soit le deck | Nouveau message, champs vides | AC5 |
| Signaler | Refusé | Le texte tapé reste ; l'erreur est sous « Ce qui pose problème » | — |
| Signaler | Envoyé | « Mes signalements » s'ouvre, comme aujourd'hui | — |
| Modération | Mon deck est signalé | Pseudonyme, motif, date, texte, commentaires, toutes les actions | AC1 |
| Modération | Deck que j'ai transmis, ou reçu | Pareil | AC3 |
| Modération | Mon deck, effacé depuis | Son nom sans lien. Répondre, prendre en charge et « Garder le deck » restent ; pas de retrait | AC1 |
| Modération | Signalement sans commentaire | Pas de liste de commentaires | AC1 |
| Modération | Mon deck retiré, puis republication autorisée | Motif, contestation s'il y en a une, puis « Republication autorisée. » | AC2 |
| Modération | Aucun signalement ouvert | Le titre le dit | — |
| Modération | Je ne suis pas administrateur | Page introuvable, même si j'ai créé le deck signalé | AC4 |
| Page de mon deck | Je ne suis pas administrateur | Le motif seulement : ni qui, ni texte, ni commentaire | AC4 |

## Textes

**Ce qui change**

| Où | Français | Anglais |
|---|---|---|
| Signaler, message (`Reports.private`) — **Q1** | Les administrateurs de l'instance voient votre pseudonyme et ce que vous écrivez, même si le deck est à l'un d'eux. Personne d'autre ne les voit. | The administrators of the instance see your username and what you write, even if the deck belongs to one of them. No one else does. |
| Modération, commentaire reçu | @{pseudonyme} | @{pseudonym} |

Correction faite au plan, le 2026-12-23 : le texte anglais dit « username », comme le champ où la personne choisit ce nom. Le design disait « pseudonym ».

**Ce qui ne change pas, état par état**

| Où | Français | Anglais |
|---|---|---|
| Mes signalements, mon commentaire | Vous | You |
| Les deux, réponse d'un administrateur | Administrateur | Administrator |
| Modération, aucun signalement | Aucun signalement ouvert | No open reports |
| Prendre en charge | Prendre en charge | Take it on |
| Garder | Garder le deck | Keep the deck |
| Confirmer « Garder » | Le signalement est traité et le deck reste au catalogue. La personne qui a signalé est prévenue. | The report is handled and the deck stays in the catalog. Whoever reported it is told. |
| Champ du retrait | Motif du retrait, envoyé à la personne qui a créé le deck | Reason for the removal, sent to the creator |
| Retirer | Retirer du catalogue | Take out of the catalog |
| Répondre, puis son bouton | Répondre · Envoyer la réponse | Answer · Send the answer |
| Autoriser | Autoriser la republication | Allow publishing again |
| Confirmer « Autoriser » | La personne qui a créé ce deck pourra le republier. | The creator will be able to publish this deck again. |
| Une fois autorisé | Republication autorisée. | Publishing again allowed. |
| `deck_not_public` | Seul un deck public d'un autre se signale. | Only a public deck of someone else can be reported. |
| `report_not_found` | Ce signalement n'existe pas. | This report does not exist. |
| `deck_not_found` (déjà retiré, par exemple) | Ce deck n'est plus accessible. | This deck is no longer available. |
| `removal_not_found` | Ce deck n'a pas été retiré. | This deck was not taken out. |
| `network` | Rien n'est enregistré : la connexion a échoué. Réessayez. | Nothing was saved: the connection failed. Try again. |

« La personne qui a créé le deck » peut être moi : ces textes restent vrais, une version pour mon deck n'apporterait rien.

## Ce qui dépend des questions

| Question | Dessiné ici | Avec une autre réponse |
|---|---|---|
| **Q1** — la promesse du formulaire | Le texte ci-dessus | Sans la seconde phrase : « Les administrateurs de l'instance voient votre pseudonyme et ce que vous écrivez, même si le deck est à l'un d'eux. » / « The administrators of the instance see your username and what you write, even if the deck belongs to one of them. » Plus court, mais ne dit plus que les autres sont protégés |
| **Q2** — un administrateur nommé plus tard voit les anciens signalements de ses decks | Oui : la liste les montre, le texte le permet | Non : la liste les cache, sans le dire. Le texte du formulaire ne change pas. s49 doit garder la date de nomination |
| **Q3** — une trace quand je juge mon propre deck | Aucune | **Marque** : un `Badge` « Votre deck » / « Your deck » à côté de l'état, dans les signalements et dans les decks retirés ; un champ d'API de plus. **Qui a décidé** : rien à l'écran dans s52, car la modération ne montre pas les signalements traités ; migration, plutôt avec s51 |

## Hors de cette story

Défauts qui existent déjà, vus en lisant ces écrans. À mettre en issue, sauf si la personne les veut ici :

- **Texte ou motif vide, ou trop long** : le site ne connaît pas `text_empty`, `text_too_long`, `reason_empty` ni `reason_too_long`. Il affiche « Rien n'est enregistré : un problème est survenu. Réessayez. », suivi du code. La personne ne sait pas qu'il faut écrire quelque chose. Touche le signalement, les commentaires, la réponse, le retrait et la contestation.
- **« Prendre en charge » refusé** : aucune erreur ne s'affiche (`StateButtons`, `web/components/reports/report-actions.tsx:161`), contrairement à D-150.
- **Signalements traités** : absents de la modération, donc un commentaire ajouté ensuite n'y est pas vu et rien ne les rouvre (D-73).

## Design system gaps

Aucun. `Message`, `Badge` et la carte existante suffisent, y compris pour Q3.

## Limites

- Rien n'a été ouvert dans un navigateur : les dépendances ne sont pas installées. Tout vient de la lecture du code.
- À regarder sur le vrai écran : les six thèmes, 320 et 375 px, un pseudonyme long au-dessus d'un commentaire.
- À relire une fois s49 fusionnée : l'accès à la modération. Aucun texte d'ici n'en dépend.
