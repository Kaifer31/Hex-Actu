---
name: veille-insta
description: Veille de style Instagram pour @hexa.actu, dans un temps donné (« veille 20 min », « veille insta 30 », « fais une veille de 15 minutes »). Lit via l'API officielle les carrousels récents des comptes de référence, repère ceux qui surperforment, en tire des formats, des accroches et des mises en page à tester, met à jour style_watch.md et propose des améliorations du modèle. À utiliser aussi quand l'utilisateur demande de s'inspirer des gros comptes ou de « voir ce qui marche sur Insta ».
---

# Veille Instagram

But : s'améliorer en étudiant ce qui marche chez les gros comptes, dans le temps que l'utilisateur donne.
Priorité de l'utilisateur (21/12/2026) : il n'aime pas encore le **style d'écriture** des posts. Chaque veille doit
d'abord faire progresser l'écriture (titres, phrases des slides, légendes), puis les **catégories** de posts,
puis le **choix des images**, en s'inspirant de ce que font les autres.
On reprend des **formats** (structure, rythme, type d'accroche, composition, nombre de slides, appel à l'action),
jamais les **contenus** des autres : pas de texte recopié, pas d'image reprise, pas de slide refaite à l'identique.
Raison : les garde-fous de CLAUDE.md (contenu original) et Instagram, qui ne recommande plus aux non-abonnés
les comptes qui republient surtout le contenu des autres.

## 0. Budget de temps

L'utilisateur donne N minutes (5 par défaut s'il n'en donne pas). Répartition :
- environ 30 % pour la collecte (`ig_watch.py`) ;
- environ 50 % pour regarder les carrousels retenus et en tirer des leçons ;
- environ 20 % pour écrire `style_watch.md`, les propositions, et répondre.
Noter l'heure de début. À l'échéance, s'arrêter là où on en est et rendre ce qu'on a : mieux vaut 3 leçons solides que 10 survolées.

## 1. Avant de commencer

Lire `style_watch.md` (ne pas noter deux fois la même chose), `lessons.md`, `templates/brand.json`
et la section « Style visuel et titres » de `.claude/skills/carrousel-hexa/SKILL.md`.

## 2. Collecte

```bash
python scripts/ig_watch.py run --minutes <30 % de N> --top 8
```
- Comptes lus : `data/watch_accounts.txt`. Pour un compte ponctuel : `--accounts nom1,nom2`.
- Hashtags (`--hashtags ia,chatgpt`) seulement si l'utilisateur le demande ou si les comptes ne suffisent pas :
  la limite est de 30 hashtags différents par 7 jours pour tout le compte. Dire lesquels ont été utilisés.
- Un compte en erreur (« Invalid user id ») est un compte perso ou un nom faux : le signaler, proposer de le retirer.
- Sortie dans `data/watch/<date>/` (ignoré par Git) : `rapport.md` (classement), `posts.json`, une planche par carrousel retenu.
- Si le script signale des « images bloquées par le réseau », continuer avec les légendes et les chiffres,
  et dire à l'utilisateur quels hôtes autoriser.

## 3. Analyse

Pour chaque carrousel retenu (le classement « × médiane » compare un post aux autres posts du même compte) :
ouvrir sa planche, lire la légende dans `posts.json`, et noter :
- **Accroche de couverture** : la formule (chiffre choc, « X vient de… », question, retournement, délai « 96 h après… »), le nombre de mots, la place du mot fort.
- **Couverture** : type de visuel (photo de personne, capture, objet), position du texte, couleurs, logo.
- **Rythme** : nombre de slides, ce que fait chaque slide (contexte, preuve, chiffre, réaction, conclusion), où est la tension.
- **Preuves** : captures de tweets, graphiques, citations surlignées, vidéos.
- **Fin** : question, appel à commenter, mot-clé contre un cadeau, signature.
- **Écriture des slides** (priorité) : longueur des phrases, mots employés, ton (familier ou neutre, tutoiement ou vouvoiement),
  façon d'introduire un chiffre, une citation ou une réaction, enchaînement d'une slide à l'autre. Relever 3 à 5 tournures
  types (la structure, pas le texte exact) qu'on pourrait réécrire à notre façon.
- **Catégorie du post** : lancement, comparatif, « ce que les gens en font », polémique, explication, chiffres de la semaine…
  Noter les catégories qui surperforment et celles qu'on ne fait pas encore.
- **Images** : vraie photo ou capture, plan serré ou large, personne ou produit, netteté, ce qui arrête le pouce.
- **Légende** : première ligne, longueur, hashtags, appel à l'action.
Chercher ce qui revient dans **plusieurs** carrousels qui surperforment, pas l'effet d'un seul post.
Comparer avec ce que fait déjà @hexa.actu (`templates/`, exemples) : ne garder que ce qui est nouveau pour nous.

## 4. Écrire

Ajouter en tête de `style_watch.md` une section datée :
```
## Veille du JJ/MM/AAAA (N min, comptes : …)
Ce qui marche : 3 à 6 constats, chacun avec 1 ou 2 liens (permalink) en exemple.
Écriture : les tournures à adopter, réécrites dans notre ton (français simple, actu pro, vouvoiement dans les appels à l'action).
Catégories : celles qui marchent, celles qu'on pourrait lancer.
À tester chez nous : 2 à 4 idées concrètes, chacune reliée à un modèle de slide ou à une règle de la skill carrousel-hexa.
Images IA à générer : (voir étape 5), ou « aucune ».
```

## 5. Images générées par IA

Si une idée demande une image qu'on n'a pas en vraie photo (illustration, décor, objet, schéma visuel),
ne pas la générer seul : la lister dans « Images IA à générer » (à quoi elle sert, description, format 1080 × 1350 ou 4:5)
et demander à l'utilisateur. Règles de CLAUDE.md à rappeler : aucun visage (réel ou fictif), pas de texte ni de chiffre
dans l'image, et publication avec `is_ai_generated=true`.

## 6. Proposer, sans appliquer

Proposer les changements de modèle (`templates/`) ou de règles (skill `carrousel-hexa`) qui découlent de la veille,
avec un aperçu rendu si c'est visuel (`render.py` sur une copie). Ne les appliquer qu'après l'accord de l'utilisateur,
puis noter la décision dans `lessons.md` si c'est une correction de sa part.

## 7. Répondre

Dans le temps imparti : les 3 leçons les plus utiles, les idées à tester, les images IA éventuelles à valider,
les comptes en erreur, et le temps réellement passé.
