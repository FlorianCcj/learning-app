# ADR 154 — Délai de transmission par objet : maximum et demandes en cours

- Status: accepted
- Date: 2026-12-22
- Scope: story s32-transfer-deadline
- Number in the code and the docs: D-154

## Context
D-67 dit que le délai pour accepter le rôle de créateur se règle dans chaque deck et chaque label. Elle ne donne pas de maximum, et ne dit pas ce que devient une demande déjà envoyée quand le délai change.

## Decision
Complète D-67.
- Le délai va de 1 jour à un maximum fixé par la configuration, 365 jours par défaut.
- Changer le délai ne change pas la date limite d'une demande déjà envoyée. La demande suivante prend le nouveau délai.

## Considered options
- Pas de maximum — écarté : une demande pourrait bloquer un objet pour toujours pendant une succession.
- Recalculer la date limite des demandes en cours — écarté : la personne a reçu une date, la raccourcir lui ferait perdre son tour sans prévenir.

## Consequences
Une variable d'environnement de plus, à documenter dans `.env.example` et `docker-compose.yml`. Pour raccourcir une demande en cours, le créateur l'annule et la renvoie.
