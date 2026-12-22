# ADR 076 — Doublons à l'import

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-76

## Context
Question ouverte Q-20 : Que faire d'une carte importée déjà présente dans le deck (D-74) ? Le cas est fréquent quand on importe en plusieurs fois.

Recommandation donnée avec la question : Une carte identique (même type, même contenu) n'est pas importée, et le rapport la signale. L'aperçu donne le nombre de doublons et permet de les importer quand même. Une carte seulement proche (même recto, verso différent) est importée et signalée.

## Decision
Doublons à l'import (complète D-74, tranche Q-20) : une carte identique à une carte du deck (même type, même contenu) n'est pas importée ; l'aperçu et le rapport la signalent, et l'aperçu permet de l'importer quand même. Une carte seulement proche (même recto, verso différent) est importée et signalée.
