# ADR 069 — Trois noms à l'écran : Étiquette, Dossier, Groupe

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-69
- Completed or changed by: ADR 110

## Context
Question ouverte Q-9 : Un même label peut-il être posé sur des decks et sur des utilisateurs ? L'un est personnel par défaut, l'autre jamais.

Recommandation donnée avec la question : Proposée et non retenue en l'état : choisir à la création si le label sert aux objets ou aux utilisateurs, sans pouvoir changer ensuite. À reprendre.

## Decision
Trois noms à l'écran pour un seul modèle (complète D-39 et D-68, tranche Q-9) : « label » reste le terme du modèle et des specs, l'utilisateur ne le voit jamais. 🏷 **Étiquette** : label personnel posé sur des decks et des cartes, vu de son seul créateur, pour trier et réviser. 📁 **Dossier** : une étiquette partagée, qui donne accès à son contenu ; elle redevient une étiquette quand le partage cesse. 👥 **Groupe** : label posé sur des personnes ; on le choisit à la création, et il ne peut devenir ni étiquette ni dossier. Un même label ne se pose donc pas à la fois sur des objets et sur des personnes. Chaque nom a son icône, toujours accompagnée du texte. L'app rappelle en une phrase ce que fait chacun là où on les crée et où on les partage. Complétée par D-110 (étiquettes publiques du catalogue).
