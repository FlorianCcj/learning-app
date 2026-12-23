# ADR 166 — Garder le rôle d'administrateur et les codes d'installation utilisés

- Status: proposed
- Date: 2026-12-23
- Scope: story s49-first-admin
- Number in the code and the docs: D-166

## Context
D-161 lie le rôle d'administrateur au compte, et veut qu'un code d'installation ne serve qu'une fois, même après un redémarrage et même si le compte qui s'en est servi est effacé. Il reste à dire où garder le rôle, et comment reconnaître un code déjà utilisé.

## Decision
- **Le rôle est une ligne d'une table à part**, `administrators`, avec le seul identifiant du compte. Elle s'efface avec lui. Le rôle est relu à chaque demande.
- **Les codes utilisés sont dans une autre table**, `used_install_codes` : une empreinte et la date d'usage, sans lien vers une personne. Aucune ligne n'en est jamais retirée par l'app.
- **L'empreinte est un SHA-256 simple**, comme celle des sessions, sans clé. Le code est nettoyé des espaces autour avant.

## Considered options
- Une colonne de plus dans `users` — écarté : l'effacement d'un compte vide ses colonnes une par une, à la main. Un oubli laisserait le rôle.
- Une empreinte avec une clé tirée de `SESSION_SECRET`, comme les compteurs d'essais — écarté : changer ce secret ferait oublier tous les codes utilisés, et l'ancien resservirait.
- Une empreinte lente, comme pour un mot de passe — écarté : le code fait 32 caractères au moins et se tire au hasard. Il ne se devine pas depuis son empreinte.
- Garder seulement le dernier code utilisé — écarté : remettre une valeur plus ancienne dans la configuration la ferait resservir.
- Noter qui s'est servi du code — écarté : la ligne survit au compte, donc elle garderait une trace de la personne.

## Consequences
- Effacer un compte retire le rôle sans code de plus.
- Changer `SESSION_SECRET` ne fait pas oublier les codes utilisés.
- Restaurer une ancienne copie de la base, ou défaire la migration, les fait oublier. Il faut alors mettre un nouveau code dans la configuration, ou aucun. Le guide de mise en ligne le dit.
- Un code court ou écrit à la main se devinerait depuis son empreinte par qui a la base. L'app vérifie sa longueur, pas qu'il est tiré au hasard. Une fois utilisé, il ne vaut plus rien.
- Nommer d'autres administrateurs (s51) ajoute des lignes à la même table.
