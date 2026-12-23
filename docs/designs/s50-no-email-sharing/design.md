---
validated: yes
---

# Design — s50-no-email-sharing

**Écrans dérivés, donc sans maquette.** La story ne crée ni page ni composant. Elle change des textes, un refus et un aperçu dans deux formulaires déjà livrés :

- le partage, `web/components/access/share-form.tsx` ;
- la liste d'invités, `web/components/groups/invitees-form.tsx`.

Ils seront regardés en vrai à la fin d'Execute, sur une instance en `AUTH_MODE=password` **et** sur le faux Google.

**Trois points dépendaient d'une réponse** (« Questions for the person » de la recherche), marqués **[Q1]**, **[Q2]** et **[Q3]**. **Réponses données le 2026-12-23 : le design tel qu'il est écrit.** La section « Si la réponse est l'autre » garde les options écartées.

## Écrans

| Écran | Adresse | Ce qui change sans Google |
|---|---|---|
| Accès d'un deck, d'une carte, d'un dossier | `/decks/[id]/access`, `/cards/[id]/access`, `/labels/[id]/access` | Libellé du champ, refus d'une adresse |
| Créer un groupe | `/groups/new` | Aide de la liste, aperçu |
| Page d'un groupe, « Inviter des personnes » | `/groups/[id]` | La même chose : c'est le même formulaire |

**Deux modes** : « adresses refusées » (mot de passe seul, la production) et « adresses acceptées » (Google ou son faux). Le site l'apprend de l'instance, il ne le devine pas. Avec les adresses acceptées, ces écrans restent comme aujourd'hui, sauf ce qui porte la mention « deux modes ».

## Accès

| Élément | Composant | Détail |
|---|---|---|
| Partager avec (pseudonyme) | `TextField`, le même | Le libellé change. Aide, suggestions et taille restent |
| Droit, « Partager » | Inchangés | |
| Refus | Sous le champ, curseur dedans | Comme aujourd'hui |
| Qui y a accès | Inchangé | |

**Pourquoi pas « Pseudonyme » seul** : plus bas, la personne qui a créé l'objet voit « Pseudonyme de la personne », pour transmettre la Création. Deux champs presque de même nom, et une erreur donnerait bien plus qu'une lecture. Le libellé dit donc ce que fait le champ.

### États

| État | Ce qu'on voit | Critère |
|---|---|---|
| Ouverture | Aucun texte ne parle d'adresse e-mail | AC4 |
| Adresse saisie | Refus sous le champ. Ce qui est tapé reste. Rien ne s'ajoute à « Qui y a accès » | AC1 |
| Adresse avec compte, sans compte, ou la mienne | Exactement le même refus | AC3 |
| Pseudonyme inconnu, ou adresse incomplète (`nina@example`) | `person_unknown`, texte raccourci (deux modes) | AC1, AC4 |
| Partage réussi | Inchangé : « Partagé avec @… » | — |
| Dossier | La confirmation passe d'abord, comme aujourd'hui, puis le refus s'affiche sous le champ | AC1 |
| Ancienne invitation par adresse | Inchangée : l'adresse pour son auteur, « Invitation en attente » pour les autres, et « Annuler l'invitation ». Elle s'efface seule | — |
| Adresse saisie, adresses acceptées | Comme aujourd'hui : « Partage enregistré. Si cette adresse… » | AC5 |

Une ancienne invitation montre une adresse et ses textes (« Adresse visible par vous seulement. »). Ce n'est pas contraire à AC4 : elle n'existe que si une adresse a été acceptée avant, donc jamais sur une instance neuve.

## Liste d'invités

De haut en bas. Le nom du groupe n'existe qu'à la création.

| Élément | Composant | Détail |
|---|---|---|
| Nom du groupe | `TextField` | Inchangé |
| Personnes à inviter | `TextAreaField` | L'aide ne parle plus d'adresse |
| Voir l'aperçu | `Button` secondaire | Inchangé |
| Rien n'est encore envoyé **[Q2]** | `Message` `warning` | Seulement après un envoi sans aperçu. Deux modes |
| Nombre de personnes | Texte existant | Inchangé |
| Comment inviter les autres **[Q1]** | Paragraphe | Seulement s'il y a une ligne non reconnue. Adresses refusées seulement |
| Les lignes | Liste et `Badge` | Une adresse porte « non reconnu, ignoré » |
| Créer le groupe, ou Inviter | `Button` principal | |

