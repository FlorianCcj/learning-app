---
name: revue-ux
description: Challenge et valide l'UX/UI de Learning App (storyboards ou écrans réels), avec mesures et parcours dans la peau des utilisateurs (élève, enseignante, sans compte…). Utiliser quand on demande une revue UX, UI ou design, de challenger ou valider un écran ou un storyboard, de vérifier l'accessibilité, ou de se mettre dans la peau d'un utilisateur.
---

# revue-ux · challenger et valider l'UX/UI

Argument ($ARGUMENTS) : un domaine (`revision`, `partage`…), une URL, un persona, ou rien pour tout revoir.

Une revue lit et mesure ; elle ne modifie ni l'app, ni les storyboards. Les corrections se font après accord.

## 1. Lire

- `docs/prd.md`, puis les décisions (`docs/decisions/`, et D-xx dans `assets/archives/docs/DECISIONS.md`) : une décision « Validée » ou « accepted » n'est pas un défaut. On peut la contester, en citant son numéro et le problème concret qu'elle crée.
- La dernière revue de `docs/revues-ux/` : dire ce qui est corrigé, ce qui reste, sans répéter le reste.
- La cible : `docs/storyboards.html` tant que l'écran n'existe pas dans `web/`, l'app réelle ensuite. Si l'app et le storyboard diffèrent, c'est un constat.

## 2. Mesurer

Un chiffre vaut mieux qu'un avis. Ne cite que ce que tu as mesuré.

- Contraste des six thèmes : `python3 .claude/skills/revue-ux/scripts/contraste.py` (code 1 si un seuil n'est pas tenu).
- Dans le navigateur, exécuter le contenu de `scripts/mesures.js` à 375, 768 et 1280 px : débordements, cibles trop petites, champs et boutons sans nom, titres sautés.
- Dans un storyboard, les écrans sont réduits : la taille des cibles n'y a pas de sens. La mesurer sur l'app.
- Regarder au moins un écran de révision et un formulaire dans les trois styles, en clair et en sombre, et en anglais.

## 3. Se mettre dans la peau des utilisateurs

Lire `references/personas.md`. Pour chaque persona concerné, dérouler son parcours écran par écran et répondre à chaque étape :

1. Est-ce que je sais quoi faire, sans connaître le modèle (label, intervalle, droit effectif) ?
2. Est-ce que je peux le faire, là, avec mon appareil et mon temps ?
3. Est-ce que je comprends ce qui s'est passé, et puis-je revenir en arrière ?

Une étape absente des écrans est un constat : chercher ce qui manque, pas seulement ce qui est mal fait.

## 4. Passer la grille de l'app

- **Révision** : une action principale par écran ; note annulable tout de suite ; tout au clavier ; réponse annoncée aux lecteurs d'écran (D-83).
- **Mots** : Étiquette, Dossier, Groupe, jamais « label » (D-69) ; aucun terme de spec à l'écran.
- **Vie privée** : que des pseudonymes (D-60) ; aucun écran ne révèle si une adresse a un compte (D-62), ni qui a signalé (D-73).
- **Actions qui touchent les autres** : nombre de personnes annoncé, confirmation, retour arrière quand il existe. Le bouton dangereux est en contour, avec une icône (D-105).
- **États** : vide, chargement, erreur, sans réseau, droit insuffisant, sans compte, très gros deck.
- **Navigation** : on sait où on est et comment revenir (D-99) ; un même endroit porte toujours le même nom.
- **Thèmes** : couleurs, polices et rayons par les tokens `--ui-*` seulement (D-48).
- **Langues** : rien de coupé en français ni en anglais, aucun texte en dur (D-86).
- **Accessibilité** : contraste de 4,5:1 pour le texte, 3:1 pour les bordures et le focus, cibles de 44 px, focus visible, rien par la seule couleur.

## 5. Rendre

Écrire `docs/revues-ux/AAAA-MM-JJ-<sujet>.md`, sur le modèle de la dernière revue : périmètre et limites, verdict par point de vue, ce qui marche, constats, parcours par persona.

| Gravité | Sens |
|---|---|
| Bloquant | La personne ne peut pas finir ce qu'elle est venue faire, ou perd des données. |
| Important | Elle y arrive avec une erreur, une aide ou un détour. |
| Moyen | Elle hésite. |
| Mineur | Défaut visible, sans effet sur le parcours. |

Chaque constat a un endroit précis, l'effet pour la personne, une seule recommandation et une suite :
- « Correction » s'il contredit déjà une décision ou n'en demande aucune ;
- « Q-xx » s'il demande un choix : le poser dans la revue avec la recommandation ; une fois tranché, il devient un fichier de `docs/decisions/`.

Verdict : **Validé** (aucun bloquant ni important), **À corriger** (aucun bloquant), **Pas encore** (au moins un bloquant).

Dans la réponse : le verdict, les constats bloquants, puis les choix à faire, numérotés. Rappeler que ce regard ne remplace pas un test avec de vraies personnes.
