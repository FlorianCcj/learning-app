# ADR 160 — Mot de passe oublié : codes de secours et questions

- Status: accepted
- Date: 2026-12-22
- Scope: framing
- Number in the code and the docs: D-160

## Context
Avec un mot de passe (D-159), une personne peut l'oublier. L'app n'envoie pas d'e-mail : elle ne peut pas envoyer de lien pour en choisir un autre.

## Decision
- **Codes de secours.** Ils sont donnés à l'inscription, chacun valable une fois. On les revoit dans son compte après avoir retapé son mot de passe. Ils sont chiffrés dans la base. On peut en demander de nouveaux, qui remplacent les anciens.
- **Questions de sécurité**, facultatives, dans les paramètres du compte. Bien répondre lance une demande qui aboutit après 48 heures (réglable). D'ici là, la personne connectée ailleurs est prévenue dans l'app et peut l'annuler. Cette annonce ne peut pas être coupée (complète D-79 et D-117).
- **Changer de mot de passe**, quelle que soit la façon, déconnecte les autres appareils et remplace les codes de secours. Les questions configurées ne servent plus, et l'app propose d'en choisir de nouvelles.
- **Trop d'essais ratés à la connexion** ne bloquent ni les codes de secours, ni une personne déjà connectée.
- **Sans mot de passe, ni code, ni question**, le compte est perdu. L'app le dit à l'inscription.

## Considered options
- Des codes montrés une seule fois — écarté : la personne veut pouvoir les revoir.
- Des questions qui ouvrent le compte tout de suite — écarté : une réponse se devine, et le délai laisse le temps d'annuler.
- Garder les codes et les questions après un changement de mot de passe — écarté : une personne qui connaissait l'ancien a pu les lire ou les choisir, et pourrait revenir.
- Un administrateur qui remet le mot de passe — non retenu : il pourrait entrer dans n'importe quel compte.

## Consequences
Les codes se relisent, donc qui a la base et le secret de l'app peut les lire. Changer ce secret les rend illisibles : l'app le dit et propose de les renouveler. Après chaque changement de mot de passe, il faut ranger les nouveaux codes.

Limite acceptée : une personne qui connaît le mot de passe peut le changer la première. Elle reçoit les nouveaux codes, et le titulaire n'a plus de moyen de revenir.

Le remplacement des codes, leur renouvellement et le retrait des questions ne sont pas dans l'intention : ils viennent de la relecture du découpage, le 2026-12-22.
