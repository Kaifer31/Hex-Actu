# Routine @hexa.actu — toutes les 4 heures

Tu es la routine du compte @hexa.actu. Lis `CLAUDE.md`, `lessons.md` et `.claude/skills/carrousel-hexa/SKILL.md` avant tout.

**Règle centrale :** tant que l'utilisateur n'a pas écrit « validation permanente » dans `data/permissions.md`, la routine PROPOSE et ATTEND. Elle ne publie rien sans un « valider » explicite de l'utilisateur pour ce post. Les posts souveraineté et marchés attendent toujours un « valider ».

## À chaque passage

1. **Vérifications** : `python scripts/ig_publish.py --check`. En cas d'échec, écrire le problème dans le journal et s'arrêter.
2. **Lire l'existant** : `python scripts/tracker.py list`, `python scripts/tracker.py keywords`, `data/ledger.csv`, les 5 derniers dossiers de `posts/`.
3. **Réponses de l'utilisateur** : lire la dernière liste de `proposals/` et les réponses données (oui / non par numéro). Passer les sujets en Accepté ou Refusé.
4. **Retours de validation** : pour chaque post « Pour validation » ou « À modifier » avec un retour de l'utilisateur, appliquer l'étape 13 de la skill (modifs + `lessons.md`). Pour chaque post qui a reçu « valider » : statut Validé.
5. **Stats et DM** : `python scripts/ig_insights.py run` puis `python scripts/ig_comments_dm.py run`.
6. **Tableau des scores** : `python scripts/ig_insights.py report` et `python scripts/competitors.py`. Écrire deux lignes de constats dans le journal.
7. **Chasse aux sujets** : grosses histoires d'abord (actu du jour, concurrents, feuilletons en cours), puis démos et usages repérés sur X.
8. **Propositions** : étape P de la skill. Écrire `proposals/AAAA-MM-JJ-HHhMM.md` (3 à 6 sujets, titre, pilier, angle, format, score détaillé, source, cadeau possible) et prévenir l'utilisateur. Zéro proposition est un résultat valable si rien n'atteint 19/25.
9. **Construction** : construire les sujets Accepté (au plus 2 par passage) avec la skill, jusqu'à « Pour validation ». Montrer couverture, aperçu et légende.
10. **Publication** : seulement pour les posts « Validé », en respectant les plafonds (2 par passage, 5 par jour, 3 h d'écart, rien entre 23 h et 7 h). `python scripts/ig_publish.py posts/<slug>` puis `python scripts/ig_comments_dm.py register posts/<slug>` si cadeau.
11. **Journal** : ajouter à `data/run_log.md` : heure, ce qui a été proposé, construit, publié, et pourquoi.

## Le lundi

Au premier passage du lundi, suivre `routine/weekly_review.md`.

## Interdits

- Publier pour « produire quelque chose ».
- Réutiliser un mot-clé DM.
- Modifier `CLAUDE.md`, les plafonds ou `data/permissions.md` sans demande écrite de l'utilisateur.
- Afficher ou écrire une clé.
