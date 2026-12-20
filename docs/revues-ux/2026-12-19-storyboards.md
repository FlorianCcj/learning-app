# Revue UX/UI des storyboards · 2026-12-19

> Suites données le 2026-12-20 : constats repris dans les storyboards, décisions D-93 à D-109. Reste ouvert Q-42 (mots-clés du catalogue).

Périmètre : les 42 cas de `docs/storyboards.html` (162 écrans), les tokens de `web/app/themes.css` et `docs/INTENT.md`.
Méthode : lecture de tous les écrans, mesures (contraste, taille, débordement), puis deux parcours dans la peau d'une enseignante et d'un élève.
Limite : ce sont des maquettes. Personne n'a testé l'app, et aucun vrai utilisateur n'a été interrogé.

## Verdict

| Point de vue | Verdict | En une phrase |
|---|---|---|
| Design | À corriger | Textes clairs et contrastes bons, mais la navigation n'est pas tenue et l'action dangereuse ressemble à l'action principale. |
| Enseignante | Pas encore | Préparer et partager ses decks lui convient ; faire entrer sa classe et savoir qui est qui, non. |
| Élève | Pas encore | Réviser est simple ; commencer, revenir après une absence et signaler une erreur ne le sont pas. |

## Ce qui marche

- La révision va à l'essentiel : une carte, une réponse, quatre notes, la prochaine date sous chaque note.
- Les conséquences sont annoncées avant d'agir : nombre de personnes, de cartes, date d'effacement.
- Les messages sont courts et disent quoi faire.
- Contraste du texte : au moins 4,5:1 sur les couples mesurés, dans les six thèmes (minimum 4,83:1).
- Aucun écran ne sort de son cadre, sur ordinateur ni à 375 px.

## Constats de design

| N° | Gravité | Constat | Recommandation | Suite |
|---|---|---|---|---|
| U1 | Bloquant | « Révision du jour » ne contient que les cartes à échéance (D-58). Une personne qui n'ouvre que cet écran ne voit jamais ses cartes nouvelles. | Proposer des cartes nouvelles à la fin de la révision du jour. | Q-25 |
| U2 | Bloquant | On ne peut ni supprimer une carte, ni la déplacer, ni chercher dans un deck : aucun écran ne le montre, alors qu'un deck peut avoir 1 600 cartes. | Une page de deck avec recherche, filtres, sélection multiple, déplacement et suppression. | Q-34 |
| U3 | Important | Le bouton dangereux a presque la couleur du bouton principal : rapport de 1,02:1 entre les deux en Fiche sombre, 1,21:1 en Fiche clair, 1,19:1 et 1,21:1 en Jeu. « À revoir » prend aussi cette couleur. | Bouton dangereux en contour, avec une icône. | Q-40 |
| U4 | Important | « Mes decks » et « Partagé » séparent ce que la personne cherche au même endroit. Un élève sans deck à lui tombe sur « Mes decks » vide. | Une seule entrée « Decks », filtrée. | Q-33 |
| U5 | Important | Seuls 10 écrans sur 162 montrent la navigation. L'accueil s'appelle « Réviser », « Aujourd'hui » ou « l'accueil » selon l'écran. | Un seul nom, « Réviser », et la navigation sur tous les écrans de premier niveau. | Correction |
| U6 | Important | Sur mobile, « Annuler la dernière note » n'apparaît qu'en fin de session. Une erreur de doigt se corrige tout de suite, pas douze cartes plus tard. | Un bouton « Annuler » dans la barre du haut pendant toute la session. | Correction |
| U7 | Important | Rien sur la perte de réseau pendant une session, ni sur les états de chargement et d'erreur. | Garder les notes sur l'appareil et les renvoyer. Dessiner les états vide, chargement, erreur. | Q-37 |
| U8 | Important | Le choix « J'ai 15 ans ou plus » est déjà activé dans la maquette. Une déclaration doit être un geste de la personne. | Case à cocher, vide au départ ; « Continuer » reste inactif. | Correction |
| U9 | Moyen | « Intervalle global », « intervalle du jour », « remis à zéro pour les 120 cartes » : ce sont des mots de spec. | À l'écran : « Revient dans 4 jours » et « Réviser quand même ». La règle ne change pas. | Correction |
| U10 | Moyen | Modifier une carte ouvre une fenêtre, puis une seconde pour choisir « correction mineure » ou « changement de sens ». Pour 40 fautes, cela fait 40 questions. | Le choix dans la même fenêtre, sur « correction mineure » par défaut. | Q-39 |
| U11 | Moyen | Les icônes sont des emojis : leur dessin change selon l'appareil, et un lecteur d'écran lit leur nom. | Un jeu d'icônes SVG, cachées aux lecteurs d'écran quand un texte les accompagne. | Correction |
| U12 | Moyen | « Création · @lea_m » dans les réglages ne se comprend pas seul. | « Créé par @lea_m » ; garder « Création » pour nommer le droit. | Correction |
| U13 | Moyen | Les quatre notes ne sont jamais expliquées. | Une aide à la première révision, en une phrase par note. | Correction |
| U14 | Mineur | Dans la barre du bas, « Mes decks » passe sur deux lignes et « Catalogue » dépasse de sa case quand l'écran est étroit. | Quatre entrées au lieu de cinq règlent les deux (U4). | Q-33 |
| U15 | Mineur | L'introduction de « Decks et cartes » annonce des images et des sons, alors que la première version est en texte seul (D-49). | Corriger la phrase. | Correction |

