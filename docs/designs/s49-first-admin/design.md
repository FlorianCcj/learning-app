---
validated: yes
---

# Design — s49-first-admin

**Écrans dérivés, donc sans maquette.** La page est nouvelle, mais elle n'a rien que l'app ne montre déjà :

- le cadre, le retour vers « Moi » et la zone de résultat de « Changer mon mot de passe » (`/me/profile/password`, s47) ;
- le formulaire de « Se connecter » (`/sign-in`), avec un seul champ ;
- l'invitation à se connecter de « Moi » (`/me`).

L'avertissement de suppression est un état de plus sur un écran existant. Tout sera regardé en vrai à la fin d'Execute.

Le dessin suit les réponses recommandées dans la recherche. **[Q1] à [Q4]** marquent ce qui en dépendait. **Réponses données le 2026-12-23 : l'écran tel qu'il est dessiné.** « Ce qui change selon tes réponses » garde les options écartées.

## Écrans

| Écran | Adresse | Ce qui change |
|---|---|---|
| Devenir administrateur | `/me/administrator`, à confirmer au plan | Nouvelle page. Aucun lien n'y mène : l'adresse est dans `docs/deployment.md` **[Q1]** |
| Supprimer mon compte | `/me/delete` | Un avertissement de plus, pour le dernier administrateur |
| Moi | `/me` | Rien à dessiner : « Modération » apparaît déjà pour un administrateur |

## Devenir administrateur

`Screen`, retour vers « Moi ». La page a trois formes, selon la personne.

**1. Sans compte**

| Élément | Composant | Détail |
|---|---|---|
| Pourquoi un compte | Paragraphe dans une `Card` | |
| Se connecter | `SignInLink`, bouton principal | Revient ici ensuite. L'écran de connexion mène à l'inscription |

Pas de champ : le code ne peut pas être envoyé d'ici (AC5).

**2. Avec un compte qui n'est pas administrateur**

| Élément | Composant | Détail |
|---|---|---|
| À qui sert la page | Paragraphe | |
| Qui reçoit le rôle | `Message` `note` | « @nina deviendra administrateur ». Avant le champ, toujours visible |
| Erreur sans champ | `Message` `error` | Seulement s'il y en a une |
| Code d'installation | `TextField` | Texte visible, `autoComplete="off"`, sans majuscule, correction ni vérification d'orthographe |
| Devenir administrateur | `Button` principal | Pas de fenêtre de confirmation : le compte est nommé juste au-dessus |

**3. Administrateur**, juste après le code ou en revenant plus tard

| Élément | Composant | Détail |
|---|---|---|
| Résultat | `Message` `note` dans une zone `role="status"` | Zone présente dès la forme 2, pour être annoncée |
| Ce qu'il reste à faire | Paragraphe | Retirer le code de la configuration |
| Ouvrir la modération | `ButtonLink` principal | Mène à `/moderation` |

Le formulaire disparaît. On ne va pas tout seul à la modération : le conseil ne serait pas lu.

### Pourquoi le code reste visible

`PasswordField` ferait croire au gestionnaire de mots de passe que c'est le mot de passe du compte. Il pourrait proposer de remplacer le vrai, et un mot de passe perdu ne se retrouve pas avant s48. Le code, lui, ne vaut plus rien une fois accepté, et le voir aide à vérifier qu'il est bien collé.

### Ce que la page ne dit pas

- **La forme 2 est la même pour tous**, qu'un code soit configuré, absent ou déjà utilisé (AC3). Elle ne compte pas les essais restants.
- Un code refusé donne un seul texte pour les trois causes. Il les cite sans dire laquelle.
- Le conseil de la forme 3 commence par « si » : il ne dit pas qu'un code est là. Seul un administrateur le voit.

## Supprimer mon compte

Seulement s'il ne reste personne d'autre pour administrer. Un autre administrateur dont le compte est en cours de suppression ne compte pas.

| Où | Composant | Détail |
|---|---|---|
| Sur la page, sous le texte d'introduction | `Message` `warning` | Avant la liste des decks |
| Dans la fenêtre de confirmation | Second paragraphe, sous le texte existant | La même phrase |

