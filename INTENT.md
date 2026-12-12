# Intention · Learning App · première version, sans IA

## Produit

Une app pour apprendre à partir de mes propres sources (PDF, Markdown, texte collé).
Plusieurs utilisateurs, chacun avec ses propres sources, invisibles des autres.
Je lis une source découpée en sections, j'écris mes questions à partir d'une section, je fais un quiz pour chaque section, et je revois les questions au bon moment grâce à la répétition espacée.
Une question entre en révision après son premier quiz. Les réponses aux quiz ne comptent pas pour la planification.

## Architecture

Un back-end unique expose un contrat d'API ; le client web ne parle qu'à ce contrat.
Les règles métier (découpage des sources, correction des quiz, planification des révisions) sont du code pur qui ne connaît pas le stockage, avec des tests unitaires.
Les données vivent dans une base ; les fichiers importés dans un stockage d'objets à part.
La configuration est externe au code, sans aucun secret dans le dépôt.

## Contraintes

Back-end en Python avec FastAPI, contrat OpenAPI.
Client web en Next.js.
Docker d'abord : toute la stack démarre avec une commande, en local comme en CI.
Configuration par variables d'environnement.
Connexion uniquement par Google, obligatoire en production.
Un mock remplace Google et permet de tester hors ligne, en local et en CI. On peut activer et désactiver librement le mock ou l'authentification.
Hébergement dans l'Union européenne, conforme au RGPD.

PDF : découpé selon ses signets, sinon une section par N pages, N paramétrable dans l'application.
Markdown : selon ses titres #, ##, ###, ####.
Texte collé : découpé par paragraphes.

## Hors périmètre

Pas d'IA : ni génération de leçons ou de questions, ni tuteur.
Pas d'app mobile, pas de partage entre utilisateurs.
Pas de pages web, d'OCR ni de vidéos comme sources.
Pas de paiement.

## Critères d'acceptation

- J'importe un PDF, il est découpé selon les signets, et personne d'autre ne le voit.
- J'écris une question à partir d'un passage : choix unique, choix multiple ou vrai/faux, avec la ou les bonnes réponses et une explication. La question renvoie à ce passage. Un champ facultatif permet d'ajouter des indices.
- Une question à choix multiple n'est réussie que si toutes les bonnes réponses, et elles seules, sont cochées ; sinon elle est ratée.
- Le quiz d'une section me pose ses questions, options mélangées, sans montrer les réponses.
- La révision du jour permet d'avoir un quiz de 20 questions déjà précédemment posées.
- Lors du quiz, j'ai des indices pouvant me guider vers la réponse. Je les affiche un par un. Utiliser un indice rend la question ratée
- Après validation d'un quiz, je vois mon score et, pour chaque question, les bonnes réponses, l'explication et le passage.
- La révision du jour me pose les questions à revoir aujourd'hui.
- Une question ratée revient plus tôt, une question réussie plus tard.
- Après redémarrage de l'app, mes sources et mes questions sont toujours là.
- Je peux reset le suivi d'une question, cela programmera la question pour la prochaine révision.