Le message, le nombre et les lignes vont dans une zone `aria-live` **toujours présente**. Aujourd'hui, elle apparaît avec son contenu : un lecteur d'écran risque de ne rien annoncer.

### États

| État | Ce qu'on voit | Critère |
|---|---|---|
| Ouverture | Aide sans adresse | AC4 |
| Aperçu, pseudonymes et adresses mêlés | Le nombre ne compte que les pseudonymes. Chaque adresse est « non reconnu, ignoré », même écrite deux fois. La phrase « comment inviter les autres » **[Q1]** | AC2 |
| Aperçu, adresse avec ou sans compte | Même ligne, même badge | AC3 |
| Aperçu, adresses seulement | « Personne à inviter », la phrase **[Q1]**, les lignes | AC2 |
| Aperçu sans ligne ignorée | Comme aujourd'hui, sans phrase | — |
| Envoi, aperçu vu | Part tout de suite | AC2 |
| Envoi sans aperçu, rien à ignorer, ou liste vide | Part tout de suite, sans étape de plus | — |
| Envoi sans aperçu, au moins une ligne ignorée **[Q2]** | Rien ne part. L'aperçu s'ouvre avec le message ; le curseur reste sur le bouton. Un second appui envoie | AC2 |
| Liste corrigée après l'aperçu | L'aperçu se ferme, comme aujourd'hui, et compte comme non vu | — |
| Groupe créé | Page du groupe, avec les seuls pseudonymes en attente | AC2 |
| Invitations envoyées | « 2 invitations envoyées. », liste vidée, aperçu fermé | AC2 |
| Aperçu ou envoi refusé (réseau, droit) | `Message` `error`, comme aujourd'hui. Rien ne part | — |
| Adresses acceptées | Une adresse porte « adresse » et reçoit une invitation, comme aujourd'hui | AC5 |

Un doublon n'est pas une ligne perdue : il ne déclenche ni la phrase ni le message.

## Textes

Chaque erreur passe par `useErrorText`, qui ajoute « (code : …) » en français et « (code: …) » en anglais. Les noms des clés et du nouveau code sont proposés, le plan les fixe.

### Adresses refusées

| Où | Français | Anglais |
|---|---|---|
| Accès, champ | Partager avec (pseudonyme) | Share with (username) |
| Accès, aide, **inchangée** | Exactement comme la personne vous l'a donné. | Exactly as the person gave it to you. |
| Adresse refusée **[Q3]** | Ce n'est pas un pseudonyme. Demandez le sien à la personne et écrivez-le exactement. (code : share_needs_pseudonym) | This is not a username. Ask the person for theirs and type it exactly. (code: share_needs_pseudonym) |
| Pseudonyme inconnu | Aucune personne n'a ce pseudonyme. Vérifiez-le. (code : person_unknown) | Nobody has this username. Check it. (code: person_unknown) |
| Liste, aide | Des pseudonymes, un par ligne ou séparés par des virgules. | Usernames, one per line or separated by commas. |
| Aperçu, phrase **[Q1]** | On invite par pseudonyme exact. Pour les autres personnes, utilisez un lien ou un code : il se crée sur la page du groupe. | People are invited by exact username. For anyone else, use a link or a code: you create it on the group's page. |
| Aperçu, adresse, **texte existant** | non reconnu, ignoré | not recognised, skipped |
| Envoi sans aperçu **[Q2]**, une ligne | Rien n'est encore envoyé : 1 ligne sera ignorée. Corrigez la liste, ou appuyez encore sur « Créer le groupe ». | Nothing is sent yet: 1 line will be skipped. Correct the list, or press “Create the group” again. |
| Le même **[Q2]**, plusieurs lignes | Rien n'est encore envoyé : 3 lignes seront ignorées. Corrigez la liste, ou appuyez encore sur « Créer le groupe ». | Nothing is sent yet: 3 lines will be skipped. Correct the list, or press “Create the group” again. |

Sur la page d'un groupe, le message **[Q2]** nomme l'autre bouton : « Inviter », “Invite”.

