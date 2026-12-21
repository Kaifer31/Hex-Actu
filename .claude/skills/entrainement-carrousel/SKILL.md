---
name: entrainement-carrousel
description: Entraînement chronométré pour améliorer les carrousels de @hex_actu (écriture, titres, mise en page, rythme, légende). Étudie les carrousels IA qui surperforment sur Instagram, réécrit un de nos posts, compare avant/après et garde les règles qui marchent. À utiliser dès que l'utilisateur dit « entraîne-toi 15 min », « améliore ton style », « améliore tes carrousels », « travaille ton écriture », « veille 20 min », « veille insta », ou demande de s'inspirer des gros comptes.
---

# Entraînement carrousel

But : que le prochain carrousel soit **visiblement meilleur**. Une séance qui ne produit que des notes est ratée :
elle finit toujours par un avant/après rendu et des règles à jour.
Priorités de l'utilisateur, dans l'ordre : l'**écriture**, puis le **style du carrousel** (mise en page, rythme, images), puis les catégories de posts.

On reprend des **mécanismes** (type d'accroche, structure de phrase, ordre des slides, composition).
Jamais les **contenus** : ni texte traduit ou recopié, ni image reprise (garde-fous de CLAUDE.md).

## 0. Départ

1. `python scripts/chrono.py start <minutes>` (15 si l'utilisateur ne dit rien).
   Relancer `python scripts/chrono.py` à la fin de **chaque tour** et suivre ce qu'il répond. Ne pas s'arrêter avant le dernier
   cinquième du temps, ne pas dépasser. Ne jamais annoncer une durée sans l'avoir lue là.
2. Lire `lessons.md`, `style_watch.md` et les sections « Style visuel », « Ton » et « Écriture » de `.claude/skills/carrousel-hexa/SKILL.md`.
   Les mots de l'utilisateur dans `lessons.md` passent avant tout ce que font les autres comptes.
3. Si nos posts ont des chiffres (`python scripts/ig_insights.py report`), noter lequel a le mieux marché : nos résultats comptent plus que ceux des autres.

## 1. Collecte (moins de 2 min)

```bash
python scripts/ig_watch.py run --minutes 1.5 --ai-only --max-per-account 2 --top 12
```
Donne les carrousels IA qui dépassent le plus la normale de leur compte, avec toutes les slides (miniature pour les vidéos),
sans ceux déjà étudiés. Comptes : `data/watch_accounts.txt`. Sortie : `data/watch/<date>/`.
**Une seule collecte par séance**, et pas de `competitors.py` juste avant ou après : le quota de l'API Instagram est commun à la publication
et aux stats, et 3 collectes d'affilée l'épuisent (« Application request limit reached », 21/12/2026). Dans ce cas, attendre une heure et
travailler sur les planches déjà téléchargées. Pour les tours suivants, puiser dans `posts.json` et les 12 planches de départ.
Trop peu de résultats : quelques nouveaux comptes avec `--accounts`. Ajouter au fichier ceux qui sont lisibles et utiles.
Un post de moins de 24 h est sous-estimé par « × médiane » : le juger à ses likes par heure.

## 2. Un tour (à répéter tant que le chrono dit « continuer »)

Choisir **un seul** thème par tour, celui où nous sommes le plus faibles :
A. phrases des slides · B. titres de couverture · C. mise en page et images · D. rythme et enchaînement · E. légende.

1. **Étudier** 3 à 5 planches et leurs légendes (`posts.json`). Pour chacune : qu'est-ce qui fait passer à la slide suivante ?
   Qu'est-ce que la phrase ajoute à l'image ? Où est le contraste ou la surprise ?
2. **Trouver le mécanisme** : une phrase, vue sur au moins **3 carrousels de 2 comptes différents**. Sinon, c'est une piste, pas une règle.
   Un gros score peut venir du sujet : vérifier que le mécanisme se retrouve sur des sujets différents.
3. **Réécrire** un de nos carrousels avec ce mécanisme, dans `examples/entrainement/AAAA-MM-JJ-<slug>/slides.html`
   (CSS et images appelés depuis `templates/` et `posts/`, sans copie). Partir du dernier post publié, ou d'un sujet accepté.
   Mêmes faits que `facts.md`, aucun fait ajouté. Pour un titre : en écrire 5, garder le meilleur.
4. **Rendre et regarder** : `python scripts/render.py <dossier> --contact`, puis ouvrir les slides.
5. **Juger** avec la grille ci-dessous, avant et après. Si l'après ne gagne pas, recommencer ou abandonner la règle, et le dire.
6. `python scripts/ig_watch.py seen <liens étudiés>`, puis `python scripts/chrono.py`.

### Grille (0 ou 1 par ligne)

- Lue seule, la couverture donne envie d'ouvrir et dit de quoi on parle.
- La slide 2 apporte un fait fort, pas du contexte.
- Chaque phrase dit quelque chose que l'image ne dit pas.
- Chaque slide laisse une raison de passer à la suivante.
- Il y a au moins un contraste chiffré ou concret.
- Au moins une slide parle du lecteur.
- Lu à voix haute, ça sonne comme quelqu'un qui raconte, pas comme une dépêche ni une traduction.
- Rien n'est plus fort que la source, et aucune slide n'en contredit une autre.
- Chaque slide se lit en 3 secondes sur un téléphone.
- Les règles de `lessons.md` sont respectées (termes techniques en anglais, pas d'explication à côté, pas d'argot).

## 3. Clôture (dernier cinquième du temps)

1. **Règles d'écriture** : mettre à jour la section « Écriture » de la skill `carrousel-hexa`, directement.
   3 nouvelles règles au plus par séance, marquées « (à l'essai, JJ/MM) ». Remplacer ou fusionner plutôt qu'empiler : 12 règles au plus.
   Une règle passe de « à l'essai » à acquise quand l'utilisateur l'approuve ou quand nos chiffres la confirment ; elle sort si l'un des deux la contredit.
2. **Mise en page** (`templates/`) : ne pas la modifier seul. Montrer l'avant/après et attendre l'accord.
3. `style_watch.md` : une section datée en tête (ce qui marche avec liens, mécanismes, pistes non confirmées, ce qu'on ne reprend pas).
4. Images IA : si une idée en demande une, la lister pour l'utilisateur, ne pas la générer.
5. Planche : `python scripts/before_after.py <avant> <après> --out examples/entrainement/<dossier>/avant-apres.jpg`. L'envoyer à l'utilisateur.
6. Committer et pousser sur `main` (jamais `data/watch/`).

## 4. Bilan à l'utilisateur

Court : la planche avant/après, 3 choses apprises (avec un exemple de phrase avant → après), ce qui est déjà appliqué,
ce qui attend son accord, le temps réellement passé. Finir par une question sur l'avant/après.
Sa réaction va dans `lessons.md` avec ses mots exacts : c'est elle qui tranche.
