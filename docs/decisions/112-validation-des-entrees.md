# ADR 112 — Validation des entrées au choix

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-112
- Completed or changed by: ADR 121

## Decision
Validation des entrées au choix (modifie D-95) : en créant un lien ou un code d'invitation, on choisit si les entrées demandent une validation. Avec validation, un propriétaire ou un modérateur accepte les demandes, une par une ou en bloc. Sans validation, la personne entre tout de suite. Le réglage vaut pour ce lien et se change ensuite ; il n'a pas d'effet sur les personnes déjà entrées. « Avec validation » est proposé par défaut. Cette validation ne concerne que les liens ; une personne invitée par son pseudonyme ou son adresse accepte elle-même (D-116).
