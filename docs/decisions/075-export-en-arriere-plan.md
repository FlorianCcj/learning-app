# ADR 075 — Export de ses données en arrière-plan

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-75
- Completed or changed by: ADR 125, 142

## Decision
Export de ses données (complète D-25 et D-47) : préparé en arrière-plan, avec une notification quand le fichier est prêt. Le lien de téléchargement n'est utilisable que par son propriétaire connecté, et le fichier est effacé après un délai fixé par la configuration. L'écran dit ce qui n'est pas inclus : les decks qu'on peut seulement lire ou modifier, et les étiquettes des autres. Complétée par D-125 (où est gardé le fichier). Modifiée par D-142 (export immédiat).
