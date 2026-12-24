# ADR 159 — Se connecter avec un mot de passe, Google plus tard

- Status: accepted
- Date: 2026-12-22
- Scope: framing
- Number in the code and the docs: D-159

## Context
L'app ne connaissait que Google, et refusait de démarrer en production sans lui (D-85). Configurer Google Cloud bloque la première mise en ligne. Intention : `docs/intents/i001-internal-sign-in.md`.

## Decision
Change D-85 et D-63, et complète D-45 : se connecter, avec ou sans Google, ajoute au compte ce qui a été créé sans compte.
- **Le compte.** Pseudonyme, adresse e-mail et mot de passe sont obligatoires. On se connecte avec le pseudonyme ou l'adresse, plus le mot de passe. L'âge minimum reste à déclarer (D-89).
- **L'adresse.** L'app n'envoie aucun e-mail : l'adresse n'est pas vérifiée. Elle ne sert qu'à un compte. L'inscription dit si elle est déjà prise ; l'écran de connexion ne dit jamais si un compte existe.
- **Le mot de passe.** Il a au moins 16 caractères (réglable). Il n'est jamais gardé en clair, et les essais sont limités, par identifiant saisi : un blocage ne dit jamais quel pseudonyme va avec quelle adresse (D-60).
- **En production.** L'app démarre sans aucun réglage Google. Elle refuse toujours de démarrer sans authentification ou avec le faux Google. Google y reste éteint tant qu'il n'est pas ajouté à côté de ces comptes : choisi en production, l'app refuse aussi de démarrer. Choisi sans ses deux réglages, il empêche de démarrer partout, production ou non.
- **Google et le faux Google** restent dans le code ; le faux Google sert aux tests.

## Considered options
- Garder Google seul — écarté : sa configuration bloque la mise en ligne.
- Une adresse facultative — écarté : l'adresse reste obligatoire (D-63), et servira à relier le compte à Google.
- Vérifier l'adresse par un e-mail — écarté : l'app n'envoie pas d'e-mail, et un service d'envoi serait un compte de plus à configurer.

## Consequences
L'app garde maintenant des empreintes de mots de passe : une fuite de la base devient plus grave. Une personne peut s'inscrire avec l'adresse d'une autre, qui ne pourra pas l'utiliser avant l'arrivée de Google ; elle ne reçoit rien de ce qui est destiné à cette adresse (D-163).
