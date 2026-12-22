# ADR 153 — Filtres du suivi de classe : dernière révision et dossier

- Status: accepted
- Date: 2026-12-22
- Scope: story s31-tracking-filters
- Number in the code and the docs: D-153

## Context
D-108 donne la liste des filtres du suivi, dont « date de la dernière révision » et « deck ou dossier ». Elle ne dit ni dans quel sens filtrer la date, ni ce que montre un filtre par dossier utilisé seul. Le filtre par deck déjà livré, utilisé seul, ne change ni les lignes ni le total.

## Decision
Complète D-108.
- **Date** : « pas révisé depuis 7, 14 ou 30 jours ». Un élève qui n'a jamais révisé en fait partie.
- **Deck ou dossier** : choisir l'un ou l'autre limite tout le suivi à ses decks : les lignes, la progression d'ensemble, la date de dernière révision et les autres filtres. On choisit un deck ou un dossier, pas les deux.

## Considered options
- « A révisé depuis N jours » — écarté : le suivi sert d'abord à trouver qui a besoin d'aide.
- Une date libre — écarté : trois durées suffisent, et se choisissent plus vite sur un téléphone.
- Laisser le total porter sur tous les decks du groupe — écarté : un total qui ne correspond pas aux lignes affichées trompe l'enseignant.

## Consequences
Le filtre par deck déjà livré change de comportement : les lignes et le total ne comptent plus que ce deck.
