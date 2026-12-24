---
name: entrainement-carrousel
description: Entraînement de @hex_actu, pour les Reels et les carrousels. Cherche ce qui marche sur Instagram, le montre à l'utilisateur sur un vision board (images, chiffres, notes, idées, maquette d'ensemble), construit avec ce qu'il garde, teste et recommence sur la faiblesse trouvée. À utiliser dès que l'utilisateur dit « entraîne-toi », « entraîne-toi 15 min », « étudie… », « fais-moi un vision board », « améliore ton style », « améliore les Reels », « améliore tes carrousels », « travaille ton écriture », « veille insta », ou demande de s'inspirer des gros comptes.
---

# Entraînement

But : que le prochain post soit **visiblement meilleur**, avec des idées que l'utilisateur a choisies lui-même.
Quand il dit « étudie » ou « entraîne-toi », il attend un **vision board**, pas des notes ni une réécriture faite seul.

La boucle, décidée avec lui le 22/12/2026 :

1. **Chercher** ce qui marche, chiffres à l'appui.
2. **Montrer** un vision board.
3. **Il trie** : « ça j'aime bien, ça je prends pas ».
4. **Construire** un post complet avec ce qu'il a gardé.
5. **Tester** sur un vrai post, après son « valider ».
6. **Trouver la faiblesse** : elle devient le thème du vision board suivant.

On reprend des **mécanismes** (accroche, rythme, composition). Jamais les **contenus** : ni texte traduit ou recopié, ni image reprise
dans un post. Les captures des autres comptes servent au tableau, qui reste privé. Elles n'entrent jamais dans le dépôt, qui est public.

## 0. Choisir le thème

