# Corrective work — s30-fix-security-findings

Source: issues [#43](https://github.com/FlorianCcj/learning-app/issues/43) à [#56](https://github.com/FlorianCcj/learning-app/issues/56)
Source revision: création des issues, le 2026-12-22
Retrieved at: 2026-12-22T12:21Z

> Execution brief for defects, not product perimeter and not an intent.
> The tracker remains authoritative. Missing or conflicting requirements need human triage.

## Defect

Constats du contrôle de sécurité fait avant la première mise en ligne. Rien n'est en ligne. Le dépôt est public : ce fichier dit ce qui est attendu, pas comment exploiter un défaut.

Le constat 12 (guide de déploiement) est écarté par décision de la personne qui dirige le projet, le 2026-12-22.

## Acceptance criteria

| Fait | Issue | Gravité | Critère |
|---|---|---|---|
| [ ] | [#43](https://github.com/FlorianCcj/learning-app/issues/43) | critique | Transmettre une étiquette ne donne aucun droit sur un objet que l'on ne gère pas |
| [ ] | [#44](https://github.com/FlorianCcj/learning-app/issues/44) | grave | Qui gère un deck ou une carte peut toujours le sortir d'un dossier |
| [ ] | [#45](https://github.com/FlorianCcj/learning-app/issues/45) | grave | Un CSV mal formé se lit en un temps proportionnel à sa taille |
| [ ] | [#46](https://github.com/FlorianCcj/learning-app/issues/46) | grave | Un destinataire trop long est refusé avant tout traitement |
| [ ] | [#47](https://github.com/FlorianCcj/learning-app/issues/47) | grave | Chaque partie d'un paquet Anki est bornée, et un paquet abîmé est refusé avec un code |
| [ ] | [#48](https://github.com/FlorianCcj/learning-app/issues/48) | moyenne | Cesser de partager un dossier supprime aussi ses liens de lecture |
| [ ] | [#49](https://github.com/FlorianCcj/learning-app/issues/49) | moyenne | Créer un lien de lecture demande un compte, API comprise |
| [ ] | [#50](https://github.com/FlorianCcj/learning-app/issues/50) | moyenne | Chaque liste reçue par l'API a une taille maximale |
| [ ] | [#51](https://github.com/FlorianCcj/learning-app/issues/51) | moyenne | Un export reste rapide et compte dans la limite de requêtes |
| [ ] | [#52](https://github.com/FlorianCcj/learning-app/issues/52) | moyenne | Une erreur de base ne montre jamais les valeurs de la requête |
| [ ] | [#53](https://github.com/FlorianCcj/learning-app/issues/53) | moyenne | La CI est obligatoire avant une fusion dans `dev` et `main` (réglage GitHub) |
| [ ] | [#54](https://github.com/FlorianCcj/learning-app/issues/54) | faible | Les créateurs successifs d'un deck ne voient jamais ses signalements |
| [ ] | [#55](https://github.com/FlorianCcj/learning-app/issues/55) | faible | Le mode développement est refusé sur une base en ligne |
| [ ] | [#56](https://github.com/FlorianCcj/learning-app/issues/56) | faible | Des secrets identiques ou un administrateur mal nommé empêchent le démarrage |

## Complexity

5 : quatorze défauts indépendants, dont des droits, une migration et un changement du contrat d'API.

## Dependencies

None

## Agentic notes

- Un commit par issue, sur une seule branche, à la demande de la personne qui dirige le projet.
- #53 est un réglage GitHub : il n'a pas de commit.
- #47 suit #31, #54 suit #37, #55 suit #34.
