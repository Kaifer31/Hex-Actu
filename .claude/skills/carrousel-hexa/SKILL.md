---
name: carrousel-hexa
description: Construit un carrousel Instagram @hex_actu de A à Z (recherche sourcée, slides HTML, rendu, légende, DM) à partir d'un sujet donné (« make: … ») ou d'une proposition acceptée, puis le passe en validation. À utiliser pour tout nouveau post, toute modification de post et toute liste de propositions (« propose »).
---

# Carrousel @hex_actu

Lis `CLAUDE.md` et `lessons.md` avant de commencer. Chaque étape produit un fichier vérifiable dans `posts/<slug>/`.

## Points d'entrée

- `make: <lien, post ou sujet>` → mode sujet donné : étapes 1 à 12.
- `propose` → mode propositions : étape P, puis attendre les réponses. Pour chaque sujet accepté : étapes 1 à 12.
- `modif: <slug> <changements>` → étape 13.
- `valider <slug>` → étape 14.

## Étape P — Propositions

1. Lancer `python scripts/tracker.py keywords` et lire `data/posts.csv` (14 derniers jours) pour éviter les doublons.
2. Chercher les sujets, dans cet ordre :
   - **Radar** : `python scripts/competitors.py` (72 h, comptes de `data/watch_accounts.txt`). Un post à 3 x la normale de son compte, ou un même nom sur deux comptes, est une demande prouvée.
   - **Actu du jour** : recherche web en français et en anglais, dont une recherche souveraineté (France, Europe).
   - **Feuilletons** : `data/story_queue.csv` et les posts déjà publiés. Un vrai rebondissement fait un nouveau post.
   Pour chaque piste, chercher la source primaire ou un média reconnu. Introuvable : écarter le sujet et le dire dans « Écartés ».
   **Fraîcheur avant tout** (règle de l'utilisateur, 21/12/2026) : chercher la date de publication de chaque info, pas celle du post qui la reprend.
   Viser moins de 24 h, 48 h au plus. Au-delà, seulement avec un rebondissement récent, et le dire. Date introuvable : écrire « à confirmer ».
   Avant d'écarter une piste faute de source, faire au moins deux recherches avec des mots différents.
   **Sujet de fond, pas anecdote** (règle de l'utilisateur, 23/12/2026) : pour un Reel comme pour un carrousel (24/12/2026, « y a rien d'intéressant »), écrire en une ligne ce que le spectateur apprend et ce que ça change concrètement. Rien à écrire : écarter le sujet, même s'il surprend.
   - **Reel : le concept avant le montage.** Montrer d'abord pourquoi ce concept peut marcher (exemples récents du même type et leurs vues), puis monter un seul Reel. Un créneau libre n'est pas une raison de publier.
   - **Reel : la première image d'abord** (retour de l'utilisateur, 23/12/2026). Un visage net avec une vraie émotion, une seule ambiance de couleurs, une typo fine sans contour. Montrer deux premières images à choisir avant le rendu complet. Une mise en scène se signale par une seule petite ligne lisible, pas par une étiquette sur chaque écran.
   - **Reel : très peu de mots** (retour de l'utilisateur, 23/12/2026 : « trop de texte, trop fouillis »). Un seul élément à regarder par plan, deux lignes courtes au plus, mentions dans la légende. Vérifier chaque plan en image fixe avant le rendu. Alléger l'écran, jamais le récit : lus à la suite sans le son, les textes racontent toute l'histoire en phrases complètes (« ça n'a aucun sens », même jour).
   - **Reel : l'ouverture se montre en vidéo** (24/12/2026, « horrible fait mieux ») : une ou deux propositions de 3 s, vraie vidéo plein cadre, mouvement dès la première image, geste et gain visibles. Pas d'images fixes avec du noir vide. La voix raconte une histoire comme à un ami, avec une seule comparaison de prix, jamais une liste de modèles. La couverture se fabrique à part, jamais une image prise dans la vidéo : un seul objet désirable, fond sombre, un chiffre énorme, quatre mots au plus, comparée en vignette 3:4 à nos autres couvertures. Un visuel officiel ne suffit pas (25/12/2026, « pas très attrayant ») : l'objet doit ressortir de loin, par une couleur vive ou une forte lumière. Toujours une voix dans un Reel (27/12/2026, « il faut une voix dans chaque réel ») : sans MP3 de l'utilisateur, la générer avec le connecteur ElevenLabs. Voix générée posée : consigne « calm », stabilité 0,85, sans point d'exclamation. Montrer deux ou trois directions en images fixes avant de monter, et changer vraiment d'image à chaque idée (27/12/2026).
