# ADR 144 — Connexion à Turso

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-144

## Decision
Connexion à Turso (précise D-141) : notre code relie directement SQLAlchemy au pilote officiel de Turso (`libsql`), sans le connecteur `sqlalchemy-libsql`, abandonné et non installable avec Python 3.14. Cela tient dans `store/engine.py`. Essayé le 2026-12-20 sur le serveur de Turso, avec deux pièges trouvés et couverts par un test : une migration pouvait effacer les lignes liées à une table modifiée ; deux écritures simultanées dans le même processus se bloquaient 5 secondes, puis échouaient.
