# Projet @hex_actu — consignes pour Claude Code

Compte Instagram de carrousels d'actu IA en français. Objectif : gagner des abonnés grâce aux partages et au commentaire vers DM. Tout est produit par Claude Code. La publication passe par l'API officielle d'Instagram, en mode « Unified Login » (graph.facebook.com, jeton EAA, sans Page Facebook), pas par un outil tiers.

## Ligne éditoriale

Trois piliers :

1. **Actu IA** (le volume) : grosses annonces, lancements, polémiques qui font parler.
2. **Souveraineté numérique** (série signature) : Mistral et les startups françaises, data centers en France, règles européennes, dépendance aux clouds américains. On met des faits côte à côte et on laisse le lecteur conclure. Jamais « la France doit », jamais de drapeau, de vocabulaire militant, ni d'avis sur un parti, un élu ou une élection.
3. **IA et marchés** (ponctuel) : seulement quand une news fait bouger la bourse. Information uniquement, jamais de conseil d'achat ou de vente.

Public : des gens à l'aise avec la tech qui veulent suivre l'IA sans y passer des heures. Français simple, phrases courtes, pas de jargon inutile.

## Deux façons d'alimenter les posts

1. **Mode « sujet donné »** : l'utilisateur écrit `make: <lien, post ou sujet>`. Claude construit le carrousel avec la skill `carrousel-hexa`, sans passer par la proposition. Le sujet est quand même noté sur 25 : si le score est sous le seuil, Claude le dit et propose un meilleur angle, mais construit si l'utilisateur confirme.
2. **Mode « propositions »** : la routine (ou la commande `propose`) cherche les sujets d'actu qui montent, les note sur 25 et écrit une liste dans `proposals/AAAA-MM-JJ-HHhMM.md` : titre, angle, format, score, source. L'utilisateur répond oui ou non par sujet. Seuls les sujets acceptés sont construits.

**Validation obligatoire, dans les deux modes** : quand un post est prêt, Claude montre la couverture, l'aperçu et la légende. L'utilisateur répond « valider » ou donne ses modifications. Claude modifie, note la correction dans `lessons.md`, et ne publie qu'après « valider ». Rien n'est publié sans validation tant que l'utilisateur n'a pas donné la validation permanente par écrit, et jamais sans validation pour les piliers souveraineté et marchés.

Statuts dans le suivi : Proposé, Accepté, Refusé, En construction, Pour validation, À modifier, Validé, Publié, Abandonné.

## Garde-fous (non négociables)

- **Contenu original** : depuis avril 2026, Instagram ne recommande plus aux non-abonnés les comptes qui republient surtout le contenu des autres, même crédité. Chaque slide qui montre une capture apporte notre couche : contexte, explication, angle français. Jamais un carrousel fait uniquement de captures.
- **Faits** : chaque affirmation a sa source ouverte dans `facts.md`. Les guillemets sont mot pour mot. Un tweet est une piste, jamais une source. Les chiffres en direct s'écrivent comme un minimum (« plus de 550 likes »). Une rumeur s'écrit « ce qui se dit », et le carrousel la vérifie.
- **Personnes** : vraies personnes uniquement en vraies photos et vidéos. Aucun visage généré, réel ou fictif. Pas de texte ni de chiffre dans une image générée.
- **IA** : si une slide contient une image générée, publier avec `is_ai_generated=true` (paramètre du conteneur carrousel, pas des éléments).
- **Cadence** : au plus 2 posts par passage et 5 par jour, au moins 3 h d'écart, rien entre 23 h et 7 h (heure de Paris). Zéro post est un bon résultat.
- **Clés** : dans `.env` uniquement. Ne jamais les afficher, les journaliser, les copier dans un fichier ni les committer.
- **Demander avant** : toute publication, toute modification de la routine, toute action irréversible sur le compte.

## Organisation

- `.claude/skills/carrousel-hexa/SKILL.md` : la recette d'un carrousel, à suivre à chaque fois.
- `.claude/skills/entrainement-carrousel/SKILL.md` : l'entraînement (vision board, tri par l'utilisateur, essai), pour les Reels et les carrousels.
- `templates/` : cadre de marque et modèles de slides HTML 1080 × 1350, `brand.json`.
- `scripts/` : rendu, publication, DM, stats, suivi, veille.
- `posts/AAAA-MM-JJ-slug/` : un dossier par post (`slides.html`, `facts.md`, `caption.txt`, `dm.json`, `meta.json`, `export/`).
- `proposals/` : une liste de propositions datée par passage.
- `data/` : `posts.csv`, `story_queue.csv`, `ledger.csv`, `dm_log.csv`, `followers.csv`.
- `TODO.md` : les tâches en cours, dans l'ordre décidé avec l'utilisateur. La relire en début de session.
- `lessons.md` : chaque correction de l'utilisateur, avec ses mots exacts et la règle qui en découle.
- `growth_log.md` : revue du lundi.
- `routine/PROMPT.md` : consignes de la routine quotidienne (choix à 9 h, validation à 10 h, publications à 12 h 30, 18 h et 21 h 30), à l'essai du 23 au 30/12/2026.

## Règles de travail

- Chaque brique est un script qui se lance et se vérifie, pas un long prompt.
- Lire `lessons.md` avant chaque carrousel.
- Après chaque recherche ou relevé de chiffres (veille, entraînement, bilan) : ajouter les trouvailles à la base privée, en une seule fois à la fin. Mode d'emploi : mémoire du projet, note « Base des trouvailles ». Elle reste hors du dépôt, qui est public.
- Écrire dans le suivi uniquement via `scripts/tracker.py`, jamais à la main. Ne jamais toucher la colonne `notes_utilisateur`.
- Après chaque correction de l'utilisateur : ajouter une entrée dans `lessons.md` et mettre à jour l'étape de la skill qui aurait évité l'erreur.

## Style

Voir la section « Style visuel et titres » de la skill et style_watch.md. Deux registres testés en A\/B : grand public et spécialisé.
