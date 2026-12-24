---
validated: yes
---

# Design — s46-password-sign-in

Maquette : `mockup.html`, treize cas, à ouvrir dans un navigateur. Des menus changent le style, le mode, la taille et la langue.
C'est une référence, pas du code à copier : les écrans se construisent avec les composants de `web/components`.

## Écrans

| Écran | Adresse | Nature |
|---|---|---|
| Se connecter | `/sign-in` | Refait : le bouton Google laisse la place à un formulaire |
| Créer un compte | `/sign-in/new`, nom à confirmer au plan | Nouveau |
| Bienvenue (`/sign-in/welcome`) | inchangé | Ne sert plus qu'au faux Google, en développement |

L'inscription tient sur **un seul écran** (question 6 de la recherche) : rien n'est gardé entre deux étapes, donc rien n'est à effacer si la personne s'arrête.

## Se connecter

De haut en bas : retour vers « Decks », titre, erreur éventuelle, puis :

| Élément | Composant | Détail |
|---|---|---|
| Pseudonyme ou adresse e-mail | `TextField` | `autoComplete="username"`, sans majuscule ni correction automatiques |
| Mot de passe | `TextField` | `type="password"`, `autoComplete="current-password"` |
| Afficher le mot de passe | `CheckboxField` | Vide à l'ouverture. Change le champ, n'envoie rien |
| Se connecter | `Button` principal | |
| Pas encore de compte ? | `Card` et `ButtonLink` secondaire | Dit pourquoi avoir un compte, mène à l'inscription |
| Utiliser le faux Google | `ButtonLink` discret | Seulement en mode `mock`, jamais en production |

## Créer un compte

De haut en bas : retour « Continuer sans compte », titre, pourquoi avoir un compte, puis :

| Élément | Composant | Détail |
|---|---|---|
| J'ai 15 ans ou plus | `CheckboxField` | Vide à l'ouverture (D-89), avec l'article de loi (D-90). Repris de `welcome-form.tsx` |
| Pseudonyme | `TextField` | `autoComplete="username"` |
| Adresse e-mail | `TextField` | `type="email"`, `autoComplete="email"` |
| Mot de passe | `TextField` | `autoComplete="new-password"`. L'aide dit la longueur minimale |
| Afficher le mot de passe | `CheckboxField` | Remplace un deuxième champ de confirmation |
| Avertissement | `Message` `warning` | Toujours visible, juste avant le bouton (AC12) |
| Créer mon compte | `Button` principal | |
| Vous avez déjà un compte ? | `ButtonLink` discret | Mène à la connexion |

**Prénom et nom ne sont pas demandés.** Ils sont facultatifs (D-63) et se remplissent dans « Moi ». `ProfileFields` les affiche aujourd'hui avec le pseudonyme : il faudra n'en reprendre que le pseudonyme.

## États

| État | Ce qu'on voit | Cas |
|---|---|---|
| Mauvais identifiant ou mot de passe | Message en haut. Le même si le compte n'existe pas (AC7) | 3 |
| Trop d'essais | Message en haut, avec la durée. Le même si le compte n'existe pas (AC8) | 4 |
| Sans réseau | Message en haut | 5 |
| Âge non déclaré | Message sous la case | 9 |
| Pseudonyme, adresse ou mot de passe refusé | Texte sous le champ, qui est entouré | 10 à 13 |
| Envoi en cours | Rien ne change : le bouton garde le focus et un second clic est ignoré (`useSend`) | — |
| Réussite | Une page entière se charge, celle demandée au départ | — |
| Compte en cours de suppression | `LeavingScreen`, inchangé (AC11) | — |

- Un refus à la fois, le premier dans l'ordre de l'écran. Le curseur va dans le champ à corriger.
- Ce qui est tapé reste en place après un refus, mot de passe compris.
- Chaque erreur montre son code, par `useErrorText` (D-150). Les noms `sign_in_wrong`, `sign_in_blocked`, `email_invalid`, `email_taken` et `password_too_short` sont proposés ; le plan les fixe.
- 15 ans, 30 caractères, 16 caractères et 15 minutes sont des réglages : les textes les reçoivent en paramètre.

## Ce qui change ailleurs

- Les neuf liens « Se connecter avec Google » (`SignInLink`) deviennent « Se connecter » et mènent à `/sign-in`. La page à retrouver suit, y compris de la connexion à l'inscription.
- Les textes `signIn`, `whatGoogleGives` et `aboutEmail` parlent de Google : à remplacer, dans les deux langues.

## Hors de cette story

Mot de passe oublié, codes de secours et questions de sécurité ; changer son mot de passe ; administrateurs ; bouton Google. Rien ne les annonce à l'écran.
L'avertissement sur l'oubli changera quand les codes de secours arriveront.

## Design system gaps

- **`CheckboxField` n'a pas d'erreur**, contrairement à `TextField`. Ici, un `Message` placé sous la case en tient lieu. Le message n'est donc pas relié à la case pour un lecteur d'écran, mais il est annoncé (`role="alert"`).
- **Pas de champ mot de passe avec son bouton « afficher ».** Une case à cocher suffit, sans nouveau composant.

## Vérifié

Ouvert dans Chromium par Playwright, servi en HTTP sur le port 3046 : les six thèmes, sur téléphone (375 px) et sur ordinateur, en français et en anglais. Aucun défilement horizontal. Regardé à l'œil : tous les thèmes et les deux tailles en français, trois thèmes sur téléphone en anglais ; aucun contenu coupé.

Pas vérifié : Safari et Firefox, un vrai téléphone, un lecteur d'écran, un gestionnaire de mots de passe. La règle du site demande aussi 320 px : à regarder sur les vrais écrans.

La maquette charge ses polices chez Google, pour l'aperçu seulement. L'app garde ses polices hébergées avec elle (D-48).
