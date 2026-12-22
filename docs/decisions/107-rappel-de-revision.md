# ADR 107 — Rappel de révision

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-107

## Context
Question ouverte Q-35 : L'app peut-elle envoyer un rappel sur le téléphone, du genre « 12 cartes à réviser aujourd'hui », même quand elle est fermée ? Sans rappel, on oublie de revenir, et la répétition espacée perd son intérêt.

Recommandation donnée avec la question : Oui, mais après la première version : un rappel par jour au plus, désactivé par défaut, à l'heure choisie.

## Decision
Rappel de révision (tranche Q-35) : une notification du navigateur dit combien de cartes sont à réviser, même quand l'app est fermée. Une par jour au plus, désactivée par défaut, à l'heure choisie. Après la première version (P-5).
