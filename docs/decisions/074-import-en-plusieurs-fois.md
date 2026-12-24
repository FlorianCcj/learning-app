# ADR 074 — Import dans un nouveau deck ou un deck existant

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-74
- Completed or changed by: ADR 076, 091, 142, 146

## Decision
Import (complète D-09, D-10, D-45 et D-47) : **destination** au choix, un nouveau deck ou un deck existant sur lequel on a au moins l'édition. On peut donc importer un contenu en plusieurs fois, par exemple en découpant un fichier trop gros. Importer dans un deck existant ajoute des cartes, dont l'importateur est le créateur ; il ne modifie ni ne supprime aucune carte déjà là, et ne touche à aucune progression. Pour un fichier Anki à plusieurs sous-decks, la destination se choisit sous-deck par sous-deck. Le nom d'un nouveau deck est proposé et modifiable avant l'import. **Aperçu** avant l'import, pour tous les formats : premières cartes et éléments invalides. **Encodage** : un fichier CSV, TSV ou Markdown qui n'est pas en UTF-8 est détecté, converti si l'encodage est reconnu, et l'aperçu est à vérifier ; sinon il est refusé, avec la marche à suivre. **Refus** : le message donne la limite réelle en Mo, lue dans la configuration, et propose d'importer en plusieurs fois. Fichiers d'exemple CSV et Markdown à télécharger. Un gros import continue en arrière-plan, avec sa progression ; une notification annonce la fin. Le rapport permet d'ouvrir chaque deck, de télécharger la liste des éléments non repris et d'importer un autre fichier dans le même deck. Complétée par D-76 (doublons). Modifiée par D-142 (import immédiat, sans notification).
