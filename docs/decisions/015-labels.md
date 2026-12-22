# ADR 015 — Labels sur cartes, decks et utilisateurs

- Status: superseded by ADR 028
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-15

## Decision
Labels : un label se pose sur une carte, un deck ou un utilisateur. Il appartient à un utilisateur ou à un groupe (géré alors par les administrateurs du groupe). Les tags de carte deviennent des labels : colonne de labels en CSV/TSV (complète D-09), tags Anki importés comme labels de l'importateur (complète D-10). On révise ou filtre par label. Un utilisateur voit les labels posés sur lui (transparence RGPD) mais ne peut pas les retirer. La suppression d'un compte efface ses labels et ses règles (complète D-11). Complétée par D-18 (plusieurs propriétaires) et D-20 (modération).
