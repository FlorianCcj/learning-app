# ADR 132 — CSP stricte à nonce

- Status: accepted
- Date: 2026-12-20
- Scope: framing
- Number in the code and the docs: D-132

## Decision
Protection contre les scripts injectés : CSP stricte à nonce. Contrepartie : les pages ne sont plus calculées à l'avance, `cacheComponents` et `partialPrefetching` sont retirés. Essayée avec succès sur une copie du site.
