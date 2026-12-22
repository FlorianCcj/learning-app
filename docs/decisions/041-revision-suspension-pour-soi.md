# ADR 041 — Révision, suspension et remise à zéro pour soi

- Status: superseded by ADR 050
- Date: 2026-12-17
- Scope: framing
- Number in the code and the docs: D-41

## Decision
Révision (remplace D-31) : la progression est stockée par couple (utilisateur, carte à réviser). Suspendre une carte ou remettre sa progression à zéro ne vaut que pour soi, et pour toutes les cartes à réviser qui en découlent. Une carte « dans les deux sens » ou « à trous » donne plusieurs cartes à réviser. Pas de limite de cartes par jour. On révise un deck, les cartes qui portent un label ou dont le deck le porte, ou d'un coup les decks qu'on a ajoutés à ses révisions ; un deck public ou partagé n'y entre que si on l'ajoute. Complétée par D-26 (remise à zéro après modification).
