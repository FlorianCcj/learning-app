---
validated: yes
---

# Design — s47-change-password

**Écran dérivé, donc sans maquette.** Il reprend des écrans qui existent :

- le cadre et le lien de retour de « Mon profil » (`/me/profile`) ;
- le champ mot de passe de « Créer un compte » (`/sign-in/new`) ;
- la section qui mène à une page à part, comme « Notifications » dans « Réglages » (`/me/settings`).

Il sera regardé en vrai à la fin d'Execute.

## Écrans

| Écran | Adresse | Ce qui change |
|---|---|---|
| Mon profil | `/me/profile` | Une section de plus, sous le formulaire |
| Changer mon mot de passe | `/me/profile/password` | Nouvelle page, faite de composants existants |

**Une page à part, et non une section du profil** : deux formulaires sur un écran, avec deux boutons d'envoi, laissent croire qu'enregistrer son pseudonyme demande un mot de passe. s48 aura aussi besoin de place pour montrer les nouveaux codes au même endroit.

## Mon profil

Sous le bouton « Enregistrer » :

| Élément | Composant | Détail |
|---|---|---|
| Mot de passe | `h2`, comme dans « Réglages » | |
| Changer mon mot de passe | `ButtonLink` secondaire | Mène à la page |

La section n'apparaît que si le compte a un mot de passe et si l'instance en propose. Un compte du faux Google ne la voit pas.

## Changer mon mot de passe

`Screen`, retour vers « Mon profil ». De haut en bas :

| Élément | Composant | Détail |
|---|---|---|
| Ce qui va se passer | Paragraphe | « Vos autres appareils seront déconnectés. Vous restez connecté sur celui-ci. » |
| Erreur sans champ | `Message` `error` | Seulement s'il y en a une |
| Mot de passe actuel | `PasswordField` | `autoComplete="current-password"` |
| Afficher le mot de passe actuel | Case du même composant | Vide à l'ouverture |
| Nouveau mot de passe | `PasswordField` | `autoComplete="new-password"`. L'aide est celle de l'inscription, avec la longueur minimale |
| Afficher le nouveau mot de passe | Case du même composant | Vide à l'ouverture. Remplace un champ de confirmation, comme à l'inscription |
| Changer mon mot de passe | `Button` principal | |
| Résultat | `Message` dans une zone `role="status"` | Sous le bouton, zone toujours présente |

`PasswordField` reçoit donc son nom, son libellé et celui de sa case. Les deux cases ont un texte différent : un lecteur d'écran doit dire laquelle est laquelle.

## États

| État | Ce qu'on voit | Critère |
|---|---|---|
| Réussite | Les deux champs se vident. Le résultat dit : « Votre mot de passe est changé. Vos autres appareils sont déconnectés. » | AC1, AC2 |
| Mot de passe actuel faux | Texte sous « Mot de passe actuel », curseur dedans | AC3 |
| Trop d'essais | Texte sous « Mot de passe actuel », avec la durée | AC3 |
| Nouveau trop court ou trop long | Texte sous « Nouveau mot de passe », curseur dedans | AC4 |
| Session fermée entre-temps, ou sans compte | Message en haut | AC5 |
| Connexion bloquée ailleurs | Rien : le changement marche | AC6 |
| Sans réseau, trop de demandes | Message en haut, texte existant | — |
| Envoi en cours | Rien ne change, un second clic est ignoré (`useSend`) | — |
| Page ouverte sans compte | Renvoi vers « Moi », comme « Mon profil » | AC5 |
| Page ouverte avec un compte sans mot de passe | Renvoi vers « Mon profil » | — |

- Un refus à la fois. Un nouveau mot de passe trop court est dit **avant** un mot de passe actuel faux : il ne coûte pas d'essai.
- Après un refus, ce qui est tapé reste en place.
- Le résultat disparaît à l'envoi suivant.
- Chaque erreur montre son code, par `useErrorText` (D-150).

## Textes

| Où | Français | Anglais |
|---|---|---|
| Section du profil | Mot de passe | Password |
| Lien, titre et bouton | Changer mon mot de passe | Change my password |
| Avant le formulaire | Vos autres appareils seront déconnectés. Vous restez connecté sur celui-ci. | Your other devices will be signed out. You stay signed in on this one. |
| Premier champ | Mot de passe actuel | Current password |
| Sa case | Afficher le mot de passe actuel | Show current password |
| Second champ | Nouveau mot de passe | New password |
| Sa case | Afficher le nouveau mot de passe | Show new password |
| Réussite | Votre mot de passe est changé. Vos autres appareils sont déconnectés. | Your password is changed. Your other devices are signed out. |
| `current_password_wrong` | Ce n'est pas votre mot de passe actuel. | This is not your current password. |
| `current_password_blocked` | Trop d'essais. Réessayez dans {limit} minutes : d'ici là, même le bon mot de passe est refusé. | Too many attempts. Try again in {limit} minutes: until then, even the right password is refused. |
| `account_without_password` | Ce compte n'a pas de mot de passe. | This account has no password. |
| `account_required`, **texte existant à changer** | Connectez-vous à votre compte pour continuer. | Sign in to your account to continue. |

`account_required` dit aujourd'hui « Il faut un compte pour créer un deck ici ». Un appareil déconnecté par ce changement le recevra sur n'importe quel écran : ce texte y serait faux.

Les noms des codes sont proposés, le plan les fixe. Les minutes s'accordent au singulier et au pluriel.

## Hors de cette story

- Codes de secours et questions de sécurité (s48, s53) : rien ne les annonce.
- Prévenir l'appareil déconnecté : il se retrouve sans compte, comme après une session expirée. Aucun critère ne demande plus.
- Les notes en attente sur les autres appareils (F14 de s46) : à part. Ici, celles de cet appareil partent après le changement, avec la session neuve ; seule celle déjà en route est attendue (changé après la revue : elles partaient avant, et une longue file retardait ou empêchait le changement).

## Design system gaps

- **Pas de message de réussite** : `Message` a `note`, `warning` et `error`. La réussite s'affiche en `note`, comme après un partage.

## Limites

- Si la réponse se perd en route, le mot de passe peut être changé alors que l'écran dit « Rien n'est enregistré ». L'appareil est alors déconnecté, et le nouveau mot de passe marche. Rare, et la personne connaît les deux.
- À regarder sur le vrai écran : les six thèmes, 320 et 375 px, le clavier. Sans doute pas vérifiable ici : un vrai gestionnaire de mots de passe, un lecteur d'écran, Safari et Firefox.
