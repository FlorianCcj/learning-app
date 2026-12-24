# ADR 049 — Texte d'abord, et éditeur de carte

- Status: proposed
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-49
- Completed or changed by: ADR 092, 125

## Decision
Texte d'abord, et éditeur de carte (complète D-10, D-25 et D-47) : la première version est en texte seul ; images et sons viennent plus tard (P-3). D'ici là, l'import Anki ignore les images et les sons et les signale dans le rapport, et les exports n'en contiennent pas. L'éditeur permet à la fois la barre d'outils et le Markdown brut, avec un aperçu des deux faces ; dans l'aperçu d'une carte à trous, le trou rempli est mis en évidence. Un trou s'écrit à la main (`{{c1::…}}`) ou se crée en sélectionnant un mot. Changer le type d'une carte existante affiche un message pendant l'édition : la progression repartira de zéro. Après la création d'un deck, l'app ouvre directement la première carte ; le formulaire propose « Ajouter et continuer ». Complétée par D-92 (champ Complément).
