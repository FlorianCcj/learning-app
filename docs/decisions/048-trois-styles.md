# ADR 048 — Trois styles d'apparence, en clair et en sombre

- Status: accepted
- Date: 2026-12-18
- Scope: framing
- Number in the code and the docs: D-48
- Completed or changed by: ADR 078, 105

## Decision
Apparence : trois styles au choix de l'utilisateur, Fiche (défaut), Cahier et Jeu, chacun en clair et en sombre (référence visuelle : `docs/design-options.html`, variantes A1 à A3). Mode Système par défaut (suit `prefers-color-scheme`), clair ou sombre forçables. Choix gardés dans le navigateur (`localStorage`), appliqués avant le premier affichage par un script en ligne, sans flash. Couleurs, polices et rayons ne passent que par les tokens CSS. Polices auto-hébergées par `next/font`. Contraste WCAG AA : 4,5:1 pour le texte, 3:1 pour bordures de champs et focus. Complétée par D-78 (aperçu des styles).
