# ADR 163 — Pas de partage par adresse e-mail sans Google

- Status: accepted
- Date: 2026-12-22
- Scope: framing
- Number in the code and the docs: D-163

## Context
D-62 et D-64 ouvrent un partage à la personne qui se connecte avec l'adresse invitée. Google vérifiait cette adresse. Avec D-159, elle ne l'est plus : n'importe qui pourrait s'inscrire avec l'adresse d'une autre personne et recevoir ses partages.

## Decision
Suspend le partage par adresse de D-62, D-63 et D-64.
- Tant qu'une adresse n'est pas vérifiée, elle n'ouvre aucun partage ni aucune invitation.
- Tant que Google n'est pas là, l'app ne propose plus de partager ou d'inviter par adresse, et l'API le refuse. Restent le pseudonyme exact et, pour un groupe, le lien et le code.

## Considered options
- Garder ces partages en attente jusqu'à l'arrivée de Google — écarté : la personne croirait avoir partagé.
- Supprimer le code de ces partages — écarté : il servira avec Google.

## Consequences
On ne peut plus inviter une personne qui n'a pas encore de compte, sauf dans un groupe, par un lien ou un code.
