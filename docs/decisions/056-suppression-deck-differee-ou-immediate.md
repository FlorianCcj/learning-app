# ADR 056 — Suppression d'un deck, différée ou immédiate

- Status: proposed
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-56
- Completed or changed by: ADR 072, 084

## Decision
Suppression d'un deck (remplace D-52, complète D-21 et D-35) : avant de confirmer, l'app propose d'exporter le deck ou de transmettre le rôle de créateur. Le créateur choisit ensuite entre deux suppressions. **Différée** : il n'en veut plus mais laisse aux autres le temps de le récupérer ; le deck, marqué comme supprimé avec sa date d'effacement, reste accessible en consultation, en révision et en copie à ceux qui y avaient accès. **Immédiate** : plus personne n'a accès au deck ; chaque personne qui y a ajouté ou modifié des cartes trouve dans sa corbeille un deck composé de ces seules cartes. Dans les deux cas, récupérer un deck, c'est le copier : la copie appartient à celui qui la fait et démarre sans progression (D-04). La corbeille a une durée fixée par la configuration (valeur par défaut dans le TAD), puis tout est effacé. Les personnes qui avaient accès sont prévenues dans l'app, hors lecture publique ; un deck public sort du catalogue dès la suppression. Conséquence : chaque carte garde la liste des personnes qui l'ont modifiée. Complétée par D-84 (annulation).