Le bouton reste actif : la suppression est acceptée (AC10). Pour tous les autres, rien ne change.

## États

| État | Ce qu'on voit | Critère |
|---|---|---|
| Bon code | Forme 3 | AC1, AC9 |
| Code faux, déjà utilisé ou absent | Texte sous le champ, curseur dedans | AC2, AC3 |
| Trop d'essais | Texte sous le champ, avec la durée. Le bon code est refusé aussi **[Q2]** | AC3 |
| Champ vide | Comme un code faux | AC3 |
| Page ouverte sans compte | Forme 1 | AC5 |
| Session fermée entre-temps | La page se recharge et montre la forme 1 | AC5 |
| Autre compte connecté entre-temps, dans un autre onglet | Message en haut, et le nom affiché est mis à jour. Le code n'a pas servi | — |
| Déjà administrateur, ou réponse perdue puis renvoyée | Forme 3, sans erreur. Le code n'a pas servi une seconde fois | AC9 |
| Compte en cours de suppression | `LeavingScreen`, inchangé | — |
| Sans réseau, trop de demandes, code bien trop long | Message en haut, texte existant | — |
| Envoi en cours | Rien ne change, un second clic est ignoré (`useSend`) | — |
| Dernier administrateur qui supprime son compte | Avertissement, sur la page et dans la fenêtre | AC10 |

- Après un refus, ce qui est tapé reste en place.
- **Autre compte connecté** : pour que la page tienne sa promesse, le formulaire envoie aussi le pseudonyme affiché, et l'API refuse s'il n'est plus celui de la session. Ce refus ne coûte pas d'essai et ne dit rien du code. C'est un ajout du design, à confirmer au plan.

## Textes de la page

`{name}` est le pseudonyme de la personne connectée.

| Où | Français | Anglais |
|---|---|---|
| Titre et bouton | Devenir administrateur | Become an administrator |
| Forme 1 | Le rôle d'administrateur est donné à un compte. Connectez-vous, ou créez un compte, puis revenez sur cette page. | The administrator role is given to an account. Sign in, or create an account, then come back to this page. |
| Forme 1, bouton existant | Se connecter | Sign in |
| Forme 2, à qui sert la page | Cette page sert à la personne qui a installé l'app. Un administrateur traite les signalements des decks publics. | This page is for the person who installed the app. An administrator handles the reports on public decks. |
| Forme 2, qui reçoit le rôle | @{name} deviendra administrateur. Si ce n'est pas votre compte, déconnectez-vous d'abord dans « Moi ». | @{name} will become an administrator. If this is not your account, sign out first in “Me”. |
| Champ | Code d'installation | Installation code |
| Aide du champ | Celui que vous avez mis dans la configuration. Il ne sert qu'une fois. | The one you put in the configuration. It works only once. |
| Forme 3, résultat | @{name} est administrateur. | @{name} is an administrator. |
| Forme 3, reste à faire | Si un code d'installation est encore dans la configuration, retirez-le : vous n'en avez plus besoin. | If an installation code is still in the configuration, remove it: you no longer need it. |
| Forme 3, bouton | Ouvrir la modération | Open moderation |

## Texte de la suppression [Q4]

| Français | Anglais |
|---|---|
| Vous êtes le dernier administrateur. Dès que vous supprimez votre compte, plus personne ne traite les signalements. Pour nommer un autre administrateur, il faudra mettre un nouveau code d'installation dans la configuration. | You are the last administrator. As soon as you delete your account, nobody handles the reports. To name another administrator, a new installation code will have to be put in the configuration. |

La fenêtre garde son texte actuel au-dessus : « Votre compte est désactivé dès maintenant. Vous pourrez annuler en vous reconnectant pendant le délai. » Annuler rend aussi le rôle.

## Erreurs, comme `useErrorText` les affiche

