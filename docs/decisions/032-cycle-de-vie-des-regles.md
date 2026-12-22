# ADR 032 — Cycle de vie des règles d'accès

- Status: superseded by ADR 037
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-32

## Decision
Cycle de vie des règles d'accès (complète D-20) : une règle a un créateur (celui qui l'a créée) et des propriétaires, comme un deck (D-21). Le créateur ne la quitte qu'en transmettant ce rôle à un autre utilisateur. Le plafond de D-20 se calcule sur les droits du créateur actuel : quand le créateur change, ce que la règle ouvre peut changer.
