# ADR 085 — Authentification désactivée, hors production seulement

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-85
- Completed or changed by: ADR 152, 159

## Context
Question ouverte Q-10 : Désactiver l'authentification : qui est alors l'utilisateur, et est-ce permis en production ?

Recommandation donnée avec la question : Proposée et non retenue en l'état : un seul utilisateur de test, hors production seulement. À reprendre.

## Decision
Authentification désactivée (tranche Q-10) : un seul utilisateur de test, prédéfini, est alors connecté d'office. L'app refuse de démarrer en production si l'authentification est désactivée ou si le mock Google est actif, avec un message qui dit pourquoi. L'environnement est déclaré par une variable ; en son absence, l'app se considère en production.
