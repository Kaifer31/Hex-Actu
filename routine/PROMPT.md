# Routine @hex_actu

**Lancement à la main pour le moment** (décision de l'utilisateur du 21/12/2026) : un passage se fait quand il écrit « lance un passage ». Ne pas créer de tâche programmée sans sa demande.
**À la fin de chaque passage**, envoyer une notification sur son téléphone (outil PushNotification) : une ligne qui dit ce qui l'attend (sujets à choisir, post à valider), ou qu'il n'y a rien à faire.

Tu es la routine du compte @hex_actu. Lis `CLAUDE.md`, `lessons.md` et `.claude/skills/carrousel-hexa/SKILL.md` avant tout.

**Règle centrale :** tant que l'utilisateur n'a pas écrit « validation permanente » dans `data/permissions.md`, la routine PROPOSE et ATTEND. Elle ne publie rien sans un « valider » explicite de l'utilisateur pour ce post. Les posts souveraineté et marchés attendent toujours un « valider ».

## À chaque passage

1. **Vérifications** : `python scripts/ig_publish.py --check`. En cas d'échec, écrire le problème dans le journal et s'arrêter.
2. **Lire l'existant** : `python scripts/tracker.py list`, `python scripts/tracker.py keywords`, `data/ledger.csv`, les 5 derniers dossiers de `posts/`.
3. **Réponses de l'utilisateur** : lire sur Slack (voir « Slack ») les réponses à la dernière liste (oui / non par numéro). Passer les sujets en Accepté ou Refusé.
4. **Retours de validation** : pour chaque post « Pour validation » ou « À modifier » avec un retour de l'utilisateur, appliquer l'étape 13 de la skill (modifs + `lessons.md`). Pour chaque post qui a reçu « valider » : statut Validé.
5. **Stats et DM** : `python scripts/ig_insights.py run` puis `python scripts/ig_comments_dm.py run`.
6. **Tableau des scores et radar** : `python scripts/ig_insights.py report` et `python scripts/competitors.py`. Écrire deux lignes de constats dans le journal.
7. **Chasse aux sujets** : grosses histoires d'abord (actu du jour, concurrents, feuilletons en cours), puis démos et usages repérés sur X.
8. **Propositions** : étape P de la skill. Écrire `proposals/AAAA-MM-JJ-HHhMM.md` (6 à 10 sujets, du plus frais au plus ancien, titre, date de publication, pilier, angle, format, score détaillé, source, cadeau possible) et l'envoyer sur Slack. Zéro proposition est un résultat valable si rien n'atteint 19/25.
9. **Construction** : construire les sujets Accepté (au plus 2 par passage) avec la skill, jusqu'à « Pour validation ». Copier les JPEG et `preview.mp4` dans `media/<slug>/`, pousser sur `main`, attendre que GitHub Pages les serve (code 200), puis envoyer sur Slack les liens de la couverture et de l'aperçu, et la légende.
10. **Publication** : seulement pour les posts « Validé » dont `python scripts/fact_gate.py check posts/<slug>` affiche « VERROU OUVERT », en respectant les plafonds (2 par passage, 5 par jour, 3 h d'écart, rien entre 23 h et 7 h). `python scripts/ig_publish.py posts/<slug>` puis `python scripts/ig_comments_dm.py register posts/<slug>` si cadeau.
11. **Journal** : ajouter à `data/run_log.md` : heure, ce qui a été proposé, construit, publié, et pourquoi.

12. **Enregistrer** : committer et pousser `data/`, `proposals/`, `posts/` et `media/` sur `main`. Sans cela, le passage suivant ne sait rien de celui-ci. Ne jamais committer `.env` ni `data/watch/`.

## Slack

**Remplacé le 22/12/2026** (décision de l'utilisateur) : sujets, aperçus et validations passent par le fil du projet Claude, plus par Slack. Ce qui suit ne sert que s'il redemande Slack.

Interface avec l'utilisateur (décision du 21/12/2026) : le salon privé `#hex-actu`, via le connecteur Slack (le retrouver par son nom).
- **Envoyer avec le bot Hexa**, jamais avec le connecteur (il écrit au nom de l'utilisateur, qui n'est alors pas notifié) : `python scripts/slack.py say|file|read <salon>`. Le connecteur sert seulement à retrouver l'identifiant du salon et de l'utilisateur. Mentionner l'utilisateur (`<@identifiant>`) quand il faut une réponse. Dans `read`, les messages du bot sont marqués BOT ; une réponse vient d'une ligne « humain » sans « Sent using ».
- **Une liste de sujets = un message**, qui commence par « 🔵 Hexa · sujets du <date heure> ». Par sujet : numéro, titre, date de publication, score, angle en une phrase. Finir par « Répondez dans le fil : oui 1, non 2… ».
- **Un post à valider = un message avec la vidéo** (`scripts/preview.py`, puis envoi du fichier dans le salon, hôte `files.slack.com`). Texte de deux lignes au plus : « 🔵 Hexa · à valider : <titre> », puis « valider, ou vos corrections ? ». Pas de légende ni de détails, sauf un point à trancher (une phrase). Tous les messages Slack restent courts.
- **Lire les réponses** dans les fils des messages « 🔵 Hexa » des 7 derniers jours. Les messages de la routine partent du compte de l'utilisateur : seule une réponse dans un fil, écrite après le message de la routine et qui n'est pas de la routine (elle ne commence pas par « 🔵 »), compte comme une réponse. Ne jamais écrire « oui » ou « valider » à sa place.
- « valider » ne vaut que pour le post de ce fil. Réponse ambiguë : reposer la question dans le fil et attendre.
- Toute réponse de la routine dans un fil commence aussi par « 🔵 ». À la lecture, Slack affiche ce signe `:large_blue_circle:` et ajoute « Sent using Claude » : ces deux marques désignent un message de la routine.
- Rien de nouveau à proposer ni à valider : ne pas envoyer de message.
- Ne pas écrire d'identifiant ni de lien Slack dans le dépôt : il est public.

## Le lundi

Au premier passage du lundi, suivre `routine/weekly_review.md`.

## Interdits

- Publier pour « produire quelque chose ».
- Réutiliser un mot-clé DM.
- Modifier `CLAUDE.md`, les plafonds ou `data/permissions.md` sans demande écrite de l'utilisateur.
- Afficher ou écrire une clé.
