---
id: i001-internal-sign-in
validated: yes
source: repo
author: propriétaire du projet
validated-by: propriétaire du projet
validated-at: 2026-12-22T18:33:56Z
---
# Intent — Se connecter sans Google

## Problem
Configurer Google Cloud bloque la mise en ligne. Or l'app refuse de démarrer en production sans Google (D-85).

## Expected outcome
- L'app démarre en production sans aucun réglage Google.
- Une personne s'inscrit, se déconnecte, se reconnecte sur un autre appareil, et retrouve ses decks et sa progression.

## Affected users
- Toute personne qui veut un compte. L'usage sans compte ne change pas : ce qu'elle a créé avant s'ajoute à son compte (D-45).
- Les administrateurs de l'instance.

## Constraints

### Le compte
- Pseudonyme, e-mail et mot de passe sont obligatoires. On se connecte avec le pseudonyme ou l'e-mail, plus le mot de passe.
- L'app n'envoie aucun e-mail : l'adresse n'est pas vérifiée. Tant qu'elle ne l'est pas, elle n'ouvre aucun partage.
- Une adresse ne sert qu'à un compte. L'inscription dit donc si elle est déjà prise ; l'écran de connexion ne dit jamais si un compte existe.
- L'âge minimum reste à déclarer à l'inscription (D-89).
- Le mot de passe n'est jamais gardé en clair, et les essais sont limités.

### Mot de passe oublié
- Des codes de secours sont donnés à l'inscription, chacun valable une fois.
- On peut les revoir dans son compte, après avoir retapé son mot de passe. Ils sont chiffrés dans la base.
- On peut configurer des questions de sécurité dans les paramètres du compte. Bien répondre lance une demande qui aboutit après 48 h (réglable). D'ici là, la personne connectée ailleurs est prévenue dans l'app et peut l'annuler.
- Changer de mot de passe déconnecte les autres appareils.
- Sans mot de passe, ni code, ni question configurée, le compte est perdu. L'app le dit à l'inscription.

### Administrateurs
- Le premier saisit dans l'app un code d'installation, mis dans la configuration. Ce code ne sert qu'une fois.
- Un administrateur nomme les autres par leur pseudonyme exact, après avoir retapé son mot de passe. Il peut aussi retirer ce rôle, sauf au dernier administrateur.
- Le rôle est lié au compte, pas au pseudonyme, qui peut changer de main.
- Un seul administrateur suffit : l'app n'en demande pas un deuxième.
- Un administrateur voit et traite aussi les signalements des decks qu'il a créés.

### Hors de cette intention
Google viendra plus tard, à côté de ces comptes :
- si l'e-mail est le même, l'app propose de relier les deux comptes, après avoir demandé une fois le mot de passe ;
- sans ce mot de passe, Google crée un compte à part, et l'ancien compte doit donner une autre adresse.

### Limite acceptée
L'adresse n'étant pas vérifiée, une personne peut s'inscrire avec celle d'une autre. Elle ne reçoit rien de ce qui est destiné à cette adresse, mais la personne à qui elle appartient ne peut pas l'utiliser avant l'arrivée de Google.

## Open questions
Aucune ne bloque. À régler dans les stories :
- longueur minimale du mot de passe ;
- nombre de codes de secours, de questions et d'essais.

## Scope decisions
Changements du PRD, à écrire en décisions avec les stories :
- « Connexion uniquement par Google » et le refus de démarrer sans Google (D-85) : la connexion interne vient d'abord, Google plus tard. Démarrer en production sans aucune authentification, ou avec le faux Google, reste refusé.
- Les administrateurs ne sont plus désignés par la configuration, sauf le premier par le code d'installation.
- Le créateur d'un deck signalé ne sait pas qui a signalé et ne voit ni le texte ni les commentaires (D-73) : cela reste vrai pour tous, sauf pour un administrateur. D-151 est à remplacer.
- Inviter ou partager par e-mail (D-62, D-64) n'est plus proposé tant que Google n'est pas là. Restent le pseudonyme exact, le lien et le code de groupe.
- Le code Google et le faux Google des tests restent dans l'app, éteints en production.

## Origin
Demande de la personne qui porte le projet, le 2026-12-22, en suivant le guide de mise en ligne (`docs/deployment.md`, étape 3).

## Stories
- s46-password-sign-in — S'inscrire et se connecter avec un mot de passe
- s47-change-password — Changer son mot de passe
- s48-recovery-codes — Retrouver son compte avec un code de secours
- s49-first-admin — Devenir le premier administrateur
- s50-no-email-sharing — Partager sans adresse e-mail
- s52-admin-own-reports — Traiter les signalements de ses propres decks
- s51-name-admins — Nommer d'autres administrateurs
- s53-security-questions — Retrouver son compte avec des questions
