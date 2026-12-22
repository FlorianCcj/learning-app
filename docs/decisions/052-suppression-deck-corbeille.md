# ADR 052 — Suppression d'un deck par une corbeille

- Status: superseded by ADR 056
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-52

## Decision
Suppression d'un deck (complète D-21 et D-35) : avant de confirmer, l'app propose d'exporter le deck ou de transmettre le rôle de créateur. Le deck passe ensuite par une corbeille, d'une durée fixée par la configuration (valeur par défaut dans le TAD) : plus personne n'y a accès, et son créateur peut le restaurer avec ses cartes, ses droits et la progression de chacun. Passé ce délai, il est effacé. Les personnes qui y avaient accès sont prévenues dans l'app, hors lecture publique.
