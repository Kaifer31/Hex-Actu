# Tâches en cours

Ordre décidé avec l'utilisateur le 21/12/2026.

1. ~~Valider la version réécrite du carrousel Mistral~~ : fait le 21/12/2026.
2. ~~Publier le premier vrai post~~ : carrousel Mistral, remplacé le 21/12/2026 à 22 h 36 (Paris) par la version corrigée,
   https://www.instagram.com/p/DhOdSshDO7f/ (l'ancien est supprimé). Relever ses chiffres à 24 h et 7 jours (`scripts/ig_insights.py`).
   DM automatiques : test abandonné le 21/12/2026, l'utilisateur considère que ça marche. L'envoi n'a jamais
   été vu en vrai : regarder `data/dm_log.csv` au premier commentaire réel (statut sent ou error).
3. **Formaliser tout le pipeline** d'après la référence de l'utilisateur :
   - guide PDF « Build an Automated Instagram Carousel Account with Claude Code and Blotato » (Nate Herk),
     https://drive.google.com/file/d/1XJG9NZp2ptzEZVM7r_fXnazuQfuvCwpg/view (lu le 21/12/2026) ;
   - vidéo « I Grew a Faceless Instagram With Claude (Real Results) », même auteur,
     https://www.youtube.com/watch?v=9gZXj1dqp40 (pas lue : YouTube renvoie une page anti-robot au conteneur).
   Le projet suit déjà ce guide (Blotato remplacé par l'API officielle, Google Sheets par des CSV).
   **Déjà en place** : grille /25 et seuil 19, formats, send test, fiche de faits, lessons.md, skill carrousel,
   rendu HTML 1080 × 1350 et contrôle automatique, planche contact, publication avec essai à blanc,
   3 essais et registre anti-doublon, script commentaire → DM, script de stats, veille des concurrents
   (× médiane), consignes de la routine et de la revue du lundi.
   **À faire, dans cet ordre** :
   a. ~~Aperçu vidéo MP4~~ : fait le 21/12/2026 (`scripts/preview.py`).
   b. Outils de preuves : réactions et vidéos d'un post X (`x_reactions.py`, clé TwitterAPI présente),
      ~~capture d'une page en largeur téléphone avec la phrase clé surlignée~~ (fait : `scripts/capture.py`),
      slides vidéo (3 à 60 s, la 1re image compte). `x_reactions.py` réécrit d'après la doc (post, meilleures réponses, citations, vidéos) ;
      api.twitterapi.io est autorisé. Reste : mettre la clé TwitterAPI.io (TWITTERAPI_KEY est vide dans .env et
      absente de cette session) puis le tester sur un vrai post ; autoriser video.twimg.com pour les vidéos.
   c. Cadeau + commentaire → DM dans au moins 1 post sur 3 (18,3 abonnés par post avec cadeau contre 3,6 sans,
      selon le guide). Mot-clé unique (`tracker.py keywords`). L'API officielle ne permet pas la « porte
      d'abonnement » : le DM invite à s'abonner. Tester depuis un compte perso.
   d. ~~Stats à 24 h et 7 jours~~ : `ig_insights.py` fait (portée, vues, likes, commentaires, enregistrements,
      partages, abonnés gagnés par post, visites du profil). Reste à le lancer automatiquement : avec la routine (f).
   e. ~~Radar des gros sujets~~ : fait le 21/12/2026 (`scripts/competitors.py`, API officielle, sans clé en plus).
   f. **Passages à la main pour le moment** (décision du 21/12/2026) : l'utilisateur écrit « lance un passage », Claude suit
      `routine/PROMPT.md` et envoie une notification à la fin. Consignes Slack et environnement prêts.
      Programmation automatique seulement quand l'utilisateur la demandera.
   h. **Remplacé le 22/12/2026 : tout passe par les fils du projet Claude, plus par Slack.** Avant : **Interface avec l'utilisateur : Slack** (décidé le 21/12/2026), salon privé `#hex-actu`. La routine poste un message par sujet
      proposé ; l'utilisateur choisit ; il reçoit ensuite l'aperçu vidéo, la couverture et la légende, et répond
      « valider » ou ses corrections. Les gros changements se font dans une session Claude Code.
   g. Les 5 règles qui ont sauvé le compte du guide : gros sujets d'abord, suivre la saga, moins de posts mais
      meilleurs, un cadeau au moins 1 fois sur 3, lire les vrais chiffres avant de choisir.
   Différence voulue avec le guide : il demande de remplacer les mots techniques par des mots simples ;
   l'utilisateur préfère garder les termes techniques en anglais (lessons.md, 21/12/2026).
4. **Entraînement** : skill `.claude/skills/entrainement-carrousel/`, pour les Reels et les carrousels. L'utilisateur la lance (« entraîne-toi 20 min », « étudie… »).
   Boucle décidée le 22/12/2026 : chercher, montrer un vision board, il trie, construire, tester, repartir de la faiblesse. Mise en page et suivi : `scripts/vision_board.py`.
5. **Routine automatique** : demandée par l'utilisateur le 22/12/2026, à l'essai du 23 au 30/12 (un Reel et deux carrousels par jour). Remplace 3.f. Horaires et étapes : `routine/PROMPT.md`. Bilan le 30/12.
6. **Jeton Meta** : vérifier sa date d'expiration et le régénérer avant.
7. **Cadeau et collecte d'e-mails : en attente** (décision du 21/12/2026). À lancer quand le compte a au moins 1 000 abonnés
   et environ 5 000 vues. D'ici là, pas de post avec cadeau : la règle « 1 post sur 3 » (3.c et 3.g) est suspendue.
   Première idée : « Les modèles IA du moment : lequel pour quoi, à quel prix », une page.
   Cap actuel : faire grandir le compte d'abord, choisir la monétisation plus tard, avec de vrais chiffres.
7 bis. **Test de l'appel au partage** (accepté le 22/12/2026) : 10 posts, un sur deux finit par « Envoyez ce post à… » au lieu de
   l'appel à commenter. `tracker.py cta <slug>` attribue la version, bilan avec `ig_insights.py report`. Les posts GPT-6.2 Cyber et
   « IA et réflexion » du 22/12 ne comptent pas.
7 ter. **Test des 5 styles** (accepté le 22/12/2026, mêmes 10 carrousels que 7 bis) : style actuel, affiche, câble, une de journal,
   code caviardé, chacun une fois avec chaque appel de fin. Attribution : `tracker.py cta <slug>`. Premier post : jouets IA, en affiche.
   Le style se juge sur la portée, l'appel sur les partages par personne touchée. 2 posts par style : des indices, pas des preuves.
8. **Reels et TikTok** (décidé le 22/12/2026) : essai de 10 sujets en 2 semaines, chacun en carrousel et en Reel, avec la voix
   de l'utilisateur et sans visage. La même vidéo part sur TikTok, terminée à la main dans l'application (les règles de TikTok
   refusent un outil fait pour publier sur son propre compte). YouTube Shorts après l'essai. Formats inspirés des comptes anglophones.
   Continuer si le Reel médian fait au moins 2 fois les vues du carrousel médian, ou amène plus d'abonnés ; sinon arrêter.
   **Voix (22/12/2026)** : « Bon, on passe à Eleven Labs. » L'utilisateur enregistre sa voix une fois, ElevenLabs (Eleven v4) lit les scripts
   (`scripts/voice.py`, pas encore essayé avec la vraie clé). Mistral est abandonné : la voix changeait en cours de route sur le script complet.
   L'enregistrement de sa voix ne va jamais dans ce dépôt, qui est public. Un Reel avec cette voix porte l'étiquette IA.
   Ordre des plateformes proposé, pas encore confirmé : Reels et YouTube Shorts ensemble, TikTok plus tard à la main.
