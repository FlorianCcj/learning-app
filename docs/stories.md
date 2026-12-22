# User Stories — Learning App

> One story = one shippable slice, written to be executed by an agent.
> Id format: `s<number>-<short-slug>` — reused in every pipeline file and in the branch name.
> **Next unused number: s30.** Les numéros 1 à 29 sont ceux des lots déjà livrés.

## Déjà livré : lots 1 à 29

Source : `docs/prd.md`. Livrés avant zero-to-prod et fusionnés dans `dev` (PR 20 et 36), **pas encore en production**. Ce ne sont pas des stories : ils n'ont ni branche `feature/<id>`, ni plan, ni revue ztp. `/ztp-status` ne les compte pas. Le détail, avec les critères cochés et les constats, est dans `assets/archives/lots.md`.

| Lots | Ce que la personne peut faire |
|---|---|
| 1 à 10 | Créer ou importer ses decks, les réviser, préparer un examen, se connecter |
| 11 à 19 | Partager des decks, des cartes et des dossiers, déléguer des droits |
| 20 à 23 | Créer un groupe, y inviter, suivre une classe |
| 24 à 29 | Catalogue public, signalements, Anki, export, transmission, suppression de compte |

Un seul critère reste ouvert : installer l'app sur de vrais téléphones (CA-99). Il se vérifie en ligne : voir « Open points » de `docs/deployment.md`.

## À venir

Aucune story pour l'instant. Une nouveauté commence par `/ztp-intent`, puis `/ztp-stories <id>` l'ajoute ici. Un bug reste dans les issues GitHub : `/ztp-flow ticket:<n°>`.

Idées déjà notées, sans décision : « Idées hors lot » de `assets/archives/lots.md` et « Pour plus tard » (P-1 à P-6) de `assets/archives/docs/DECISIONS.md`.