| Code | Français | Anglais |
|---|---|---|
| `install_code_wrong` | Ce code ne marche pas. Vérifiez-le : il doit être dans la configuration de l'app en ligne, et ne sert qu'une fois. (code : install_code_wrong) | This code does not work. Check it: it must be in the configuration of the online app, and works only once. (code: install_code_wrong) |
| `install_code_blocked` **[Q2]** | Trop d'essais. Réessayez dans 15 minutes : d'ici là, même le bon code est refusé. (code : install_code_blocked) | Too many attempts. Try again in 15 minutes: until then, even the right code is refused. (code: install_code_blocked) |
| `account_changed` | Le compte connecté n'est plus le même. Vérifiez le nom affiché, puis recommencez. (code : account_changed) | The signed-in account is no longer the same. Check the name shown, then try again. (code: account_changed) |
| `already_admin`, jamais montré par cette page | Vous êtes déjà administrateur. (code : already_admin) | You are already an administrator. (code: already_admin) |
| `account_required`, texte de s47 | Connectez-vous à votre compte pour continuer. (code : account_required) | Sign in to your account to continue. (code: account_required) |
| `invalid_request`, existant | Cette demande n'est pas acceptée : un texte est trop long, ou une valeur n'est pas valable. (code : invalid_request) | This request was not accepted: a text is too long, or a value is not valid. (code: invalid_request) |
| `too_many_requests`, existant | Trop de demandes en peu de temps. Réessayez dans une minute. (code : too_many_requests) | Too many requests in a short time. Try again in a minute. (code: too_many_requests) |
| `network`, existant | Rien n'est enregistré : la connexion a échoué. Réessayez. (code : network) | Nothing was saved: the connection failed. Try again. (code: network) |

Les noms des codes sont proposés, le plan les fixe. Ceux qui commencent par `install_code_` vont sous le champ `install_code` (`fieldOf`). Les minutes s'accordent au singulier et au pluriel.

## Ce qui change selon tes réponses

| Question | Dessiné ici | Avec l'autre réponse |
|---|---|---|
| **[Q1]** Où est la page ? | Aucun lien | Un bouton secondaire « Devenir administrateur » dans « Moi », pour tout compte qui ne l'est pas. La page ne change pas |
| **[Q2]** Qui les essais bloquent-ils ? | Le compte qui se trompe | Toute l'instance. Même écran ; le texte devient « Trop d'essais sur cette app. Réessayez dans 15 minutes : d'ici là, même le bon code est refusé. » / “Too many attempts on this app. Try again in 15 minutes: until then, even the right code is refused.” |
| **[Q3]** Prévenir l'administrateur déjà là ? | Rien | Une notification : « @nina est devenu administrateur avec un code d'installation. » / “@nina became an administrator with an installation code.” Les écrans de cette story ne changent pas |
| **[Q4]** L'avertissement | Trois phrases | Ta phrase, aux deux mêmes endroits. Rien d'autre ne bouge |

La question 5 de la recherche (quand mettre en ligne) ne change aucun écran.

## Hors de cette story

- La liste des administrateurs, nommer et retirer quelqu'un (s51) : rien ne les annonce. s51 pourra ajouter à l'avertissement de suppression « nommez quelqu'un avant ».
- Les signalements de ses propres decks, et le texte du formulaire de signalement (s52).

## Design system gaps

- **Pas de message de réussite** : `Message` a `note`, `warning` et `error`. La réussite s'affiche en `note`, comme pour s47.
- **`PasswordField` ne convient qu'à un mot de passe** : il n'accepte que `current-password` et `new-password`. Sans effet ici, puisque le code reste visible. À savoir pour les codes de secours (s48).

## Limites

- **Retour après l'inscription** : si la personne avait créé des decks sans compte, l'app la mène à ses decks et non à cette page (`_arrive`, `routes/auth.py`). Elle rouvre l'adresse du guide.
- **Code volé et déjà utilisé** : la page répond comme pour un code faux, exprès. Le guide dit comment lister les administrateurs.
- Relu dans le code, pas à l'écran : les dépendances ne sont pas installées ici.
- À regarder sur le vrai écran : les six thèmes, 320 et 375 px avec un pseudonyme de 30 caractères et un code de 64, le clavier, où va le curseur quand le formulaire disparaît. Sans doute pas vérifiable : un vrai gestionnaire de mots de passe, un lecteur d'écran, Safari et Firefox.
