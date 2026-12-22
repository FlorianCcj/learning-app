# ADR 020 — Règles d'accès et modération des labels

- Status: superseded by ADR 037
- Date: 2026-12-16
- Scope: framing
- Number in the code and the docs: D-20

## Decision
Règles d'accès et modération des labels (remplace D-16) : une règle dit « sujets (label d'utilisateur ou groupe) ont le droit R (lecture, édition ou gestion, jamais propriétaire) sur les objets portant le label L ». Évaluées à chaque calcul de droit, donc dynamiques. Droit effectif = le plus haut des droits directs, de groupe, de règles et de la lecture publique. Chaque règle est plafonnée, objet par objet, au droit actuel de son auteur sur l'objet, calculé sans les règles de labels pour éviter les cycles. Droits sur un label : modération < propriétaire. La modération permet de poser le label sur des utilisateurs et de le leur retirer, et de donner la modération à d'autres ; elle ne permet ni de l'utiliser comme sujet d'une règle, ni de le poser sur un deck ou une carte au titre du label, ni d'agir sur les objets. Les propriétaires du label (ou les administrateurs du groupe propriétaire) ont la modération et sont seuls à l'utiliser comme sujet d'une règle. À ne pas confondre avec les administrateurs de l'instance (D-14), qui modèrent le catalogue public. Complétée par D-21 (créateur du label), D-28 (plus de groupes : les sujets d'une règle sont des labels) et D-32 (créateur de la règle).
