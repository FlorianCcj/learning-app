# ADR 108 — Règles du suivi de classe

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-108
- Completed or changed by: ADR 115, 139, 153

## Context
Question ouverte Q-41 : Suivi par élève (D-98) : que voit l'enseignante, et l'élève le sait-il ?

Recommandation donnée avec la question : Pour les decks partagés avec ce groupe seulement : ajouté ou non, part de cartes acquises, date de la dernière révision. Jamais les notes carte par carte, ni les autres decks. Visible des propriétaires du groupe, pas des modérateurs, qui peuvent être des élèves. L'élève l'apprend à l'entrée du groupe, accepte ou refuse, et voit ce que voit l'enseignante ; s'il refuse, sa ligne dit « ne partage pas ».

## Decision
Suivi de classe (complète D-96 et D-98, tranche Q-41). **Se déclarer** : un propriétaire du groupe active le suivi en déclarant explicitement « J'enseigne à ce groupe » ; la case n'est jamais cochée d'avance. C'est une déclaration, l'app ne la vérifie pas. Les membres voient qui l'a faite. **Qui voit** : seuls les propriétaires qui ont fait cette déclaration, jamais les modérateurs. **Accord** : l'élève est informé de ce qui sera visible et par qui, à l'entrée du groupe ou quand le suivi est activé ; il accepte ou refuse, et peut changer d'avis. Sans réponse, rien n'est montré. S'il refuse, sa ligne dit « ne partage pas ». Cet accord est distinct de celui qui montre son nom. L'élève voit sa propre ligne, telle que l'enseignant la voit. **Ce qui est montré**, pour les decks partagés avec ce groupe seulement : ajouté ou non, cartes nouvelles, fragiles et acquises (D-102), date de la dernière révision. Jamais les notes, ni les autres decks. **Filtres**, qui se combinent : texte contenu dans le nom ou le pseudonyme, deck ou dossier, ajouté ou non, part de cartes acquises, date de la dernière révision. La progression d'ensemble et les lignes se recalculent sur les élèves filtrés. La recherche par nom ne porte que sur les noms que les élèves ont choisi de montrer (D-96), sinon sur le pseudonyme. L'ensemble dit combien d'élèves ne partagent pas ; ils ne comptent pas dans les moyennes. Traitement de données de mineurs : à faire confirmer juridiquement avant la mise en production. Modifiée par D-115 : la progression est partagée par défaut, l'élève peut arrêter le partage. Complétée par D-139 (évolution dans le temps).
