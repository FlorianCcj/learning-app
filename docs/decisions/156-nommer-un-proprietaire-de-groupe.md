# ADR 156 — Nommer un propriétaire de groupe

- Status: accepted
- Date: 2026-12-22
- Scope: story s36-group-owners
- Number in the code and the docs: D-156

## Context
Le PRD donne plusieurs propriétaires à un groupe. Aucune décision ne dit qui peut être nommé, ni si la personne doit donner un nouvel accord.

## Decision
Complète D-39 et D-116. Un propriétaire nomme propriétaire un membre du groupe, et seulement un membre. La personne n'a pas de nouvel accord à donner, comme pour la modération.

## Considered options
- Nommer une personne extérieure — écarté : personne n'entre dans un groupe sans son accord (D-116). On l'invite d'abord.
- Demander un second accord — écarté : elle a déjà accepté d'entrer, et peut quitter le groupe.

## Consequences
Donner le rôle de propriétaire à quelqu'un d'extérieur se fait en deux temps : l'inviter, puis le nommer. Le rôle de créateur suit une autre règle (D-155).
