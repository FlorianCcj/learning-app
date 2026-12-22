# ADR 091 — Formats Anki lus et écrits

- Status: proposed
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-91
- Completed or changed by: ADR 092

## Context
Question ouverte Q-4 : Formats `.apkg` à supporter : Anki a fait évoluer le format interne de la collection (versions récentes compressées).

Recommandation donnée avec la question : Cibler les exports des versions récentes d'Anki et vérifier les formats exacts avec des fichiers réels avant le TAD. Je ne connais pas avec certitude les détails des versions de format.

## Decision
Formats Anki (complète D-10, D-25 et D-74, tranche Q-4). Source : le code d'Anki (`rslib/src/import_export/package/meta.rs`, `proto/anki/import_export.proto`), et un essai sur deux fichiers générés avec Anki 26.11, un récent et un « ancien format ». **Lecture** des trois versions du `.apkg` : `collection.anki2` ; `collection.anki21` ; `collection.anki21b` (compressée en zstd, schéma 18). La version est donnée par le fichier `meta`, sinon par la collection présente. Une version inconnue est refusée avec un message. Piège : les fichiers récents contiennent aussi un `collection.anki2` factice, qui demande de mettre Anki à jour ; il ne faut le lire que s'il est seul. Un `.colpkg` (sauvegarde complète) est refusé, en expliquant d'exporter en `.apkg`. **Types de notes** reconnus à leur structure (à trous ou non, nombre de champs et de modèles), jamais à leur nom, qui change avec la langue d'Anki. « Image Occlusion » n'est pas importé, et une carte dont une face est vide une fois les images et les sons retirés non plus ; le rapport les signale. **Outils** : la bibliothèque standard de Python 3.14 a suffi pour l'essai (`zipfile`, `compression.zstd`, `sqlite3`) ; le paquet `anki` n'est pas utilisé par l'app, car il est sous licence AGPL. **Sécurité** : la taille décompressée est limitée par la configuration, la collection est ouverte en lecture seule depuis un fichier temporaire, et le HTML est nettoyé (D-10). **Export** dans l'ancien format (`collection.anki21`, sans compression), plus simple à écrire ; à vérifier en réimportant le fichier dans Anki. Complétée par D-92 (second champ des cartes à trous).
