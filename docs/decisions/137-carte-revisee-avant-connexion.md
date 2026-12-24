# ADR 137 — Même carte révisée sans compte et avec un compte

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-137

## Context
Question ouverte Q-45 : Une carte a été révisée à la fois sans compte (par un lien de lecture) et avec un compte. Quelle progression garder à la connexion ?

Recommandation donnée avec la question : Celle du compte.

## Decision
Même carte révisée sans compte et avec un compte (complète D-45 et D-97, tranche Q-45) : à la connexion, la progression du compte est gardée, celle de la session est abandonnée pour cette carte. Les autres cartes gardent la progression de la session.
