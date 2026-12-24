---
name: backlog
description: Gérer le backlog dans GitHub Issues avec gh. Utiliser quand l'utilisateur dit « crée une issue », « ajoute au backlog », « envoie les stories sur GitHub », ou quand un bug ou une correction apparaît pendant le travail.
---

# backlog · un sujet, une issue

`docs/stories.md` fait foi pour les stories ; une issue peut en être le reflet. Un bug ne va jamais dans `docs/stories.md` : son issue fait foi, et `/ztp-flow ticket:<n°>` la traite.

## 1. Préparer

- `gh auth status` doit être connecté. Sinon, dis-le et arrête-toi.
- `gh repo view --json visibility` : si le dépôt est public, l'issue l'est aussi. Pas de donnée personnelle, et **jamais le détail d'une faille de sécurité** : signale-la à l'utilisateur, sans créer d'issue.
- Cherche les doublons : `gh issue list --state all --search "<mots-clés>"`.

## 2. Montrer, puis attendre l'accord

Montre titre, label et corps de chaque issue. Rien n'est créé sans accord, et l'accord ne vaut que pour la liste montrée.

| Label | Usage |
|---|---|
| `lot` | Une story : une chose que l'utilisateur fait de bout en bout (le label garde son ancien nom) |
| `bug` | Un comportement incorrect, avec les étapes pour le reproduire |
| `enhancement` | Une idée ou une demande, pas encore décidée |
| `relecture` | Un constat de relecture à corriger |

N'en invente pas d'autres. `gh label list` montre ceux qui existent ; s'il en manque un, ajoute `gh label create <nom>` à ce que tu montres.

- **Titre d'une story** : « <id> · <titre avec un verbe> ». **Les autres** : le problème, factuel, pas la solution.
- **Corps d'une story** : le parcours, puis les critères d'acceptation en cases `- [ ]`, avec leur numéro s'ils en ont un.
- **Corps d'un bug** : ce qui est observé, ce qui était attendu, comment le reproduire, sur quelle version.
- **Liens** : `Bloqué par #3`, `Découvert pendant #5`.

## 3. Créer

- `gh issue create`, puis donne le numéro et le lien de chaque issue.
- Pour une story, reporte le numéro dans `docs/stories.md`.

## Règles

1. La PR qui traite une issue contient `Closes #N`. GitHub ne ferme l'issue tout seul que si la PR vise la branche par défaut ; sinon, propose de la fermer après la fusion, avec le lien de la PR.
2. Ne ferme jamais une issue sans preuve (PR fusionnée) ou demande explicite.
