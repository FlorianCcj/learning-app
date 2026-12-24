# Format d'import CSV et TSV · Learning App

Comment l'app lit un fichier texte de cartes. Ce qu'elle doit faire est dans [prd.md](../prd.md), section « Import » ; le pourquoi, dans les décisions [D-47](../decisions/047-precisions-imports-medias-export.md), [D-74](../decisions/074-import-en-plusieurs-fois.md) et [D-146](../decisions/146-en-tetes-csv.md).

| Version | Date | Changement |
|---------|------|------------|
| 0.1 | 2026-12-20 | Première rédaction (D-146). |

## 1. Exemple

```
#separator:Semicolon
#html:false
#deck:Capitales d'Europe
#public tags:Géographie, 2nde
#deck labels:à compléter
#tags column:3
Capitale de l'Italie ?;Rome;europe sud
Cite 2 villes de Suisse.;"Berne
Genève";europe
```

Trois couches, de la plus simple à la plus complète : deux colonnes suffisent ; une troisième porte les labels des cartes ; les lignes d'en-tête portent ce qui concerne tout le deck. **Les en-têtes sont facultatifs** : un fichier sans en-tête se lit comme avant (D-47).

Les en-têtes sont ceux d'Anki, pour qu'un même fichier s'importe dans les deux. Deux clés sont propres à Learning App, `public tags` et `deck labels` ; Anki les ignore (essayé le 2026-12-20).

## 2. Lecture du fichier

1. Encodage : UTF-8, avec ou sans BOM, sinon conversion ou refus (D-74).
2. **En-têtes** : les premières lignes qui commencent par `#`, jusqu'à la première qui n'en est pas une. Forme `#clé:valeur`. La clé ignore les majuscules et les espaces autour.
3. **Cartes** : une ligne par carte, avec les guillemets habituels du CSV : un texte qui contient le séparateur, un guillemet ou un retour à la ligne est entre `"`, et un guillemet s'y écrit `""`.
4. Une ligne de carte qui commence par `#` sans guillemets n'est pas une carte, comme dans Anki. Elle figure dans le rapport, pour que rien ne se perde en silence. Pour une question qui commence par `#`, mettre le texte entre guillemets.
5. Une ligne vide est ignorée, sans être signalée.

## 3. Clés

| Clé | Valeur | Effet | Origine |
|-----|--------|-------|---------|
| `separator` | `Comma`, `Semicolon`, `Tab`, ou le caractère | Séparateur proposé. Absent : détecté | Anki |
| `html` | `true` ou `false` (défaut) | `true` : le HTML est nettoyé puis converti, comme pour un deck Anki. `false` : le texte est repris tel quel | Anki |
| `deck` | Texte | Nom proposé pour un nouveau deck. Absent : nom du fichier | Anki |
| `tags` | Mots séparés par des espaces | Labels posés sur toutes les cartes | Anki |
| `tags column` | Numéro, à partir de 1 | Colonne des labels de chaque carte. Absent : la troisième | Anki |
| `public tags` | Textes séparés par des virgules | Étiquettes publiques préparées pour le deck | Learning App |
| `deck labels` | Textes séparés par des virgules | Étiquettes personnelles posées sur le deck | Learning App |

- `public tags` et `deck labels` se séparent par des virgules, car un nom peut contenir une espace (« Sécurité SI »).
- Le recto et le verso sont les deux premières colonnes qui ne servent pas à autre chose.
- `deck column`, `notetype column` et `guid column` : la colonne est mise de côté et signalée comme non reprise. Un fichier CSV remplit donc toujours un seul deck.
- `columns`, `notetype` et toute clé inconnue : ignorées et signalées dans le rapport. Elles ne font jamais échouer l'import.
- Clé répétée : la première compte, les autres sont signalées.

## 4. Qui l'emporte

Ce que la personne choisit à l'écran, puis l'en-tête, puis la détection, puis la valeur par défaut. L'aperçu montre le résultat avant l'import : nom, séparateur, étiquettes et premières cartes.

Une valeur invalide (séparateur inconnu, numéro de colonne absent du fichier) est ignorée et signalée ; la lecture continue avec la règle suivante.

| Destination | Nom du deck | Étiquettes publiques | Étiquettes du deck | Labels des cartes |
|-------------|-------------|----------------------|--------------------|-------------------|
| Nouveau deck | Proposé, modifiable | Préparées | Posées | Posés |
| Deck existant | Non repris | Non reprises | Non reprises | Posés |

Dans un deck existant, l'import n'ajoute que des cartes (D-74) ; le rapport dit ce qui n'a pas été repris.

## 5. Un en-tête ne donne aucun droit

- **Jamais de publication.** Le deck importé est privé. Les étiquettes publiques préparées ne sont vues que de ceux qui ont la gestion du deck ; l'écran de publication les propose, et on peut les changer.
- **Jamais de partage.** `tags`, `deck labels` et la colonne des labels ne désignent que mes étiquettes personnelles. Si un de mes dossiers partagés porte le même nom, rien n'y est rangé : l'app crée ou réutilise une étiquette personnelle et le signale. Sinon, un fichier reçu pourrait ouvrir un deck à d'autres personnes.
- Deux étiquettes publiques qui ne diffèrent que par les majuscules, les accents ou les espaces en trop n'en font qu'une (D-111). Au-delà des limites `PUBLIC_TAGS_MAX` et `PUBLIC_TAG_MAX_CHARS`, elles ne sont pas reprises et le rapport le dit.
- Une valeur d'en-tête est un texte saisi par un inconnu : mêmes limites de longueur et même affichage sans risque que si elle était tapée à l'écran.

Sans compte, tout marche de la même façon ; les étiquettes publiques préparées attendent, puisqu'on ne publie pas sans compte.

## 6. Motifs du rapport

L'API rend un code, que le site traduit (D-86).

| Code | Quand |
|------|-------|
| `header_unknown` | Clé inconnue, `columns` ou `notetype` |
| `header_invalid` | Valeur invalide, ou clé répétée |
| `header_not_applied` | En-tête de deck, dans un import vers un deck existant |
| `column_not_imported` | Colonne de deck, de type ou d'identifiant |
| `comment_line` | Ligne de carte qui commence par `#` sans guillemets |
| `label_is_shared` | Un dossier partagé porte ce nom : étiquette personnelle utilisée à la place |
| `public_tag_limit` | Étiquette publique trop longue ou en trop |

## 7. Où cela va dans le code

- `domain/imports` lit les en-têtes et les cartes : code pur, sans base. Il rend des cartes, les réglages du deck et des motifs.
- Le brouillon (`import_drafts`) garde aussi les réglages du deck, pour l'aperçu.
- Les étiquettes publiques préparées vont dans `public_tags`, comme celles d'un deck public. Le catalogue ne lit que les decks publics : un test vérifie qu'une étiquette préparée ne sort pas de l'API pour qui n'a pas la gestion du deck, y compris dans les étiquettes proposées à la saisie.

Le fichier d'exemple à télécharger reprend celui de la section 1.
