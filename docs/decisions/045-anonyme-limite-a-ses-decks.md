# ADR 045 — Usage anonyme limité à ses propres decks

- Status: accepted
- Date: 2026-12-17
- Scope: framing
- Number in the code and the docs: D-45
- Completed or changed by: ADR 074, 077, 097, 137, 148, 159

## Decision
Usage anonyme (remplace D-29) : activable par la configuration. Une session anonyme (cookie) n'utilise que ses propres decks : decks et cartes en texte, progression, labels personnels, tous en base ; rien n'est enregistré dans le stockage d'objets. Imports possibles : CSV, TSV, Markdown et Anki `.apkg` en texte seul (images et sons ignorés, signalés dans le rapport) ; le fichier est lu puis supprimé dès la fin de l'import. Pas d'accès au catalogue public ni aux decks des autres, pas de partage, de publication, de droit reçu, de label sur des utilisateurs ni de signalement. À la connexion Google, ce que la session a créé s'ajoute au compte, sans fusion, et le compte en devient créateur ; une autre session anonyme reste à part. Les objets d'une session sont effacés après une durée d'inactivité de la session paramétrable ; un volume maximal par session (cartes) est paramétrable. Valeurs par défaut fixées dans le TAD. Complétée par D-77 (rappels et avertissements). Complétée aussi par D-97 (lecture sans compte par un lien). Complétée par D-137 (même carte révisée des deux côtés).
