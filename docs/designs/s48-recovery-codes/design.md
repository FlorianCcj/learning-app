---
validated: yes
---

# Design — s48-recovery-codes

> **Changé le 2026-12-24 par `s54-fix-recovery-messages`.** Le texte plus bas garde l'état d'origine. Les textes et les raisons sont dans `docs/plans/s54-fix-recovery-messages.md`.
>
> - **Copier les codes** : la copie commence par une ligne qui nomme l'app, jamais le compte. Sous le bouton, un texte dit alors de les coller tout de suite, et où.
> - **Mot de passe oublié** : le début dit d'où viennent les codes. Le texte du bas dit que l'app n'envoie pas d'e-mail, en taille ordinaire. Autre chose qu'un seul code de 16 caractères est refusé sous le champ, avant l'envoi.
> - **Créer un compte, Mot de passe oublié** : un message en haut le dit à qui est déjà connecté avec un mot de passe, avec un lien vers ses codes.
> - **Créer un compte** : sans réponse de l'API, l'erreur dit que le compte existe peut-être déjà.

Maquette : `mockup.html`, 28 états, à ouvrir dans un navigateur. On passe d'un état à l'autre en cliquant dans l'écran, ou par le menu « État ». D'autres menus changent le style, le mode, la largeur et la langue.
C'est une référence, pas du code à copier : les écrans se construisent avec les composants de `web/components`. Tous les codes y sont faux.

**Q1 à Q4** : les questions de la recherche. **Réponses données le 2026-12-23 : l'écran tel qu'il est dessiné.** « Si la réponse change », plus bas, garde les options écartées.

## Écrans

| Écran | Adresse | Nature | États |
|---|---|---|---|
| Mes codes de secours, bloc commun | — | **Nouveau** | 1 à 3 |
| Codes après l'inscription | `/sign-in/new`, à la place du formulaire | Le bloc commun | 1 à 3 |
| Mot de passe oublié | `/sign-in/recovery`, nom à confirmer au plan | **Nouveau** | 4 à 9 |
| Codes après « Mot de passe oublié » | La même page, à la place du formulaire | Le bloc commun | 10, 11 |
| Codes dans le compte | `/me/profile/recovery-codes`, nom à confirmer au plan | Dérivé de « Changer mon mot de passe » | 12 à 23 |
| Changer mon mot de passe | `/me/profile/password` | Dérivé, le bloc commun en plus | 24 à 28 |
| Se connecter, Mon profil, Créer un compte | inchangées | Dérivés : un lien ou une phrase | Pas dans la maquette |

## Mes codes de secours, le bloc commun

| Élément | Composant | Détail |
|---|---|---|
| À quoi ils servent | Paragraphe | |
| Les codes | Liste dans une `Card`, `font-mono` | 8 codes de 16 caractères, par groupes de 4 (**Q1**). Une colonne sur téléphone, deux dès `sm`. Un code ne se coupe jamais |
| Copier les codes | `Button` secondaire | Devient « Codes copiés ». Copie les codes seuls, un par ligne |
| Copie refusée | `Message` `error`, sous le bouton | Les codes restent là, à sélectionner |
| Un seul suffit | Paragraphe | À garder comme un mot de passe (**Q4**) |
| Pourquoi plusieurs | Petit texte | Un code utilisé remplace toute la série |
| Où les revoir | Petit texte | Seulement après l'inscription et après « Mot de passe oublié » |
| Sans mot de passe ni code | `Message` `warning` | Toujours visible (AC1, **Q4**) |
| Suite | Selon le cas | « Continuer », « Demander de nouveaux codes », ou rien |

**« Continuer »** (**Q2**) charge en entier la page demandée au départ, et remplace celle-ci dans l'historique. Rien n'oblige à copier. Une page rechargée ne montre plus les codes : ils se revoient dans le compte.

## Mot de passe oublié

`Screen`, retour vers « Se connecter ». `?next=` est gardé. De haut en bas :

