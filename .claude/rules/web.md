---
paths:
  - "**/web/**"
---

# Site

Avant d'écrire du Next.js, lis `web/AGENTS.md` et le guide utile dans `web/node_modules/next/dist/docs/`.

- **Une seule source** : le site ne parle qu'au contrat de l'API, par les types générés de `web/lib/api` (`make contract`). Jamais à la base ni au stockage.
- **Pas de règle métier ni de droit décidé ici** : cacher un bouton est un confort, le refus vient de l'API.
- **Apparence par les tokens** (D-48) : couleurs, polices et rayons passent par les utilitaires et classes de `web/app/globals.css` (`bg-surface`, `text-muted`, `.btn`, `.card`…). Une nouvelle couleur se définit dans les six blocs de `web/app/themes.css`, une forme dans les trois blocs de style.
- **Composants d'abord** : boutons, champs, cartes, badges et icônes viennent de `web/components/ui`. Un nouveau composant s'ajoute à `web/app/design/page.dev.tsx`.
- **Aucun texte d'interface en dur** : français et anglais (D-86). Ils vont dans `web/messages/`, dans chaque langue.
- **Vocabulaire** : Étiquette, Dossier ou Groupe, jamais « label » (D-69).
- **Erreurs** : une erreur s'affiche avec `useErrorText()` (`web/lib/use-error-text.ts`), qui ajoute son code (D-150) ; jamais `useTranslations("Errors")` directement.
- **Accessible** : utilisable au clavier, avec un lecteur d'écran, et à 320 px de large sans défilement horizontal.
- **En-têtes de sécurité** : ils vivent dans `web/proxy.ts` (CSP) et `web/next.config.ts`. Un script en ligne porte le nonce de la page. On ne les assouplit pas sans décision.

## Comment vérifier

- `make check-web` passe (style, types, tests, build).
- Aucune couleur en dur : `grep -rnE "#[0-9a-fA-F]{3,8}\b|(rgb|hsl|oklch)a?\(" web/app web/components --include="*.tsx"` ne montre que `themeColor` de `layout.tsx`, que le navigateur lit hors CSS.
- Aucun champ ni bouton fait à la main : `grep -rnE "<(button|input|select|textarea)\b" web/app --include="*.tsx"` ne renvoie rien.
- Aucun appel hors du contrat : `grep -rnE "\b(fetch|createClient)\(" web/app web/components web/i18n --include="*.ts" --include="*.tsx"` ne renvoie rien.
- Après un changement d'en-tête ou de configuration : `make test-stack` passe.
