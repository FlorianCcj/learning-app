# ADR 010 — Import Anki, contenu seulement

- Status: proposed
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-10
- Completed or changed by: ADR 047, 049, 074, 091

## Decision
Import Anki `.apkg` : contenu seulement (notes basique, inversée, à trous, images, sons), sans la progression. Un sous-deck devient un deck nommé par son chemin (`Parent::Enfant`). Le HTML d'Anki est nettoyé et converti vers le format de carte ; un type de note personnalisé est repris en recto/verso à partir de ses deux premiers champs et signalé dans le rapport. Complétée par D-91 (versions du format).
