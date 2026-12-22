# ADR 150 — Chaque erreur montre son code

- Status: proposed
- Date: 2026-12-21
- Scope: framing
- Number in the code and the docs: D-150

## Decision
Code des erreurs (complète D-86) : chaque erreur affichée est suivie de son code, pour savoir d'où elle vient et la déboguer : « Ce fichier n'est pas un deck Anki lisible. (code : anki_unreadable) ». Un code que le site ne connaît pas est montré tel que l'API l'a envoyé ; une réponse sans code montre son statut HTTP (`http_502`) ; une coupure du réseau, `network`.
