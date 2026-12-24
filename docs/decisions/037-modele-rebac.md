# ADR 037 — Modèle d'accès ReBAC

- Status: superseded by ADR 039
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-37

## Decision
Modèle d'accès ReBAC (remplace D-17, D-20 et D-32) : tout accès est une relation « sujet — droit — objet », posée explicitement par quelqu'un qui en a le droit. Sujets : un utilisateur, ou les porteurs d'un label. Objets : un deck, une carte, un label. Héritage : un droit sur un deck vaut pour ses cartes ; un droit sur un label vaut pour les decks et les cartes qui le portent (le label est un dossier). Droit effectif = le plus haut des droits obtenus par un chemin de relations, et de la lecture publique ; plus de plafond ni de calcul « sans les règles ». Ranger un objet dans un label (le lui poser) demande la gestion de l'objet et au moins l'édition du label ; l'en sortir demande l'un des deux. Changement assumé : un deck rangé dans un label partagé le reste si celui qui l'y a rangé perd ensuite ses droits, jusqu'à ce qu'un gestionnaire l'en sorte. Droits sur un label : lecture < édition < gestion < propriétaire < créateur, comme un deck, plus la modération à part : poser le label sur des utilisateurs et le leur retirer, et donner la modération ; elle ne donne aucun droit sur les objets (différente des administrateurs d'instance, D-14). Délégation : on ne donne jamais plus que son propre droit. Le calcul reste du code pur en Python, sans moteur externe (OpenFGA, SpiceDB) tant que les volumes ne l'exigent pas.
