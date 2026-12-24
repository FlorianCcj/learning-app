# ADR 164 — Garder l'empreinte des mots de passe avec Argon2id

- Status: accepted
- Date: 2026-12-22
- Scope: story s46-password-sign-in
- Number in the code and the docs: D-164

## Context
Avec D-159, l'app garde des mots de passe. Elle n'en garde qu'une empreinte, faite par une fonction lente : si la base fuit, retrouver un mot de passe doit coûter cher. `cryptography` est déjà une dépendance de l'API.

## Decision
Argon2id, fourni par `cryptography`, avec 19 Mio de mémoire, 2 passes et 1 voie : un des réglages minimums que conseille l'OWASP. L'empreinte est au format PHC, qui contient ses réglages et son sel : on pourra les durcir plus tard sans perdre les anciennes.

## Considered options
- `scrypt`, de la bibliothèque standard — écarté : l'OWASP le garde pour les cas où Argon2id manque. À réglage conseillé, il est plus lent ici (118 à 211 ms contre 17 ms) et prend jusqu'à 128 Mio.
- Un paquet dédié, comme `argon2-cffi` — écarté : une dépendance de plus pour la même fonction.

## Consequences
Pas de nouveau paquet. Chaque essai de connexion prend 19 Mio et environ 17 ms, mesurés sur un Mac : le nombre d'essais est donc limité. Pas encore vérifié sur Vercel.
