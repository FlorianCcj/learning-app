# ADR 087 — Langue par défaut : celle du navigateur

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-87

## Context
Question ouverte Q-21 : Comment savoir si la personne est en France (D-86) ?

Recommandation donnée avec la question : Se fier à la langue du navigateur, sans localiser par l'adresse IP : français si elle est en français, anglais sinon. Cela évite de traiter une donnée de localisation (RGPD) et un service externe, et sert mieux un francophone en Belgique ou un Français en voyage. Différence avec la demande : une personne en France avec un navigateur en allemand verra l'anglais.

## Decision
Langue par défaut (complète D-86, tranche Q-21) : elle suit la langue du navigateur, français si elle est en français (quelle que soit la région), anglais sinon. L'app ne localise personne, ni par l'adresse IP ni autrement. Conséquence acceptée : une personne en France dont le navigateur est dans une autre langue voit l'anglais.
