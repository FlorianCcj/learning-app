# ADR 031 — Révision sans limite de cartes par deck

- Status: superseded by ADR 041
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-31

## Decision
Révision espacée (remplace D-02) : la progression est stockée par couple (utilisateur, carte à réviser) ; par carte, on peut suspendre ou remettre à zéro. Une carte « dans les deux sens » ou « à trous » donne plusieurs cartes à réviser, chacune avec sa progression. Plus de limites de nouvelles cartes ni de révisions par jour : on ne savait pas à qui elles s'appliqueraient sur un deck partagé. Complétée par D-26 (remise à zéro après modification).