| Élément | Composant | Détail |
|---|---|---|
| Ce qui va se passer | Paragraphe | |
| Erreur sans champ | `Message` `error` | Seulement s'il y en a une |
| Pseudonyme ou adresse e-mail | `TextField` | Comme à la connexion : `autoComplete="username"` |
| Code de secours | `TextField` | `autoComplete="off"`, sans correction automatique. Accepte minuscules, espaces et absence de tirets |
| Nouveau mot de passe | `PasswordField` | `autoComplete="new-password"`, avec sa case « Afficher » |
| Retrouver mon compte | `Button` principal | |
| Plus de code | Petit texte | Dit qu'il n'y a pas d'autre moyen |

## Codes dans le compte

`Screen`, retour vers « Mon profil ». La page s'ouvre toujours sur le mot de passe.

1. `PasswordField` « Mot de passe actuel », puis « Voir mes codes ».
2. Selon le compte : les codes ; « pas encore de codes » ; ou « illisibles ».
3. « Demander de nouveaux codes » : `ConfirmButton` secondaire quand des codes marchent encore. Sans codes, ou s'ils sont illisibles, un `Button` principal : il n'y a rien à perdre, donc rien à confirmer.

- **Un seul bouton sur le premier écran**, et non deux comme le proposait la recherche. La personne voit d'abord ce qu'elle a.
- Le mot de passe tapé sert encore pour la demande. L'écran le garde jusqu'à ce qu'on le quitte.
- **Un refus pendant la demande ramène au mot de passe**, sans les codes : ils ne sont peut-être plus bons.
- Page ouverte sans compte : renvoi vers « Moi ». Avec un compte sans mot de passe : renvoi vers « Mon profil ».

## Changer mon mot de passe

Après la réussite, le formulaire laisse la place au résultat, puis aux codes sous un `h2`. La page ne change pas d'adresse.

Les codes viennent d'une seconde demande, faite avec le nouveau mot de passe. Si elle échoue, le mot de passe est bien changé : l'écran le dit d'abord, puis « Afficher mes nouveaux codes » refait seulement cette demande. Les codes se retrouvent aussi dans « Mon profil ».

## Les autres écrans

| Écran | Ce qui change |
|---|---|
| Se connecter | Sous « Se connecter », avant « Pas encore de compte ? » : `ButtonLink` discret « Mot de passe oublié ? » |
| Mon profil, section « Mot de passe » | Un second `ButtonLink` secondaire, « Mes codes de secours ». Absent sans mot de passe |
| Créer un compte | L'avertissement `forgottenPassword` devient faux : nouveau texte plus bas |

## États

| État | Ce qu'on voit | Critère | N° |
|---|---|---|---|
| Compte créé | Les codes, à la place du formulaire | AC1 | 1, 2 |
| Copie refusée par le navigateur | Message sous le bouton | AC1 | 3 |
| Code faux, déjà utilisé ou illisible ; compte inconnu, sans mot de passe ou sans codes | **Le même message**, en haut | AC3 | 6 |
| Trop d'essais depuis une adresse IP | Message en haut, le même pour tous | AC3 | 7 |
| Connexion bloquée ailleurs | Rien : le code marche | AC9 | 10 |
| Nouveau mot de passe trop court ou trop long | Texte sous le champ. Dit avant de regarder le code, qui n'est pas perdu | AC2 | 8 |
| Réponse perdue sur « Mot de passe oublié » | Message en haut : essayer d'abord le nouveau mot de passe | AC2 | 9 |
| Compte retrouvé | Connecté, avec une nouvelle série | AC2 | 10, 11 |
| Mot de passe actuel faux, ou bloqué | Texte sous le champ. Aucun code | AC4 | 13, 14 |
| Codes affichés | Le bloc | AC4 | 15, 16 |
| Pas encore de codes | « Demander des codes » | AC6 | 17, 18 |
| Illisibles | Le dit, et propose d'en demander (**Q3**) | AC10 | 19 |
| Nouvelle demande | Fenêtre de confirmation, puis la nouvelle série | AC6 | 20 à 22 |
| Réponse perdue pendant la demande | Retour au mot de passe, avec un message | AC6 | 23 |
| Mot de passe changé | Résultat et nouveaux codes | AC8 | 25 à 27 |
| Changé, codes pas reçus | Résultat, erreur, et un bouton pour les afficher | AC8 | 28 |
| Session fermée entre-temps | Message en haut, texte existant `account_required` | — | — |
| Envoi en cours | Rien ne change, un second clic est ignoré (`useSend`) | — | — |

