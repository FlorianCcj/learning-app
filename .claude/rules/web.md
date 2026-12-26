---
paths:
  - "**/web/**"
---

# Site

Avant d'écrire du Next.js, lis `web/AGENTS.md` et le guide utile dans `web/node_modules/next/dist/docs/`.

- **Une seule source** : le site ne parle qu'au contrat de l'API, par les types générés de `web/lib/api` (`make contract`). Jamais à la base ni au stockage.
- **Lire** : pendant le rendu d'une page, `personApi()` (au nom de la personne), ou `serverApi()` pour ce qui ne dépend de personne. Dans le navigateur, `browserApi`. Jamais `personApi` ni `serverApi` dans un fichier `"use client"`.
- **Agir** : une action de la personne passe par `useSend` (formulaire) ou `useAction` (bouton), directement ou par `ConfirmButton` ou `CardEditor` : un double clic n'envoie qu'une fois. L'appel est enveloppé par `attempt` ou `refused`, pour qu'une coupure du réseau soit un refus comme un autre. Une action existe sans, annuler une suppression (`card-list.tsx`).
- **Stockage du navigateur** : ni secret, ni nom, ni adresse, ni contenu de carte. Seulement l'apparence, la langue, un avis déjà vu, et les notes en attente de réseau (D-101).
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
- Rien du serveur dans le navigateur : `grep -rl '^"use client"' web/app web/components web/lib | xargs grep -nE "personApi|serverApi"` ne renvoie rien.
- Aucun fichier qui agit sans garde : `grep -rlE "browserApi\.(POST|PUT|PATCH|DELETE)\(|onSelection\." web/app web/components --include="*.tsx" | xargs grep -LE "useSend|useAction|ConfirmButton|CardEditor"` ne montre que `open-link.tsx`, qui envoie à l'ouverture de la page.
- Aucun appel sans `attempt` ni `refused` : `grep -rnE "(await|return|void|=) browserApi\." web/app web/components --include="*.tsx"` ne montre que les suggestions de `public-tags-field.tsx`.
- Stockage du navigateur : `grep -rlE "localStorage|sessionStorage|indexedDB|document\.cookie" web/app web/components web/lib --include="*.ts" --include="*.tsx"` ne montre que `appearance.ts`, `appearance-picker.tsx`, `language-picker.tsx`, `once-notice.tsx` et `ratings.ts`.
- Après un changement d'en-tête ou de configuration : `make test-stack` passe.
