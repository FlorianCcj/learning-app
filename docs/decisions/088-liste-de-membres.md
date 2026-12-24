# ADR 088 — Ajout d'une liste de membres à un groupe

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-88
- Completed or changed by: ADR 095, 114, 116, 163

## Context
Question ouverte Q-22 : Comment ajouter toute une classe à un groupe ? Un par un, par pseudonyme ou e-mail exact (D-68), c'est long pour 28 élèves.

Recommandation donnée avec la question : Permettre de coller une liste de pseudonymes et d'e-mails, avec un aperçu. Un lien d'invitation à expiration, validé par un modérateur, peut venir plus tard.

## Decision
Ajout de plusieurs membres à un groupe (complète D-68, tranche Q-22) : on colle une liste de pseudonymes exacts et d'adresses e-mail exactes, un par ligne ou séparés par des virgules ou des points-virgules. Un aperçu montre, avant l'ajout, les personnes à ajouter, celles qui sont déjà membres, les doublons et les lignes non reconnues (pseudonyme inconnu, adresse mal écrite), que l'on corrige ou ignore. Pour une adresse e-mail, l'aperçu ne dit jamais si un compte existe (D-62). Mêmes droits et mêmes règles que pour un ajout un par un : propriétaires et modérateurs seulement, personne prévenue, invitation avec péremption (D-64). Taille maximale de la liste fixée par la configuration. Un lien d'invitation pourra venir plus tard. Complétée aussi par D-95 (lien ou code). Complétée par D-114 (la liste d'abord). Modifiée par D-116 : la personne invitée doit accepter.
