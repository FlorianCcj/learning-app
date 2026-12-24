# ADR 064 — Invitations en attente

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-64
- Completed or changed by: ADR 163

## Context
Question ouverte Q-18 : Droit en attente (D-62) : qui voit l'adresse saisie, et combien de temps la garde-t-on ?

Recommandation donnée avec la question : Seule la personne qui l'a saisie la voit ; les autres voient « invitation en attente ». L'adresse reste affichée telle quelle jusqu'à ce que la personne ouvre l'objet, puis le pseudonyme la remplace : sinon, l'affichage immédiat du pseudonyme révélerait que le compte existe. Le droit en attente et l'adresse sont effacés après un délai paramétrable (RGPD).

## Decision
Invitations en attente (complète D-62, tranche Q-18) : un partage fait par e-mail reste affiché avec l'adresse saisie jusqu'à ce que la personne ouvre l'objet ; son pseudonyme la remplace ensuite. Seule la personne qui a saisi l'adresse la voit ; les autres voient « invitation en attente ». Une invitation faite à une adresse sans compte a une date de péremption, dont le délai est fixé par la configuration (valeur par défaut dans le TAD) : passé cette date, le droit en attente et l'adresse sont effacés.
