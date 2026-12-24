# ADR 142 — Pas de travail en arrière-plan

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-142

## Decision
Pas de travail en arrière-plan (remplace D-129, modifie D-74, D-75, D-79, D-125 et D-134), car Vercel gratuit ne fait pas tourner de service en continu. **Import** : fait tout de suite, la personne attend quelques secondes. Fichier de 4 Mo au plus sur Vercel ; pour un deck Anki plus gros, le message propose de le réexporter sans « Inclure les médias », que l'app ignore de toute façon (D-49). **Export** : fabriqué et téléchargé tout de suite, jamais gardé. Plus de notification de fin d'import ni d'export. **Échéances** : un passage par jour ; une échéance dépassée compte tout de suite, même avant ce passage.