3. Noter chaque sujet (grille de l'étape 3). Garder 6 à 10 sujets à 19 ou plus avec une taille d'au moins 3, et au plus un sujet sous le seuil, signalé comme tel.
4. Écrire `proposals/AAAA-MM-JJ-HHhMM.md` avec, du plus frais au plus ancien, pour chaque sujet : numéro, titre, **date de publication**, pilier, angle en une phrase, format, nombre de slides, score détaillé, source principale (lien), cadeau DM possible.
5. Ajouter chaque sujet au suivi : `python scripts/tracker.py add --slug … --status Proposé …`.
6. Présenter la liste à l'utilisateur et demander : « oui / non pour chaque numéro ». Mettre à jour les statuts en Accepté ou Refusé. Ne rien construire avant la réponse.
   **Présentation (règle de l'utilisateur, 22/12/2026)** : une seule liste de 10 sujets par jour, pour les deux Reels et le carrousel (rythme depuis le 24/12/2026), dans un message.
   Du plus frais au plus ancien, chaque sujet avec son score /25, sa date, « Reel » ou « carrousel », et sa source. L'utilisateur répond par numéros. Pas de carte à options.

## Étape 1 — Préflight

- Vérifier que `.env` contient les clés utiles (sans les afficher) : `python scripts/ig_publish.py --check`.
- Lire `lessons.md`, `python scripts/tracker.py keywords`, et les 5 derniers dossiers de `posts/`.
- Créer `posts/AAAA-MM-JJ-slug/` et passer le statut en « En construction ».

## Étape 2 — Test d'envoi et format

- Écrire dans `meta.json` le message qu'on taperait en envoyant le post à un ami. « Regarde ça », « c'est dingue », « il te faut ça » passent. « Intéressant » ne passe pas : chercher l'angle surprenant d'abord.
- **Test du débat** (retour du 22/12/2026, « subtil mais polémique ») : écrire dans `meta.json` les deux camps que le sujet oppose, chacun défendable (`debate`). La couverture met les faits en contradiction, la question finale demande de choisir. On ne tranche pas et on n'exagère pas. Pas de camp possible : chercher un autre angle.
- Choisir UN format, qui fixe le nombre de slides :

| Format | Slides | Usage |
| --- | --- | --- |
| Internet réagit | 4 à 9 | Un gros moment raconté par les meilleures réactions réelles, la plus drôle en dernier, chacune commentée par nous |
| Lancement | 4 à 10 | Grosses sorties uniquement |
| La preuve | 3 à 6 | Une source primaire avec la ligne que personne n'a relevée |
| Face-à-face | 4 à 7 | Deux camps d'un débat public, dans l'ordre |
| Le pack | 7 à 11 (max 10 publiées) | Un cadeau : prompts, guide, outil |
| Même | 2 | Une blague que tout le monde comprend |

## Étape 3 — Grille de notation (/25)

Noter de 1 à 5 :

- **Le retournement** : quelque chose de surprenant se passe ?
- **Qui s'en soucie** : un inconnu s'y intéresserait, ou seulement les gens sur X ?
- **L'image forte** : une vraie image qui arrête le pouce ?
- **Les preuves** : une source primaire à montrer ?
- **La taille** : gros médias, nom connu, sur les gros comptes ?

Règle : on construit à 19/25 ou plus, avec la taille à 3 ou plus. En mode sujet donné, sous le seuil, le dire et proposer un meilleur angle, puis suivre la décision de l'utilisateur. Une grosse histoire est un feuilleton : chaque rebondissement peut faire un post.

## Étape 4 — Recherche et fact-check

- Ouvrir la source primaire (communiqué, article de blog, document, dépôt). Un tweet est une piste, jamais une source.
- Écrire `facts.md` : une ligne par affirmation utilisée dans les slides ou la légende, avec le lien et la formulation exacte copiée.
- Tout ce qui est entre guillemets est mot pour mot dans `facts.md`.
- Relire chaque phrase négative ou absolue (« aucun », « jamais », « sans », « seul ») contre toutes les lignes de `facts.md` (erreur du 21/12/2026 sur le post Mistral).
- Recouper les chiffres sur une deuxième source quand c'est possible. Si deux sources divergent, le dire ou ne pas utiliser le chiffre.

**Verrou (obligatoire, `ig_publish.py` refuse de publier sans lui) :**

1. Quand les slides et la légende sont écrites et rendues : `python scripts/fact_gate.py init posts/<slug>` crée `claims.json`, une entrée par phrase affichée.
2. Remplir chaque entrée : citation mot pour mot et lien ; `calcul` ou `compte` si le chiffre est déduit ; `officiel: true` seulement si la capture montre le post de l'intéressé lui-même.
3. Phrase absolue ou négative : faire une vraie recherche de contre-exemple et la noter dans `contre`.
4. `relecture` : écrire la pire lecture possible de la phrase. Si cette lecture est fausse, réécrire la phrase. Faire pareil pour les étiquettes des graphiques : « mainly delegated » se dit « déléguer l'essentiel », pas « tout déléguer ».
5. `python scripts/fact_gate.py check posts/<slug>` jusqu'à « VERROU OUVERT ». On corrige le texte ou la preuve, jamais la règle pour faire passer un post.

Le script contrôle les citations, les chiffres et le nombre de sources. Il ne juge pas le sens : c'est le rôle des points 3 et 4.
Site bloqué par le réseau : regrouper les sites à autoriser dans une seule demande, avec la raison de chacun, au lieu d'abandonner la source.

## Étape 5 — Preuves et humour

- Récupérer les vraies réactions et vidéos (`scripts/x_reactions.py`).
- Capture de la source avec la phrase clé surlignée : `python scripts/capture.py <url> "<phrase exacte>" --out posts/<slug>/assets/capture-source.jpg` (largeur téléphone, haute définition ; `--dark` pour le mode sombre). Si la phrase n'est pas trouvée mot pour mot, rien n'est écrit : revoir la citation. Le site doit être autorisé dans le réseau de l'environnement.
- La plupart des slides sont des preuves. Chaque preuve est accompagnée de notre phrase : contexte, explication, angle français (règle anti-agrégateur).

## Étape 6 — Construction HTML

**Style du post (test accepté le 22/12/2026, 10 carrousels, 5 styles × 2 appels de fin).** Avant d'écrire les slides : `python scripts/tracker.py cta <slug>` donne ensemble le style et l'appel de fin.
- `affiche`, `cable`, `une`, `caviarde` : partir de `examples/styles/<style>/slides.html`, charger `brand.css` puis `styles.css`, garder `<body class="style-…">`. `actuel` : le modèle habituel, sans `styles.css`.
- Slide intérieure : `<h2 class="hit">` de 3 à 6 mots, puis `<p class="tell">` d'une phrase courte. Couverture : un mot ou un chiffre géant dans `<em>` ; régler `--em` pour qu'il tienne sur la largeur.
- `caviarde` seulement si le sujet parle d'une chose absente, cachée ou refusée ; `cable` demande un dessin simple par sujet. Si le style ne va pas au sujet : `tracker.py cta <slug> --style <autre>`, et le dire à la validation.
- Plus de 3 barres : `<div class="bars serre">`.
- `ig_publish.py` refuse un post dont le style ne correspond pas. Bilan : `ig_insights.py report`, chiffres seulement, sans gagnant automatique.

- Copier `templates/` dans le dossier du post (avec `fonts/`) et remplir `slides.html` : garder les modèles utiles parmi couverture, phrase + visuel, capture, citation, chiffre, fiche technique, photo, « ce qu'il faut retenir », cadeau, finale. Ne pas réécrire le CSS de marque dans le post : seulement de petits ajouts propres au post.
- `render.py` charge Anton et Inter depuis `templates/fonts/` et signale « police non chargée » si une slide retombe sur une police de secours (Arial, plus large, fait déborder les titres) : ne jamais valider un rendu avec cet avertissement.
- Priorité des visuels : visuels de l'histoire elle-même, vraies vidéos, captures de la source, vraies photos des personnes, et en dernier une image générée sans texte ni chiffre (et alors `"ai_generated": true` dans `meta.json`).
- Une idée par slide, en phrases courtes. Jamais plus de trois slides de texte d'affilée. Au moins trois slides avec un vrai visuel.
- La couverture dit qui a fait quoi et pourquoi c'est important, avec une phrase en couleur d'accent.
- **Très peu de texte** (retour de l'utilisateur, 24/12/2026, « Les gens […] se prennent pas la peine de lire tout ça ») : environ 5 slides, une photo et un seul texte en gros par slide (une phrase courte, deux très courtes au plus). Ni paragraphe, ni liste. Lues à la suite, les slides racontent quand même toute l'histoire. Légende de 3 lignes. Cette règle passe avant le nombre de slides des formats et avant la mise en page « image en haut, phrase de 4 lignes ». Modèle : `posts/2026-12-24-altman-limite-ia/slides.html`.
- **La couverture d'abord** (retour de l'utilisateur, 24/12/2026, « dégueulasse ») : rendre et montrer la couverture seule, attendre son avis, puis construire les autres slides. Préférer une vraie photo nette d'une personne à des captures peu lisibles. Une photo simple et sombre, sans logos ni inscriptions, UN gros élément, une ligne courte au plus, les précisions en petit en bas (« difficile à lire surchargée », même jour). Réduire l'image à 130 px de large : si elle ne se lit pas en une seconde, la refaire.
- La slide 2 doit accrocher seule : Instagram remontre les carrousels à partir de la première slide non vue.
- Si cadeau : avant-dernière slide « Commente MOT et on t'envoie … (message automatique) ».
- Dernière slide : une question ouverte et neutre, l'appel de fin attribué au post (étape 9), puis « Suivez @hex_actu. » et la phrase signature (voir Identité).

## Étape 7 — Rendu et contrôle

- `python scripts/render.py posts/<slug>` → PNG et JPEG 1080 × 1350 dans `export/`, et rapport de débordement.
- Corriger tout débordement signalé. Regarder chaque slide à taille réelle.
- « image floue » : d'abord chercher l'original en haute définition. Si l'image n'est agrandie que de x1,5 au plus,
  `python scripts/upscale.py posts/<slug>/assets/<image> --out posts/<slug>/assets/<image>` l'agrandit sans IA
  (Lanczos et un peu de netteté, aucun détail inventé), puis relancer le rendu. Au-delà de x1,5, changer de photo.
  Jamais d'agrandisseur IA (Real-ESRGAN, Upscayl, Topaz…) sur une photo de personne : il invente des traits du visage.
- Max 10 slides (limite Instagram).

## Étape 8 — Aperçu

- Faire une planche contact (`python scripts/render.py posts/<slug> --contact`) et l'aperçu vidéo qui fait défiler les slides comme un swipe (`python scripts/preview.py posts/<slug>` → `export/preview.mp4`). Montrer les deux à la validation.

## Étape 9 — Légende

- `caption.txt` : 3 à 6 lignes, le fait principal, notre angle, la question finale, mots-clés en français placés dans les phrases (Instagram les lit pour la recherche). **Aucun hashtag** (essai depuis le 22/12/2026 : chez Metricool, 24,3 millions de posts, ceux avec hashtag font 31,7 % de vues en moins ; corrélation seulement, bilan après 10 posts). Finir par une question, puis l'appel de fin attribué au post (voir ci-dessous). Noms de modèles et numéros de version ici plutôt que dans les slides.

**Appel de fin (test accepté le 22/12/2026, 10 posts, un sur deux).** La commande `python scripts/tracker.py cta <slug>` (étape 6) le donne avec le style. Même version aux deux endroits, et jamais les deux appels dans un post. La question ouverte reste dans les deux cas.
- `partage` : « Envoyez ce post à [une personne précise] », tirée du sujet et du test d'envoi de l'étape 2. « Envoyez ce post à un parent qui a mis un jouet IA sous le sapin », pas « à un ami que ça intéresse ». Si aucune personne précise ne vient, revoir l'angle.
- `commentaire` : « Donnez votre avis en commentaire » (slide), « Dites-moi en commentaire » (légende).
- Post avec cadeau : hors test, ne pas lancer la commande (le DM a besoin du commentaire).
- `ig_publish.py` refuse un post dont l'appel ne correspond pas. Bilan : `python scripts/ig_insights.py report`, quand les 10 posts ont leurs chiffres à 24 h.

## Étape 10 — DM

- Si cadeau : `dm.json` avec `keyword` (un mot, 3 à 12 lettres, absent de `tracker.py keywords`), `gift`, `url`, `message` (lien dans le texte, sans mention « Message automatique » : retirée à la demande de l'utilisateur le 21/12/2026). Ouvrir le lien et vérifier que le cadeau y est.

## Étape 11 — Export

- Vérifier l'ordre des fichiers dans `export/` et lancer `python scripts/ig_publish.py posts/<slug> --dry-run` : il doit finir sans erreur.

## Étape 12 — Passage en validation

- Statut « Pour validation ». Montrer à l'utilisateur la couverture, la planche contact ou l'aperçu, la légende, le mot-clé DM, et le pilier.
- Demander : « valider » ou tes modifications. Ne rien publier avant.

## Étape 13 — Modifications

- Appliquer les changements, refaire les étapes 7 à 11 concernées, statut « Pour validation ».
- Ajouter à `lessons.md` : date, slug, les mots exacts de l'utilisateur, ce qui n'allait pas, la nouvelle règle. Mettre à jour l'étape de cette skill qui aurait évité l'erreur.

## Étape 14 — Publication (après « valider » uniquement)

- Relancer `fact_gate.py check` : le rapport doit avoir moins de 24 h et correspondre aux fichiers exportés.
- Statut « Validé ». Vérifier les plafonds de cadence (CLAUDE.md).
- `python scripts/ig_publish.py posts/<slug>` (sans --dry-run). Le script refuse de publier deux fois le même slug.
- Si `dm.json` existe : `python scripts/ig_comments_dm.py register posts/<slug>`.
- Statut « Publié », lien Instagram et heure dans le suivi via `tracker.py`.

## Étape 15 — Corriger un post déjà publié

- Le dire tout de suite à l'utilisateur, avec la phrase fausse et la source qui la contredit.
- Erreur sur les faits : proposer un nouveau post qui met à jour ou remplace l'ancien, avec une note « Mise à jour » dans la légende qui dit ce qui était faux. Il faut un nouveau « valider ».
- Remplacement : nouveau dossier, `"replaces": "<ancien slug>"` dans `meta.json`. L'API ne peut pas supprimer un post avec notre jeton : l'utilisateur le supprime dans l'application. Le script refuse de publier tant que l'ancien est en ligne. Ensuite, passer l'ancien en « Abandonné ».

## Style visuel et titres (retours de l'utilisateur, 21 décembre 2026)

Référence : les gros comptes d'actu IA sur Instagram (par exemple Evolving AI). Avant chaque série de posts, regarder 5 à 10 de leurs carrousels récents et noter dans `style_watch.md` les accroches et les formats qui marchent.

- **Couverture (épurée, retour du 21/12/2026) :** trois éléments seulement : une vraie photo plein écran, nette et d'au moins 1080 × 1350 px (render.py signale « image floue » sinon : chercher l'original en haute définition), le titre en Anton majuscules, et le vrai logo (`templates/logo.png`) avec `hex_actu` en haut à gauche. Pas de sous-titre, pas de ligne de marque, pas de « swipe ». Dégradé noir limité au bas, un seul mot en bleu, crédit photo discret en bas à droite.
- **Titres :** une promesse ou un retournement, jamais une description. Le chiffre ou le mot choc en premier. 10 mots maximum sur la couverture (3 à 4 lignes). Écrire 5 titres et garder le meilleur.
- **Slides intérieures (mise en page adoptée le 21/12/2026) :** une vraie image en haut, la phrase en dessous (4 lignes max) : `slide lab`, `.stage` et `.tell` dans `brand.css`, modèle complet dans `examples/entrainement/2026-12-21-mistral-5/slides.html`. Au moins un tweet ou une réaction réelle (capture X en mode sombre, avec les compteurs), une capture de la source avec la phrase clé surlignée en jaune, un graphique si l'histoire a des chiffres.
- **Captures :** prises en largeur téléphone (400 à 560 px) pour que le texte reste lisible.
- **Captures et graphiques :** toujours dans `<div class="media fit">`, pour ne rien rogner. `<div class="media">` (recadrage) seulement pour les photos.
- **Zone réservée :** aucun texte dans les 150 px du bas (source et numéro de slide seulement).
- **Photos :** priorité aux photos officielles ou sous licence libre (Wikimedia Commons), crédit obligatoire sur la slide.
- **Deux registres, à tester en A/B :**
  - *Grand public* : l'histoire et le retournement, aucun jargon.
  - *Spécialisé* : pour le public tech, avec les vrais termes (MoE, paramètres actifs, contexte, licence, pré/post-training) et une slide « fiche technique », mais chaque terme reste compréhensible.
  Noter le registre dans le suivi pour comparer la portée et les abonnés gagnés.
- **Exactitude :** un titre peut être percutant, jamais plus fort que la source (« selon Mistral » si c'est leur affirmation).

## Ton (retour de l'utilisateur, 21 décembre 2026)

Ton d'actu professionnel, comme un média d'information, pas de familiarité.
- Le titre de couverture donne l'information principale : qui, quoi, et ce qui la rend importante (« X dévoile… », « X lance… », « X annonce… »).
- Chaque slide intérieure = une information complète en une ou deux phrases, avec le chiffre clé en couleur.
- **Termes techniques en anglais (retour du 21/12/2026)** : garder le vocabulaire du métier tel que le milieu l'emploie : open-weight, pre-training, post-training, benchmark, preview, token, fine-tuning, Mixture of Experts… Ne pas les franciser (« modèle ouvert », « pré-entraîné » sonnent faux). Le reste de la phrase reste en français simple. Pas de glossaire ni d'explication en petit à côté du terme (essayé puis retiré le 21/12/2026 : « ça fait bizarre »). Un peu de style est permis.
- Pas d'argot, pas d'expressions comme « un poil », « fait tiquer », « façon film piraté ». Pas de jeux de mots.
- Vouvoiement dans les appels à l'action (« Donnez votre avis », « Suivez @hex_actu »).
- Une slide « Ce qu'il faut retenir » en fin de carrousel quand l'histoire contient des chiffres.
- Vérifier chaque superlatif contre la source (exemple d'erreur corrigée : DeepSeek V4.1 Flash n'est pas le meilleur modèle ouvert chinois, Kimi K3.1 Pro est au-dessus).

## Écriture (veille du 21 décembre 2026, voir style_watch.md)
- **Le mot que les gens disent** (retour de l'utilisateur, 24/12/2026, « personne dit mémoire de pc ça fait bizarre ») : « la RAM », pas « la mémoire de PC ». Se demander comment un ami le dirait à voix haute.
- **Le plus fort en premier** (retours du 24/12/2026, « le chiffre est pas assez attirant », « tu es sensé le trouvertoi meme ») : avant de montrer un texte de voix, un titre ou une couverture, vérifier que le fait prouvé le plus fort est dans la première phrase, que les phrases s'enchaînent (mais, donc, sauf que), qu'un ami le dirait comme ça à voix haute, et que ça donne envie de rester. Un seul non : réécrire avant de montrer.
- **Une hausse se dit en pourcentage** (24/12/2026, « un pourcentage serait plus parlant ») : « + 463 % », pas « + 546 € ». Les prix de départ et d'arrivée vont en légende.

L'utilisateur n'aime pas encore notre style d'écriture (lessons.md, 21/12/2026). Règles tirées des posts qui surperforment,
dans notre ton d'actu professionnel :
- **Une slide = une preuve + une seule phrase** de 15 à 25 mots qui dit ce qu'il faut en retenir. Pas d'empilement de faits
  façon dépêche (« Deux modèles, Flash et Nano. Poids ouverts : … ») : les détails vont dans la légende ou la fiche technique.
- **L'impact d'abord** (retour du 22/12, avant/après rejeté : « Ct mieux avant plus impactant et efficace ») : le titre dit qui et quoi, chaque slide donne son fait tout de suite, en phrases courtes. Pas de relance artificielle (« un détail change la lecture »), pas de question adressée au lecteur pour introduire un fait (« Vous débutez dans votre métier ? »). En cas de doute, la version la plus directe gagne.
- **Relier au lecteur** : au moins une slide sur deux dit ce que ça change pour lui (son travail, ses données, ses outils).
- **À voix haute** (retour du 23/12/2026) : lire chaque texte à voix haute avant de le montrer. Une phrase que personne ne dirait est à réécrire, et « ça » doit nommer quelque chose.
- **Partir de la base, pour un Reel** (retour du 23/12/2026, « Suis ce que tu as remarqué qui marchait ») : avant d'écrire, choisir dans la base des trouvailles ce qui a marché pour ce type de sujet, et noter lesquelles. Longueur, rythme et ton dépendent du contexte ; pas de chiffre valable pour tous les Reels.
- **Faire parler les autres** : introduire la réaction ou le chiffre par qui le dit. Structures à réécrire à notre façon :
  « Ce qui inquiète : si …, alors … », « [Qui il est] prévient : … », « Un point fait consensus : … ».
- **Partir de l'image** (approuvé le 21/12) : la phrase parle de ce qu'on voit et ajoute ce que l'image ne dit pas. « 0,2 point : c'est tout ce qui sépare… » plutôt que « Sur l'indice X, A fait 40,4 contre 40,6 ».
- **Finir sur le contraste** (approuvé le 21/12) : deux temps, la seconde partie renverse ou mesure la première. « Une seule carte suffit. Mais une carte de data center, pas celle de votre PC. »
- **Laisser une porte ouverte** (approuvé le 21/12) : la couverture ou la slide annonce un « mais » que la suivante explique. « Mistral talonne DeepSeek. Mais pas tout seul. »
- **Mise en avant** : `<b>` s'affiche en bleu, donc **un seul groupe de mots par slide** (2 à 5 mots), celui qu'on lirait seul en survolant.
- **Typographie** : espace insécable avant « ? », « ! », « : » dans les titres (`&nbsp;`), sinon le signe part seul à la ligne.
- **Légende** : la phrase choc en première ligne, puis 3 à 5 points « > fait », puis ce que ça change.
- **Formats à essayer** : « 96 heures après la sortie de X : ce que les gens en font » au prochain gros lancement ;
  « ce que ça change pour votre vie privée » ; frise chronologique (une date par slide, dernière slide « Et maintenant ? »).
Chaque veille complète ou corrige cette section.

## Identité (validée le 21 décembre 2026)

- **Trois couleurs, un rôle chacune** (voir templates/brand.json) : bleu #4F7CFF pour le mot clé des titres, une seule fois par slide (le sous-titre de couverture est en blanc) ; jaune #FFD23F uniquement pour surligner les preuves ; rouge #FF4D3D uniquement pour un badge URGENT. Jamais de bleu et de rouge sur la même slide. Exception : les 4 styles en test (`templates/styles.css`) ont leurs propres couleurs.
- **Phrase de fin :** « Suivez @hex_actu. » suivi de « L'actu IA, sans le bruit. » ou « L'essentiel de l'IA. », en alternant. Une variante adaptée au sujet est permise si elle garde le même ton sobre. Noter dans le suivi laquelle a été utilisée.
