# ADR 129 — Travaux en arrière-plan dans un second conteneur

- Status: superseded by ADR 142
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-129

## Decision
Travaux en arrière-plan et échéances : un second conteneur, avec la même image que l'API, qui lit une table de la base. Pas de file de messages. Une échéance dépassée compte tout de suite, même si elle n'est pas encore traitée.
