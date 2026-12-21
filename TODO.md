# Tâches en cours

Ordre décidé avec l'utilisateur le 21/12/2026.

1. ~~Valider la version réécrite du carrousel Mistral~~ : fait le 21/12/2026.
2. ~~Publier le premier vrai post~~ : carrousel Mistral publié le 21/12/2026 vers 22 h (Paris),
   https://www.instagram.com/p/DhOYcTCnw8R/ . Relever ses chiffres à 24 h et 7 jours (`scripts/ig_insights.py`).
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
   (Avancement au 21/12/2026 : consignes Slack et environnement prêts, première liste envoyée sur Slack. Reste à
   programmer la routine et à vérifier son premier passage sur une machine neuve.)
   f. Routine toutes les 4 h dans le cloud (pas sur un ordinateur qui peut dormir), plafonds 2 par passage,
      5 par jour, 3 h d'écart, rien la nuit ; revue du lundi dans growth_log.md. Avec l'accord de l'utilisateur.
   h. **Interface avec l'utilisateur : Slack** (décidé le 21/12/2026). La routine poste un message par sujet
      proposé ; l'utilisateur choisit ; il reçoit ensuite l'aperçu vidéo, la couverture et la légende, et répond
      « valider » ou ses corrections. Les gros changements se font dans une session Claude Code.
   g. Les 5 règles qui ont sauvé le compte du guide : gros sujets d'abord, suivre la saga, moins de posts mais
      meilleurs, un cadeau au moins 1 fois sur 3, lire les vrais chiffres avant de choisir.
   Différence voulue avec le guide : il demande de remplacer les mots techniques par des mots simples ;
   l'utilisateur préfère garder les termes techniques en anglais (lessons.md, 21/12/2026).
4. **Veille Instagram** : la skill existe (`.claude/skills/veille-insta/`). En refaire régulièrement (« veille 10 min ») pour faire progresser l'écriture, les catégories et les images.
5. **Routine toutes les 4 h** (`routine/PROMPT.md`) : pas encore programmée, à lancer seulement avec l'accord de l'utilisateur.
6. **Jeton Meta** : vérifier sa date d'expiration et le régénérer avant.
