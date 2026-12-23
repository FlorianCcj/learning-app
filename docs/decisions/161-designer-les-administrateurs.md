# ADR 161 — Désigner les administrateurs dans l'app

- Status: accepted
- Date: 2026-12-22
- Scope: framing
- Number in the code and the docs: D-161
- Completed or changed by: ADR 166

## Context
D-14 désigne les administrateurs par une liste d'identifiants Google dans la configuration. Sans Google (D-159), ces identifiants n'existent pas.

## Decision
Change D-14 sur la façon de désigner les administrateurs. Leur rôle ne change pas.
- **Le premier** saisit dans l'app un code d'installation, mis dans la configuration. Chaque code ne sert qu'une fois. Une nouvelle valeur dans la configuration nomme un administrateur à son tour, même s'il en reste un : c'est le recours si le seul administrateur perd son compte.
- **Les autres** sont nommés par un administrateur, avec leur pseudonyme exact, après avoir retapé son mot de passe. Il peut aussi retirer ce rôle, de la même façon, sauf au dernier administrateur.
- **Le dernier administrateur** peut supprimer son compte, après un avertissement : chacun peut faire effacer ses données.
- **Le rôle est lié au compte**, pas au pseudonyme, qui peut changer de main.
- **Un seul administrateur suffit** : l'app n'en demande pas un deuxième.

## Considered options
- Une liste de pseudonymes ou d'adresses dans la configuration — écarté : un pseudonyme change de main, et une adresse n'est pas vérifiée.
- Le premier inscrit devient administrateur — non retenu : n'importe qui pourrait s'inscrire avant la personne qui installe l'app.
- Exiger deux administrateurs — écarté : une personne seule doit pouvoir tenir son instance.

## Consequences
`ADMIN_GOOGLE_IDS` disparaît. Nommer quelqu'un ne demande plus de redéployer. Le code d'installation est un secret de plus à garder jusqu'à son usage.

L'intention réserve ce code au premier administrateur. La nouvelle valeur qui en nomme un autre, et la règle sur le dernier administrateur, ont été ajoutées à la relecture du découpage, le 2026-12-22.
