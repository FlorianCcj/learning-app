# Design System — Learning App

## Direction
Trois styles au choix de la personne, chacun en clair et en sombre : **Fiche** (par défaut), **Cahier** et **Jeu** (D-48).
Showcases : la page `/design` (`pnpm --dir web dev`, développement seulement) montre les composants dans les six thèmes. Références d'origine : `docs/design-options.html` (styles) et `docs/storyboards.html` (écrans, cas par cas). En cas d'écart, le code l'emporte.

## Tokens
- Colors (light / dark) : `--ui-*`, six blocs. Utilitaires `bg-surface`, `text-muted`, `border-border`, `text-danger`, `bg-grade-good`…
- Typography : `--ui-font-head`, `--ui-font-body`, `--ui-font-mono`. Utilitaires `font-head`, `font-sans`, `font-mono`.
- Spacing / radius : échelle de Tailwind ; `rounded-field`, `rounded-btn`, `rounded-card`, `rounded-avatar`.

Defined in : `web/app/themes.css`, exposés dans `web/app/globals.css`. Une nouvelle couleur va dans les six blocs, une forme dans les trois blocs de style ; `web/app/themes.test.ts` vérifie les contrastes et les oublis.

## Available components

Tous dans le code, `web/components/ui/`.

| Component | Source | Usage |
|---|---|---|
| `Button`, `ButtonLink`, `ButtonDownload` | `button.tsx` | Action, lien qui a l'air d'un bouton, téléchargement |
| `ConfirmButton` | `confirm.tsx` | Action à confirmer ; dangereuse par défaut |
| `TextField`, `TextAreaField`, `SelectField`, `FileField`, `CheckboxField`, `ChoiceField` | `field.tsx` | Champs, avec libellé, aide et erreur |
| `Card` | `card.tsx` | Bloc ; `paper` pour le papier du style |
| `Dialog` | `dialog.tsx` | Fenêtre par-dessus la page |
| `Menu` | `menu.tsx` | Actions secondaires |
| `Message` | `message.tsx` | `note`, `warning` ou `error` |
| `Badge`, `Tags` | `badge.tsx`, `tags.tsx` | État, étiquettes |
| `Icon` | `icon.tsx` | Jeu d'icônes de l'app (D-105) |
| `Markdown` | `markdown.tsx` | Contenu d'une carte, sans HTML exécuté |

## Layout and page templates
- Layout : `web/app/layout.tsx`, `web/components/main-nav.tsx` (navigation), `web/components/screen.tsx` (`Screen` : titre, retour, contenu).
- Il n'y a pas de gabarit de page à part : un écran part de `Screen` et de l'écran existant le plus proche dans `web/app/`.

## Themes and form factors
Six thèmes (trois styles, clair et sombre), sur ordinateur et sur téléphone de 375 px sans défilement horizontal (CA-99). Le mode sombre se cible avec `dark:`, qui suit `data-theme` sur `<html>`.

## UI patterns
- Forms : composants de `field.tsx`, jamais un contrôle refait à la main.
- Errors : `useErrorText()`, qui affiche toujours le code (D-150).
- Texts : `web/messages/fr.json` et `en.json`, rien en dur (D-86).
- Danger : bouton en contour avec une icône (D-105).

## Do / Don't
- ✅ Une cible tactile de 44 px au moins (D-83).
- ✅ À l'écran : Étiquette, Dossier ou Groupe (D-69).
- ❌ Une couleur, une police ou un rayon en dur.
- ❌ Le mot « label » à l'écran.
