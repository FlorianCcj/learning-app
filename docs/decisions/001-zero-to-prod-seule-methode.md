# ADR 001 — zero-to-prod est la seule méthode du projet

- Status: accepted
- Date: 2026-12-22
- Scope: framing

## Context
Le projet a été construit avec `project-cycle` : intention, TAD, décisions D-xx, 29 lots, revue et sécurité. zero-to-prod a été installé à côté. Deux méthodes imposent deux jeux de documents et des règles qui se contredisent.

## Decision
zero-to-prod est la seule méthode. Les fichiers de `project-cycle` sont gardés dans `assets/archives/`, sans être modifiés. Leur contenu encore utile est repris dans les documents de zero-to-prod, qui deviennent la référence.

Les décisions D-01 à D-152 restent valables, avec leur statut. Leur registre, `assets/archives/docs/DECISIONS.md`, n'est plus modifié. Une nouvelle décision est un fichier de `docs/decisions/` ; si elle remplace une D-xx, elle la nomme.

## Considered options
- Garder les deux méthodes — rejected because les documents et les règles se doublent.
- Des fichiers de liaison qui renvoient aux anciens documents — rejected because la référence serait dans une archive.
- Convertir les 152 décisions en 152 fichiers — rejected because leur texte est cité par numéro dans le code, et la conversion n'apporte rien.
- Convertir les 29 lots en stories — rejected because `/ztp-status` les montrerait comme non livrés, faute de branche et de revue ztp.

## Consequences
- Plus simple : un seul parcours, un seul endroit à tenir à jour.
- À surveiller : « TAD, section N » dans le code désigne `docs/architecture.md`, dont les numéros de section ne changent pas.
- À surveiller : les critères CA-xx sont dans `docs/prd.md` ; le skill `e2e` les y lit, sous le titre « Critères d'acceptation », en dernière section.
