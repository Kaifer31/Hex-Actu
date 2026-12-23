# Routine @hex_actu

**Routine quotidienne à l'essai du 23 au 30/12/2026** (demandée par l'utilisateur le 22/12/2026) : « à 9 heures, tu me fais choisir les sujets. À 10 heures, tu me les fais valider les trois d'un coup. Et après, tu publies aux heures que tu as données », « à 18 heures le reel », « on commence la routine dès demain ». **À partir du 24/12/2026 : deux Reels et un carrousel par jour** (accord de l'utilisateur le 23/12/2026 : « Ouais, on fait ça », car seuls les Reels touchent du monde), au lieu d'un Reel et deux carrousels. Tout se passe dans un seul fil du projet.

## La journée (heure de Paris)

- **7 h** : lire l'existant (étape 2 plus bas), chercher les actus de moins de 24 h (48 h au plus), vérifier chaque source, noter sur 25, écrire `proposals/`. Commencer les recherches des sujets les mieux notés.
- **9 h, choix** : un message avec **10 sujets numérotés, du plus frais au plus ancien** : titre, score sur 25, date, Reel ou carrousel, une phrase, source. Finir par un conseil : deux Reels, un carrousel. Si le Reel de 12 h 30 a été choisi la veille, le rappeler et ne pas reposer la question. L'utilisateur tient à ce format ; pas de carte à trois options. Un sujet sous 19/25 est signalé. Moins de 10 sujets valables : en envoyer moins et le dire. Sans réponse à 9 h 20 : préparer les sujets conseillés, sans rien publier.
- **9 h à 10 h, construction** : skill `carrousel-hexa` pour les carrousels ; voix ElevenLabs « Lucas - 1 » et étiquette IA pour le Reel.
- **Voix des Reels** : l'utilisateur fait lui-même les MP3 sur le site ElevenLabs. Lui donner les textes le plus tôt possible, les deux d'un coup.
- **10 h, validation** : les trois posts dans un seul message (aperçu vidéo, couverture, légende). Un « valider » vaut pour les posts montrés dans ce message, sauf ceux qu'il corrige ; un post corrigé est remontré. Un Reel ne part qu'après son accord sur la vidéo finale elle-même.
- **12 h 30** Reel 1, **18 h** Reel 2, **21 h 30** carrousel, seulement après « valider » et avec le verrou de faits ouvert. Un post en retard ne décale pas les autres : il attend un créneau libre à 3 h d'écart, ou le lendemain. Si le Reel de 12 h 30 n'est pas validé à 12 h et que le carrousel l'est, le carrousel prend 12 h 30 et le Reel 21 h 30. Pas assez de bons sujets : moins de posts, jamais un Reel bâclé pour remplir un créneau.
- **21 h 45, bilan** : posts en ligne, chiffres à 24 h, corrections du jour transformées en règles dans `lessons.md`, et trois lignes à l'utilisateur (ce qui a marché, ce qui a raté, ce qu'on garde). Proposer dans ce message le sujet et le texte de voix du Reel de 12 h 30 du lendemain. Un seul changement testé par semaine, choisi le lundi.
- **Prédictions** (demande de l'utilisateur, 23/12/2026) : pour chaque Reel, écrire ce qu'il fera à 24 h, dans la feuille « Prédictions » de la base des trouvailles (hors du dépôt).
  1. Avant la publication : vues et likes prévus, avec une fourchette et une raison courte.
  2. Au relevé fait 1 h après : une deuxième ligne, avec les chiffres connus à ce moment.
  3. À 24 h : le vrai résultat sur les deux lignes, et ce qu'on en apprend.

  Une prédiction s'écrit avant de voir le résultat et ne se modifie jamais. Une mauvaise prédiction reste dans la feuille. Les prédictions et les résultats du jour figurent dans le bilan de 21 h 45.
- **30/12** : comparer le Reel médian (vues, temps moyen regardé) et le carrousel médian, voir si les deux Reels du jour se font concurrence, puis demander à l'utilisateur s'il continue et à quel rythme.

Le détail de chaque tâche est dans « À chaque passage ». Quand les deux se contredisent, cette section l'emporte.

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
