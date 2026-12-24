# ADR 152 — Refus de démarrer en ligne

- Status: proposed
- Date: 2026-12-21
- Scope: framing
- Number in the code and the docs: D-152

## Decision
Refus de démarrer en ligne (précise D-85 et D-134) : en production, l'app refuse de démarrer sans `CLIENT_IP_HEADER`, sinon les limites d'écriture compteraient tous les visiteurs comme une seule adresse ; une écriture qui arrive sans cet en-tête est comptée avec les autres qui n'en ont pas. Le mode développement, qui lève ces refus et permet le mock Google, est refusé sur Vercel (`VERCEL` présent) ou avec une `PUBLIC_URL` qui n'est pas sur la machine (`localhost`, `127.0.0.1`, `::1`, `*.localhost`, `*.test`).
