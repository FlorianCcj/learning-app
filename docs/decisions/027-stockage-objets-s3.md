# ADR 027 — Stockage d'objets par l'API S3

- Status: accepted
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-27
- Completed or changed by: ADR 125

## Decision
Stockage d'objets : le code parle l'API S3, le fournisseur est choisi par la configuration (point d'accès, bucket, région, clés hors dépôt). En local et en CI : Garage dans Docker (S3, AGPLv3, projet européen), MinIO Community Edition n'étant plus maintenu (mode maintenance fin 2025, archivé en 2026 selon les sources trouvées). En production, recommandation : Scaleway Object Storage (entreprise et centres de données européens, RGPD), sous réserve de Q-5. Repli gratuit : Cloudflare R2 (10 Go gratuits, bucket en juridiction `eu`) ou Backblaze B2 (10 Go gratuits, région Amsterdam), deux entreprises américaines soumises au CLOUD Act. Complétée par D-125 (reporté après la première version).