- Après un refus, ce qui est tapé reste en place. Le curseur va dans le champ à corriger ; pour un message en haut, la page y remonte.
- « Codes copiés » et « Vos nouveaux codes arrivent… » sont dans une zone `role="status"`. Quand un bloc remplace un formulaire, le focus va sur son titre : sinon le clavier et le lecteur d'écran se perdent.

## Textes

### Nouveaux

| Où | Français | Anglais |
|---|---|---|
| Titre, lien du profil | Mes codes de secours | My recovery codes |
| Bloc, début | Si vous oubliez votre mot de passe, un de ces codes permet d'en choisir un autre. | If you forget your password, one of these codes lets you choose another one. |
| Bouton | Copier les codes | Copy the codes |
| Bouton, après | Codes copiés | Codes copied |
| Bloc (**Q4**) | Un seul code suffit pour entrer dans votre compte, tout de suite : gardez-les comme un mot de passe. | A single code is enough to enter your account, right away: keep them like a password. |
| Bloc (**Q1**, seulement s'il y en a plusieurs) | Dès qu'un code a servi, toute la série est remplacée. En avoir plusieurs permet de les ranger à plusieurs endroits. | As soon as one code is used, the whole set is replaced. Having several lets you keep them in several places. |
| Bloc, avertissement (**Q4**) | Sans votre mot de passe ni un de ces codes, votre compte et vos decks sont perdus : personne ne peut vous les rendre. | Without your password or one of these codes, your account and your decks are lost: nobody can give them back to you. |
| Après l'inscription ou un code | Vous pourrez les revoir dans « Mon profil », avec votre mot de passe. | You can see them again in “My profile”, with your password. |
| Après l'inscription | Votre compte est créé. Rangez ces codes avant de continuer. | Your account is created. Put these codes away before you continue. |
| Lien sur « Se connecter » | Mot de passe oublié ? | Forgotten password? |
| Titre | Mot de passe oublié | Forgotten password |
| Début | Donnez un de vos codes de secours et choisissez un nouveau mot de passe. Vos autres appareils seront déconnectés. | Give one of your recovery codes and choose a new password. Your other devices will be signed out. |
| Champ | Code de secours | Recovery code |
| Son aide | 16 lettres et chiffres. Vous pouvez l'écrire sans tirets et en minuscules. | 16 letters and digits. You can type it without hyphens and in lower case. |
| Bouton | Retrouver mon compte | Recover my account |
| Sous le formulaire | Vous n'avez plus de code ? Sans code ni mot de passe, personne ne peut rouvrir votre compte. | No code left? Without a code or your password, nobody can reopen your account. |
| Compte retrouvé | Votre mot de passe est changé et vous êtes connecté. Vos autres appareils sont déconnectés. Voici vos nouveaux codes : les anciens ne marchent plus. | Your password is changed and you are signed in. Your other devices are signed out. Here are your new codes: the old ones no longer work. |
| Compte, début | Retapez votre mot de passe pour voir vos codes, ou pour en demander de nouveaux. | Type your password again to see your codes, or to ask for new ones. |
| Compte, bouton | Voir mes codes | See my codes |
| Pas encore de codes | Vous n'avez pas encore de codes de secours. | You have no recovery codes yet. |
| Son bouton | Demander des codes | Ask for codes |
| Illisibles (**Q3**) | Un réglage de l'app a changé : vos codes ne peuvent plus être lus et ne marchent plus. Demandez-en de nouveaux. | A setting of the app has changed: your codes can no longer be read and no longer work. Ask for new ones. |
| Bouton et titre de la fenêtre | Demander de nouveaux codes | Ask for new codes |
| Fenêtre | Vos codes actuels ne marcheront plus. Les nouveaux s'affichent tout de suite : rangez-les à la place des anciens. | Your current codes will stop working. The new ones appear right away: put them away in place of the old ones. |
| Après la demande | Voici vos nouveaux codes. Les anciens ne marchent plus. | Here are your new codes. The old ones no longer work. |
| Mot de passe changé, `h2` | Mes nouveaux codes de secours | My new recovery codes |
| Dessous | Les anciens ne marchent plus. | The old ones no longer work. |
| En attendant | Vos nouveaux codes de secours arrivent… | Your new recovery codes are on their way… |
| Codes pas reçus, bouton | Afficher mes nouveaux codes | Show my new codes |

### Existants à changer

| Clé | Français | Anglais |
|---|---|---|
| `Account.forgottenPassword` | Retenez bien votre mot de passe. L'app vous donnera aussi des codes de secours. Sans votre mot de passe ni un de ces codes, votre compte et vos decks sont perdus. | Remember your password. The app will also give you recovery codes. Without your password or one of these codes, your account and your decks are lost. |
| `Password.about` | Vos autres appareils seront déconnectés, et vos codes de secours remplacés. Vous restez connecté sur celui-ci. | Your other devices will be signed out, and your recovery codes replaced. You stay signed in on this one. |

### Erreurs, comme `useErrorText` les montre

| Texte de | Français | Anglais |
|---|---|---|
| `recovery_wrong`, nouveau | Aucun compte ne correspond à cet identifiant et à ce code. Vérifiez les deux. Un code déjà utilisé ou remplacé ne marche plus. (code : recovery_wrong) | No account matches this username or address and this code. Check both. A code that was used or replaced no longer works. (code: recovery_wrong) |
| `copy_failed`, nouveau | La copie n'a pas marché. Sélectionnez les codes pour les copier. (code : copy_failed) | The copy did not work. Select the codes to copy them. (code: copy_failed) |
| `recovery_unanswered`, nouveau | La réponse n'est pas arrivée. Votre mot de passe est peut-être déjà changé : essayez de vous connecter avec le nouveau. Sinon, recommencez ici. (code : network) | The answer did not arrive. Your password may already be changed: try to sign in with the new one. If that fails, start again here. (code: network) |
| `renewal_unanswered`, nouveau | La réponse n'est pas arrivée. Vos codes ont peut-être déjà changé : retapez votre mot de passe pour les revoir. (code : network) | The answer did not arrive. Your codes may already have changed: type your password again to see them. (code: network) |
| `codes_not_received`, nouveau | Vos nouveaux codes de secours ne sont pas arrivés, et les anciens ne marchent plus. Affichez-les maintenant pour les ranger. (code : network) | Your new recovery codes did not arrive, and the old ones no longer work. Show them now to put them away. (code: network) |
| `too_many_requests`, existant | Trop de demandes en peu de temps. Réessayez dans une minute. (code : too_many_requests) | Too many requests in a short time. Try again in a minute. (code: too_many_requests) |
| `password_too_short`, existant | 16 caractères au moins. (code : password_too_short) | At least 16 characters. (code: password_too_short) |
| `password_too_long`, existant | {limit} caractères au plus. (code : password_too_long) | At most {limit} characters. (code: password_too_long) |
| `current_password_wrong`, existant (s47) | Ce n'est pas votre mot de passe actuel. (code : current_password_wrong) | This is not your current password. (code: current_password_wrong) |
| `current_password_blocked`, existant (s47) | Trop d'essais. Réessayez dans 15 minutes : d'ici là, même le bon mot de passe est refusé. (code : current_password_blocked) | Too many attempts. Try again in 15 minutes: until then, even the right password is refused. (code: current_password_blocked) |

- **Pourquoi trois textes montrent `network`** : le texte habituel dit « Rien n'est enregistré », ce qui serait peut-être faux ici. Le site choisit un autre texte et garde le vrai code dans `detail`, que `shownCode` affiche déjà. Une autre panne montre donc son propre code.
- Les noms des codes sont proposés, le plan les fixe.

## Si la réponse change

| Question | Dessiné | Avec l'autre réponse |
|---|---|---|
| **Q1** Nombre de codes | 8 | 4 : la liste est plus courte, aucun texte ne change. Avec 1, réglage possible : le texte « En avoir plusieurs… » et les pluriels seraient faux. Le plan fixe un minimum de 2, ou l'écran s'adapte |
| **Q2** Confirmer après l'inscription | « Continuer » seul | Une `CheckboxField` « J'ai rangé mes codes » / “I have put my codes away” avant « Continuer », et une erreur si elle est vide. `CheckboxField` n'a pas d'erreur : manque de plus. À décider aussi après « Mot de passe oublié » |
| **Q3** Secret de l'app changé | On l'apprend en voulant revoir ses codes | Un bandeau sur chaque page pour les personnes connectées, à dessiner, et un champ du profil. L'état 19 ne change pas |
| **Q4** Les deux phrases qui engagent l'app | Telles quelles | Deux lignes de la table des textes, plus `forgottenPassword`, qui reprend la première |

## Hors de cette story

- Questions de sécurité (s53) : rien ne les annonce. s53 changera la phrase « perdus » et celle sous « Mot de passe oublié ».
- Imprimer ou télécharger les codes, prévenir par une notification qu'un code a servi : aucun critère ne le demande.

## Design system gaps

- **Pas de message de réussite** : `note` sert à sa place (déjà noté à s47).
- **Pas de composant « liste à copier »**. Le bloc est fait d'une `Card`, d'une liste et d'un `Button`. S'il devient un composant de `web/components/ui`, il s'ajoute à `/design`.
- **Copie refusée : rien n'est prévu ailleurs.** Les liens de lecture et de groupe ne disent rien si le navigateur refuse. À signaler, pas à corriger ici.
- **`Icon` n'a ni flèche de retour ni « copier »** : le retour garde l'icône des decks, comme sur les autres pages, et « Copier » n'a pas d'icône.

## À savoir pour le plan

- Le titre et le retour sont dans `page.tsx`, hors du formulaire. Quand les codes remplacent le formulaire, ils changent aussi : « Créer un compte » devient « Mes codes de secours ».
- Le lien « Decks » au-dessus des codes doit quitter la page comme « Continuer », sans la laisser dans l'historique.
- Après l'inscription, l'en-tête ne montre pas encore « Notifications » : il arrive avec la page suivante.

## Vérifié

Dans Chromium, servi en local : les 28 états, dans les six thèmes, à 320, 375 et 1024 px, en français et en anglais. Rien ne dépasse, rien n'est coupé, aucune erreur de script. Une partie des images a été regardée une à une, dans chaque style et chaque mode. Le parcours a aussi été cliqué.

Pas vérifié : Safari et Firefox, un vrai téléphone, un lecteur d'écran, le zoom, un gestionnaire de mots de passe, la vraie copie, et le bouton « Précédent » du navigateur. « Se connecter », « Mon profil » et « Créer un compte » ne sont pas dessinés : à regarder à la fin d'Execute.

Vu en passant, déjà dans l'app : en Cahier, sur téléphone, la ligne rouge de la marge passe sous le début des textes ; en sombre, le fond derrière une fenêtre s'éclaircit au lieu de s'assombrir.
