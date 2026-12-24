# Corrective work — s54-fix-recovery-messages

Source: issues [#73](https://github.com/FlorianCcj/learning-app/issues/73), [#74](https://github.com/FlorianCcj/learning-app/issues/74), [#76](https://github.com/FlorianCcj/learning-app/issues/76), [#77](https://github.com/FlorianCcj/learning-app/issues/77), [#78](https://github.com/FlorianCcj/learning-app/issues/78)
Source revision: création des issues, le 2026-12-23
Retrieved at: 2026-12-24T06:48Z

> Execution brief for defects, not product perimeter and not an intent.
> The tracker remains authoritative. Missing or conflicting requirements need human triage.

## Defect

Les cinq défauts majeurs trouvés en relisant s48 (codes de secours, PR #72). Les écrans marchent, mais laissent croire à la personne que son compte n'existe pas, que ses codes sont gardés, ou qu'un e-mail va arriver.

**Décidé par la personne le 2026-12-24** : les textes ci-dessous, et une première ligne dans la copie des codes. Cette ligne change le design de s48 (« Copie les codes seuls »).

## Acceptance criteria

- [x] AC1 (#73) — Étant connecté avec un mot de passe, quand j'ouvre ou recharge « Créer un compte » ou « Mot de passe oublié », alors un message dit que je suis déjà connecté, avec un lien vers mes codes. Le formulaire reste. Sans compte, rien ne change.
- [x] AC2 (#74) — Quand je donne toute la série, un code incomplet, deux codes ou rien, alors l'erreur est sous « Code de secours », dit d'en donner un seul de 16 lettres et chiffres, et rien n'est envoyé.
- [x] AC3 (#76) — Quand je copie mes codes, alors l'écran dit de les coller tout de suite dans un endroit sûr, et la copie commence par une ligne qui nomme l'app, sans nommer le compte.
- [x] AC4 (#77) — Quand j'ouvre « Mot de passe oublié », alors je lis d'où viennent les codes et que l'app n'envoie pas d'e-mail.
- [x] AC5 (#78) — Quand mon compte est créé mais que la réponse se perd, alors l'écran dit que le compte existe peut-être et propose de me connecter, jamais « Rien n'est enregistré ».

## Complexity

2 : le site seulement. Ni migration, ni nouvel écran, ni droit, ni contrat d'API, ni dépendance.

## Dependencies

s48-recovery-codes, fusionnée.

## Agentic notes

- Un commit par issue, après celui des tests d'acceptation.
- L'issue 76 parle d'un test de navigateur « gelé ». C'est faux : `docs/tests/s48-recovery-codes.md` ne gèle que deux fichiers de l'API.
- **Hors de cette correction** : le tiret typographique et l'espace insécable (#75), l'envoi en cours et l'ancienne erreur (#88), quitter sans avoir rien gardé (#83).
