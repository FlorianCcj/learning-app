# ADR 072 — Retour en privé d'un deck public

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-72

## Decision
Retour en privé d'un deck public (complète D-46, même logique que D-56) : deux choix. **Différé** : le deck sort tout de suite du catalogue, et ceux qui l'avaient ajouté à leurs révisions gardent l'accès pendant un délai fixé par la configuration, pour le copier. **Immédiat** : ils perdent l'accès tout de suite. Dans les deux cas, ils sont prévenus dans l'app et leur progression est gardée (D-68) ; les copies restent. Ceux qui ont un droit par ailleurs le gardent.