1. `python scripts/chrono.py start <minutes>` (20 si l'utilisateur ne dit rien). Relancer `python scripts/chrono.py` à chaque étape.
   Ne jamais annoncer une durée sans l'avoir lue là.
2. Lire `lessons.md`, `style_watch.md`, puis `python scripts/vision_board.py report` : idées gardées et pas encore essayées, désaccords sur les notes.
3. **Un seul thème par tableau**, précis : « la première image d'un Reel », « la fin d'un carrousel ». Dans l'ordre :
   ce que l'utilisateur demande ; sinon la faiblesse que montrent nos chiffres (`python scripts/ig_insights.py report`) ; sinon sa dernière correction.
4. Vérifier l'accès aux posts (étape 1). Sans aucun accès, le dire **avant** de commencer et ne pas remplacer par des souvenirs.

## 1. Chercher

Il faut **3 exemples par idée**, de 2 comptes différents au moins. Avec un seul compte, ce n'est pas encore un mécanisme : le dire sur le tableau.

- **Reels** : page `instagram.com/<compte>/reels/` dans le navigateur de l'utilisateur, si les outils sont là. Les vues sont sous chaque Reel. Lecture seule : ni like, ni abonnement, ni commentaire.
- **Carrousels** : `python scripts/ig_watch.py run --minutes 1.5 --ai-only --max-per-account 2 --top 12`, **une seule collecte par séance**,
  jamais dans l'heure qui précède une publication : le quota de l'API est commun. Le navigateur n'y touche pas.
- Comptes : `data/watch_accounts.txt`. Ajouter ceux qui sont utiles.
- **Comparer à l'habitude du compte**, jamais au chiffre brut : vues divisées par la médiane de ses 10 à 12 derniers posts, sans les posts épinglés.
  Un post de moins de 24 h est sous-estimé.
- Un gros score peut venir du sujet : vérifier que l'idée marche aussi sur un autre sujet.
- **Innover de temps en temps** : une idée par tableau, quand on en trouve une bonne, prise hors des comptes d'actu IA (presse, affiche, dessin de données, cinéma).
  La marquer « innovation ». Sans chiffre, écrire « pas de chiffre, c'est un pari ».

## 2. Montrer : le vision board

Format validé par l'utilisateur le 22/12/2026, avec « un peu plus d'exemples pour chaque idée ». Très visuel, peu de texte.

- **4 à 9 idées** (6 en général). Chacune : une grande image et deux petites, le compte et le chiffre de chaque exemple, la note sur 10,
  pourquoi ça marche, ce qu'on en ferait **pour nous**, une ligne vide où il écrit « j'aime » ou « je prends pas ».
- **L'ensemble** : trois images de notre version (ouverture, milieu, fin) qui réunissent les meilleures idées. De vraies maquettes rendues
  en 1080 × 1920 (Reel) ou 1080 × 1350 (carrousel), avec nos polices, nos couleurs et de vraies photos. C'est le plus important : il montre le résultat, pas la théorie.
- **La note** dit l'intérêt pour nous, pas la taille du chiffre. Un post qui marche mais qui exagère ou trompe a une mauvaise note, avec la raison.
- Garder une idée à éviter quand elle apprend quelque chose.

Fabrication :

1. Recadrer chaque capture sur le post seul, sans curseur ni bouton.
2. Créer un tableau blanc (type Whiteboard des artifacts), y envoyer les images, noter l'adresse `/_blob/…` de chacune.
3. Écrire `data/watch/<date>/board.json` (modèle : `examples/entrainement/vision-board/board.json`).
4. `python scripts/vision_board.py build <board.json> --out <dossier>` met en page et refuse un tableau incomplet. Envoyer les fichiers listés dans `ops.json`.
5. `python scripts/vision_board.py save <board.json>`.
6. Donner le lien dans le fil : une phrase sur le thème, l'idée préférée, et la question « qu'est-ce que tu gardes ? ».

## 3. Il trie

Lire ses réponses dans le fil et sur le tableau. Pour chaque idée : `python scripts/vision_board.py verdict <tableau> <n°> aime|refuse "ses mots exacts"`.
Une idée sans réponse reste en attente : ne pas décider à sa place. S'il corrige la forme du tableau, modifier `vision_board.py`, pas seulement ce tableau.

## 4. Construire

Un post complet avec les idées gardées, et elles seules. Carrousel : skill `carrousel-hexa`. Reel : règles ci-dessous. Faits, sources et verrou restent obligatoires.
On construit pour un sujet accepté ou un essai, **jamais en modifiant un post qu'il a déjà validé**.

**L'examen des anciens refus**, avant de lui montrer quoi que ce soit. Un seul « oui » : corriger ou jeter.

- Est-ce plus mou que l'original : suspense, relance, question au lecteur pour amener un fait ? (« plus impactant et efficace » avant)
- Le Reel tremble, balaie ou montre des écrans dessinés ? (« trop AI et pas assez humain »)
- La première image est banale ou laide ?
- Du papier découpé ou un collage ? (« je vois pas l'intérêt, je trouve ça nul »)
- La couverture est chargée ou floue ?
- Un terme technique est traduit ou expliqué à côté ?
- Le sujet n'ouvre aucun débat ? (« subtil mais polémique »)
- Une phrase est plus forte que la source ?
- Texte de voix ou titre : lu à voix haute d'une traite, un ami le dirait-il comme ça ? Le plus fort est-il dans la première phrase, avec une personne dedans ? Chaque phrase appelle-t-elle la suivante ?
- Une autre leçon de `lessons.md` est oubliée ?

Ajouter une ligne ici à chaque nouveau refus qui pourrait se répéter.

### Reels : un « dopamine shot »

Mots de l'utilisateur, 22/12/2026. Lecture de Claude, à corriger s'il précise :

- La première image surprend sans le son : un geste, un objet étrange ou un ordre simple. Pas de logo ni de nom d'IA en ouverture.
- Une récompense toutes les 2 à 3 secondes : un chiffre, une preuve, un retournement. Aucun plan ne répète le précédent.
- Coupes franches, un nouveau plan toutes les 1 à 2 s, vraies vidéos et photos plein écran.
- L'intensité vient des images et du rythme, jamais d'un fait gonflé.

### Boîte à outils des Reels

« C'est pas pour tous les Reels forcément, mais au moins tu sais que tu as ça comme outil » (utilisateur, 22/12/2026).
Choisir **un à trois outils** selon le sujet, jamais tous par réflexe, et varier d'un Reel à l'autre. Un sujet qui n'en demande aucun s'en passe.

| Outil | Quand s'en servir |
|---|---|
| Donner un ordre (« Regarde ce pouce ») | Il y a vraiment quelque chose à voir dans l'image |
| Objet étrange et bandeau simple | L'image surprend déjà, le texte dit en une phrase ce que c'est |
| Pointillés autour de la preuve | Un geste, un mot ou un détail prouve l'info : pour souligner |
| Deux moitiés face à face (le vrai et l'IA, toi et la machine) | Pour la polémique : deux positions ou deux images qui s'opposent |
| Visage connu | Seulement si la personne est liée à l'info, en vraie photo. Pas de « terrifiant » si la source ne le dit pas |
| Retournement au milieu (« Mais ça ne suffit pas ») | La source donne une vraie suite au premier conseil. Vers 6 ou 7 s |
| Scène vécue (la table de Noël, le message à 3 h) | Le sujet touche un moment que tout le monde connaît : le montrer, pas l'expliquer |
| Première réponse avant 10 s | Le Reel promet un geste, un prix ou un exemple. Rien de vide au milieu : ni « enregistre la vidéo », ni alerte de plus |
| Repère toujours écrit (numéro, titre fixe) | Il y a plusieurs étapes ou exemples |
| Carte de fin de 2 s (nom, promesse, « abonne-toi ») | L'histoire est finie. Sans parole, jamais à la place de la conclusion |
| La télé jaune (personnage) | Une réaction aide à comprendre l'info. Elle change de tête selon le moment |
| Partir de l'argent ou de l'appareil, puis amener l'IA | Au choix du sujet : ce que le spectateur paie ou tient en main |

Chaque idée gardée dans un prochain tableau s'ajoute ici, chaque idée refusée va dans l'examen.

## 5. Tester

- **Un seul changement important par test**, pour savoir ce qui a joué. Ne pas casser un test déjà en cours (styles, appel de fin).
- Publication seulement après « valider ». Puis `python scripts/vision_board.py tested <tableau> <n°> <slug>`, et le résultat quand les chiffres arrivent.
- Comparer à la médiane de nos posts du même format. Moins de 5 posts : un indice, pas une preuve.
- Une idée devient une règle de `carrousel-hexa` ou de la section Reels quand l'utilisateur l'approuve sur un vrai post ou que nos chiffres la confirment.
  12 règles d'écriture au plus : fusionner ou remplacer. Ce que l'utilisateur refuse sort, même avec de bons chiffres ailleurs.

## 6. Clôture

1. `style_watch.md` : une section datée en tête (thème, idées gardées et refusées, liens, ce qu'on ne reprend pas).
2. `lessons.md` : ses réactions, mot pour mot, avec la règle qui en découle.
3. `python scripts/ig_watch.py seen <liens étudiés>`.
4. Bilan court dans le fil : ce qu'il a gardé, ce qui est construit, la faiblesse trouvée et le thème conseillé pour le prochain tableau.
5. Les modèles de `templates/` ne changent qu'avec son accord.
6. Committer sur une branche et ouvrir une pull request. Jamais `data/watch/`, ni une capture d'un autre compte.
