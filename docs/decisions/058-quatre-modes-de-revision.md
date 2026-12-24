# ADR 058 — Quatre modes de révision

- Status: accepted
- Date: 2026-12-19
- Scope: framing
- Number in the code and the docs: D-58
- Completed or changed by: ADR 059, 093, 136

## Context
Question ouverte Q-12 : Qu'est-ce qui fait avancer l'intervalle global (D-50) ? Si toute révision demandée ne touche que l'intervalle quotidien, rien ne le fait avancer.

Recommandation donnée avec la question : La première note d'une carte arrivée à échéance met à jour l'intervalle global ; les notes suivantes du même jour et les révisions en avance ne touchent que l'intervalle quotidien.

Question ouverte Q-15 : Quels modes de révision, et lesquels font avancer l'intervalle global ? Demandés : « réviser ce que je ne connais pas encore », « bachoter », « objectif examen », avec l'idée de révisions globales et de révisions ponctuelles.

Recommandation donnée avec la question : Quatre modes. Globaux : **Révision du jour** (cartes à échéance), **Apprendre** (cartes nouvelles, puis cartes fragiles : dernière note « à revoir » ou oubli probable selon FSRS), **Examen** (une date et des decks ou labels : l'app répartit les cartes jusqu'à la date, qui plafonne les intervalles ; ensuite, retour au rythme normal). Ponctuel : **Bachoter** (toutes les cartes choisies, maintenant, en boucle jusqu'à « bien » ou « facile »). Une seule règle, qui trancherait aussi Q-12 : la première note du jour d'une carte nouvelle ou à échéance fait avancer l'intervalle global, toute autre note ne touche que l'intervalle quotidien. Examen dans un lot à part.

## Decision
Quatre modes de révision (complète D-50, tranche Q-12 et Q-15). Trois servent la mémoire à long terme. **Révision du jour** : les cartes à échéance des decks ajoutés à ses révisions. **Apprendre** : les cartes nouvelles, puis les cartes fragiles (dernière note « à revoir », ou oubli probable selon FSRS) ; l'utilisateur choisit la taille de la session. **Examen** : un nom, une date, des decks ou des labels ; l'app répartit les cartes jusqu'à la date, annonce la charge par jour dès la création et ne planifie aucune de ces cartes après la date ; ensuite, elles reprennent leur rythme normal. Un est ponctuel. **Bachoter** : toutes les cartes choisies, à échéance ou non, en boucle jusqu'à « bien » ou « facile » ; réviser une sélection qui présente 0 carte (D-50) revient à bachoter. Règle commune : la première note du jour d'une carte nouvelle ou à échéance fait avancer l'intervalle global, quel que soit le mode ; toute autre note ne touche que l'intervalle quotidien. Les cartes suspendues ne sont proposées dans aucun mode. « Examen » se réalise dans un lot à part ; le seuil d'oubli probable et le calcul de la répartition sont fixés dans le TAD. Complétée aussi par D-93 (cartes nouvelles et retard).