### Adresses acceptées

| Où | Français | Anglais |
|---|---|---|
| Accès, champ, **inchangé** | Pseudonyme ou e-mail | Username or email |
| Accès, aide, **inchangée** | Exactement comme la personne vous l'a donné. | Exactly as the person gave it to you. |
| Partage par adresse, **inchangé** | Partage enregistré. Si cette adresse n'a pas encore de compte, l'accès s'ouvrira à sa première connexion. Prévenez la personne vous-même. | Shared. If this address has no account yet, access will open the first time they sign in. Let the person know yourself. |
| Ma propre adresse, **inchangé** | C'est vous. Choisissez une autre personne. (code : share_with_self) | That is you. Choose someone else. (code: share_with_self) |
| Pseudonyme inconnu, **raccourci** | Aucune personne n'a ce pseudonyme. Vérifiez-le. (code : person_unknown) | Nobody has this username. Check it. (code: person_unknown) |
| Liste, aide | Des pseudonymes ou des adresses e-mail, un par ligne ou séparés par des virgules. (**inchangée**) | Usernames or email addresses, one per line or separated by commas. (**mot changé**) |
| Aperçu, adresse, **inchangé** | adresse | address |
| Aperçu, phrase **[Q1]** | Aucune | None |
| Envoi sans aperçu **[Q2]** | Le même message | The same message |

- `person_unknown` est commun aux deux modes : le texte d'une erreur ne connaît que son code. Avec les adresses acceptées, le libellé du champ parle encore de l'e-mail.
- **Anglais** : le profil et le partage disent « username », les groupes « pseudonym ». Ce formulaire passe à « username », badge compris (`lines.pseudonym`), dans les deux modes. Le reste de l'app ne change pas ici.
- Les textes des anciennes invitations ne changent pas : « Adresse visible par vous seulement. », « L'adresse sera effacée et l'accès ne s'ouvrira pas. »

## Si la réponse est l'autre

| Question | Réponse suivie ici | Avec l'autre option |
|---|---|---|
| **Q1** Dire pourquoi des lignes sont ignorées | Une phrase dans l'aperçu | La phrase disparaît, avec ses deux textes. Le badge « non reconnu, ignoré » reste seul. Rien d'autre ne bouge |
| **Q2** Envoyer sans avoir vu l'aperçu | L'aperçu s'ouvre d'abord s'il y a une ligne ignorée | Le message et l'état « Rien ne part » disparaissent, avec leurs textes. L'envoi part comme aujourd'hui, les lignes ignorées ne sont dites nulle part, et une issue garde le sujet |
| **Q3** Nommer l'e-mail dans le refus | Non | Le texte devient « Ici, on ne partage pas avec une adresse e-mail. Donnez le pseudonyme de la personne. », « Here, you cannot share with an email address. Give the person's username. » Même code, même place. AC4 se lit alors « à l'ouverture de l'écran » |

Les trois réponses sont indépendantes.

## Hors de cette story

- Dire à la personne invitée qu'elle doit créer un compte : l'app n'envoie rien.
- Proposer un lien de lecture à la place d'une adresse refusée : la section existe déjà sur la page d'accès d'un deck ou d'un dossier.
- Transmettre la Création : pseudonyme seulement, déjà.
- Une liste plus longue que la limite (200 lignes) : la fin est ignorée sans un mot, aujourd'hui comme demain. À mettre dans une issue.

## Design system gaps

Aucun nouveau. Celui de s47 reste : `Message` n'a pas de forme pour la réussite, « 2 invitations envoyées. » s'affiche donc en `note`, comme aujourd'hui.

## Limites

- **[Q2]** À la création, un nom vide ou déjà pris n'est refusé qu'au second appui : l'aperçu passe avant l'envoi, et seul l'envoi vérifie le nom.
- **[Q2]** Chaque envoi sans aperçu fait une demande de plus à l'API.
- L'aperçu ne dit pas qu'une personne est déjà membre : elle compte dans « seront invitées », puis n'est pas invitée. C'est déjà le cas.
- À regarder sur le vrai écran : les six thèmes, 320 et 375 px, le clavier, les deux langues, les deux modes. Sans doute pas vérifiable ici : un vrai lecteur d'écran, Safari et Firefox.