## Dans la peau d'une enseignante

Mme Roy, 2nde, 28 élèves, une heure le dimanche soir pour tout préparer.

1. **Importer ses decks** : oui. L'aperçu et le rapport la rassurent.
2. **Les partager** : oui. « 28 personnes auront la lecture sur 3 decks » est exactement ce qu'elle veut lire.
3. **Faire entrer sa classe** : non. Elle n'a pas les pseudonymes de ses élèves, et l'app n'envoie pas d'e-mail : elle doit récolter 28 adresses Google, puis prévenir chacun. Elle attend un lien ou un code à afficher au tableau (Q-29).
4. **Inscrire toute la classe** : non. En 2nde, une partie des élèves a 14 ans. Ils ne peuvent pas créer de compte (D-89), ni lire un deck sans compte (D-46) (Q-31).
5. **Savoir qui est qui** : non. Dès que l'élève ouvre le deck, son pseudonyme remplace l'adresse (D-64). Elle ne sait plus qui est @nina_bio, sauf si l'élève a trouvé le réglage qui montre son nom (Q-30).
6. **Ajouter un deck en mars** : à moitié. Toute la classe y a accès, mais chacun doit penser à l'ajouter à ses révisions (Q-28).
7. **Savoir si la classe révise** : non. Aucun retour, même global (Q-32).
8. **Corriger 40 fautes** : pénible, à cause des deux fenêtres par carte (Q-39).

## Dans la peau d'un élève

Nina, 15 ans, sur son téléphone, dix minutes dans le bus.

1. **Comprendre quoi faire** : oui. Le nombre de cartes du jour est en grand.
2. **Commencer un deck de sa prof** : non. Elle l'ajoute à ses révisions, mais « Révision du jour » reste vide : ses cartes sont nouvelles (Q-25).
3. **Réviser** : oui. Rapide, lisible, les notes ont un texte.
4. **Se tromper de note** : agaçant sur mobile (U6).
5. **Perdre le réseau dans un tunnel** : inconnu, rien n'est prévu (Q-37).
6. **Trouver une faute dans une carte** : non. Elle n'a que la lecture et ne peut prévenir personne. Le signalement ne vaut que pour les decks publics (Q-27).
7. **Revenir après deux semaines** : non. Elle tombe sur plusieurs centaines de cartes, sans moyen d'en prendre vingt (Q-26).
8. **Savoir si elle progresse** : non. Rien ne dit ce qui est acquis (Q-36).
9. **Penser à revenir demain** : non. L'app ne rappelle rien (Q-35).
10. **Chercher un deck public de maths de 2nde** : non. La recherche ne porte que sur le nom (Q-38).

## Gardé pour plus tard

Donner une date ou un examen à toute une classe, écrire un mot à un groupe, réviser entièrement hors ligne.
