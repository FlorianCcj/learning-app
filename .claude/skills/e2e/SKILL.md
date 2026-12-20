---
name: e2e
description: Vérifie de bout en bout que toutes les fonctionnalités de Learning App marchent encore, sans exception - stack complète, navigateur réel, un test par critère d'acceptation et par cas d'usage. Utiliser quand on demande de tout tester, un test end-to-end ou de non-régression, de vérifier que rien n'est cassé, avant une PR vers main ou une mise en production.
---

# e2e · vérifier que tout fonctionne encore

Argument ($ARGUMENTS) : rien pour tout vérifier ; un numéro (`CA-12`) ou un mot (`partage`) pour une partie.

**La règle** : on ne dit « tout fonctionne » que si `couverture.py` rend le code 0. Un critère sans test, un test sauté ou instable comptent comme un échec, et se disent.

## 1. La liste de référence

Deux sources, lues par le script, jamais recopiées ici :
- les critères numérotés `CA-xx` de `docs/INTENT.md`, sauf ceux marqués « (Plus tard) » ;
- les cas d'usage de `docs/storyboards.html`, sauf « Plus tard » (`SB-<titre>`).

```bash
python3 .claude/skills/e2e/scripts/couverture.py
```

## 2. Démarrer une stack isolée

Jamais sur la production, jamais sur la base de développement. Ne lis pas `.env` : la stack de test utilise `.env.example`.

```bash
API_PORT=18000 WEB_PORT=13000 docker compose -p learning-app-e2e --env-file .env.example up --build --wait
```

- Mock Google activé, aucun appel vers l'extérieur.
- Données de test créées par les tests, avec des personnes fictives (`@lea_m`, `@alice_d`…, adresses en `example.com`).
- À la fin, même en cas d'échec : `docker compose -p learning-app-e2e down -v`. Le `-p` est obligatoire : sans lui, on effacerait les volumes de développement.
- Docker absent ou arrêté : le dire et s'arrêter. Ne pas remplacer par un test partiel présenté comme complet.

## 3. Compléter les tests manquants

Les tests vivent dans `e2e/` (Playwright, TypeScript). Si le dossier n'existe pas encore, proposer de le créer avec le premier lot qui a un écran ; ne pas l'installer sans accord.

```ts
test("une carte suspendue pour soi reste proposée aux autres",
  { tag: ["@CA-06", "@SB-suspendre-une-carte-remettre-sa-progression-a-zero"] }, async ({ browser }) => { /* … */ });
```

- Le test suit le texte du critère, en entier. Un critère à plusieurs phrases a plusieurs vérifications, ou plusieurs tests avec la même étiquette.
- On passe par l'écran comme une personne : `getByRole`, `getByLabel`. L'API sert à préparer les données, et à vérifier ce qu'elle refuse ou ne doit pas renvoyer.
- Deux personnes = deux contextes de navigateur.
- Pas d'attente fixe, pas de `.skip`, `.only` ni `.fixme`. Un test instable se corrige ; il ne se relance pas jusqu'au vert.
- Le temps (échéances, délais, péremptions) se pilote par l'horloge de test de l'API. Si elle n'existe pas, le critère reste « non couvert ».
- Une fonctionnalité pas encore développée reste « non couverte ». Ne pas écrire de test vide.

## 4. Lancer

Supprimer d'abord `e2e/resultats.json` : un ancien rapport fausserait le verdict.

```bash
E2E_BASE_URL=http://localhost:13000 PLAYWRIGHT_JSON_OUTPUT_NAME=resultats.json pnpm --dir e2e exec playwright test --reporter=json,list
```

```bash
python3 .claude/skills/e2e/scripts/couverture.py --resultats e2e/resultats.json --manquants
```

Chaque test tourne sur ordinateur (1280 px) et sur mobile (375 px).

Puis les vérifications qui ne tiennent pas dans un seul critère :

| Sujet | Ce qu'on vérifie |
|---|---|
| Droits | Chaque action × chaque droit (aucun, lecture, édition, gestion, propriété, création), donné directement, par dossier, par groupe ou par le public. Les refus se testent aussi directement sur l'API. |
| Vie privée | Aucune réponse de l'API ne contient l'e-mail ou le nom d'une autre personne, hors des deux exceptions (D-64, D-66) ; rien n'identifie l'auteur d'un signalement (D-73). |
| Sans compte | Tout ce qui demande un compte est refusé par l'API, pas seulement caché à l'écran. |
| Contrat | Chaque route de `/openapi.json` est appelée au moins une fois pendant les tests ; lister celles qui ne le sont pas. |
| Langues et thèmes | Les écrans principaux en français et en anglais, dans les six thèmes, sans débordement. |
| Accessibilité | axe sans violation, et une révision entière au clavier. |
| Persistance | Arrêter puis relancer la stack sans `-v` : decks, cartes et progression sont là. |
| Production | L'app refuse de démarrer sans authentification ou avec le mock (D-85). |
| Journaux | Aucune erreur dans la console du navigateur ni dans les journaux de l'API. |

Lancer aussi les tests unitaires, le lint et le build existants.

## 5. Rendre

1. Le verdict du script, recopié tel quel.
2. Les échecs, du plus grave au moins grave : étiquette, ce qui était attendu, ce qui s'est passé, capture ou trace, comment reproduire.
3. Ce qui n'est pas couvert, et pourquoi : pas développé, pas de test, impossible à tester.
4. Ce qui n'a pas été lancé.

Ne corrige pas l'app pendant la vérification, et n'affaiblis jamais un test pour le faire passer. Si le test contredit la spec, c'est un constat.
