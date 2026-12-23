# ADR 165 — Garder les codes de secours en une seule ligne chiffrée par compte

- Status: proposed
- Date: 2026-12-23
- Scope: story s48-recovery-codes
- Number in the code and the docs: D-165

## Context
D-160 demande des codes de secours que l'on peut relire, chiffrés dans la base, et remplacés tous ensemble : quand l'un d'eux sert, quand le mot de passe change, ou à la demande. Il reste à dire comment les garder, et avec quelle clé.

## Decision
- **Une table à part, une ligne par compte.** Toute la série tient dans un seul texte chiffré, réécrit en entier à chaque remplacement. La ligne s'efface avec le compte.
- **Chiffrement** par `Fernet`, de `cryptography`, déjà utilisé par l'app. Un texte modifié ou une autre clé donnent une erreur, jamais un faux code.
- **Une clé par compte**, tirée de `SESSION_SECRET` par `Context.key_for`, avec l'identifiant du compte dans le nom de la clé.
- **Codes de 16 caractères**, soit environ 79 bits, avec l'alphabet des codes de groupe. La longueur n'est pas un réglage.

## Considered options
- Une ligne par code, avec un état « utilisé » — écarté : un code qui sert remplace toute la série, donc cet état ne servirait jamais.
- Une colonne de plus dans `users` — écarté : l'app lit cette ligne à chaque demande, et les codes n'ont pas à la suivre partout.
- Une empreinte, comme pour le mot de passe — écarté : D-160 veut pouvoir relire les codes.
- Une clé commune à tous les comptes — écarté : une ligne recopiée d'un compte à l'autre y serait valable.
- Un secret à part, réservé aux codes — écarté : un secret de plus à créer et à garder, sur le même serveur. Il éviterait seulement de perdre les codes quand `SESSION_SECRET` change.

## Consequences
- Remplacer la série est une seule écriture : il n'y a jamais un mélange d'anciens et de nouveaux codes.
- Qui a la base et `SESSION_SECRET` peut lire les codes (déjà accepté par D-160).
- Changer `SESSION_SECRET` rend tous les codes illisibles, sans retour possible sauf à remettre l'ancien. Une personne qui a aussi oublié son mot de passe perd alors son compte. Le guide de mise en ligne le dit, à l'étape 8.
- Passer un jour à un secret à part demandera de garder l'ancienne clé le temps de tout rechiffrer.
