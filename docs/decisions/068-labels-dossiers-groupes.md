# ADR 068 — Précisions sur les labels, les dossiers et les groupes

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-68
- Completed or changed by: ADR 069, 070, 088, 095, 116

## Context
Question ouverte Q-11 : INTENT.md dit que les labels que d'autres posent sur un deck « ne changent rien pour moi », ce qui est faux pour un label partagé avec moi, qui me donne un accès.

Recommandation donnée avec la question : Proposée et non retenue en l'état : écrire « les labels personnels que d'autres posent ». À reprendre.

## Decision
Précisions sur les labels, les dossiers et les groupes (complète D-39 et D-44, tranche Q-11) : donner un droit à un groupe (label posé sur des utilisateurs) est réservé aux propriétaires et aux modérateurs de ce groupe ; en être membre ne suffit pas. Un membre s'ajoute par pseudonyme exact ou e-mail exact, comme un partage (D-62 à D-64) ; il est prévenu dans l'app et peut quitter le groupe. Avant de partager un label ou de ranger un objet dans un dossier partagé, l'app demande une confirmation, avec le nombre de personnes et d'objets concernés. « Ranger dans… » ne propose que les dossiers où l'on a au moins l'édition. Une personne qui perd l'accès à un deck, à une carte ou à un dossier est prévenue, et sa progression est gardée : elle la retrouve si l'accès lui est rendu. Seuls les labels personnels des autres ne changent rien pour moi ; un label partagé avec moi me donne un accès. Complétée par D-88 (ajout par liste). Modifiée par D-116 : la personne invitée doit accepter.
