# ADR 089 — Âge minimum pour créer un compte

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-89
- Completed or changed by: ADR 090, 097

## Context
Question ouverte Q-23 : Des élèves mineurs utiliseront l'app : quelles obligations ? En France, à ma connaissance, une personne de moins de 15 ans ne consent pas seule au traitement de ses données.

Recommandation donnée avec la question : À vérifier avant la mise en production. Par prudence, réserver l'inscription aux 15 ans et plus en première version, à confirmer avec une source officielle.

## Decision
Âge minimum (complète D-63, tranche Q-23) : il faut avoir 15 ans ou plus pour créer un compte. À la première connexion, la personne le déclare ; l'app ne demande ni date de naissance ni justificatif, et garde seulement la date de cette déclaration. Sans elle, aucun compte n'est créé et rien n'est gardé de Google. L'âge est fixé par la configuration (15 par défaut), car il varie selon les pays : le RGPD (article 8) laisse chaque État choisir entre 13 et 16 ans. En France, l'article 45 de la loi Informatique et Libertés retient 15 ans ; en dessous, il faut l'accord conjoint de l'enfant et d'un titulaire de l'autorité parentale ([CNIL](https://www.cnil.fr/fr/recommandation-4-rechercher-le-consentement-dun-parent-pour-les-mineurs-de-moins-de-15-ans)). Conséquence : un élève de moins de 15 ans ne peut pas rejoindre le groupe de sa classe. Le recueil de l'accord des parents est hors de la première version. Texte en vigueur à relire avant la mise en production. Complétée par D-90 (référence de la loi affichée). Complétée aussi par D-97 (lecture sans compte).
