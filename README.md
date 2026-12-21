# @hexa.actu — kit Claude Code

Compte Instagram de carrousels d'actu IA en français, construit et publié par Claude Code via l'API officielle d'Instagram. Rien n'est publié sans ta validation.

## Comment tu l'utilises au quotidien

- **Tu as un sujet** : dans Claude Code, écris `make: <lien, post ou sujet>`. Claude construit le carrousel et te le montre.
- **Tu veux des idées** : écris `propose` (ou laisse la routine le faire toutes les 4 h). Claude t'envoie une liste dans `proposals/` : titre, angle, format, score sur 25, source. Tu réponds oui ou non par numéro. Seuls les « oui » sont construits.
- **Validation, dans les deux cas** : Claude te montre la couverture, l'aperçu et la légende. Tu réponds `valider <slug>` ou tu donnes tes modifs. Il corrige, note la leçon, et ne publie qu'après « valider ».

## Mise en place pas à pas

### 1. Ce que tu fais toi-même

1. **Compte Instagram** : crée `@hexa.actu`, passe-le en compte professionnel (Créateur ou Entreprise). L'API ne marche pas sur un compte perso.
2. **Compte développeur Meta** : sur developers.facebook.com, inscris-toi avec ton compte Facebook.
3. **Appli Meta** : « Créer une appli », type **Business**. Ajoute le produit **Instagram**, configuration **« API with Facebook login »**. Le compte @hexa.actu doit être relié à une **Page Facebook**.
4. **Permissions** à cocher : `instagram_basic`, `instagram_content_publish`, `instagram_manage_comments`, `instagram_manage_messages`, `instagram_manage_insights`, `pages_show_list`, `pages_read_engagement`.
5. **Rôle** : dans l'appli, ajoute ton compte Instagram comme testeur (Rôles de l'appli), et accepte l'invitation dans Instagram (Paramètres > Applis et sites web).
6. **Jeton** : génère un jeton Facebook (il commence par `EAA`) avec les permissions ci-dessus, de préférence longue durée (environ 60 jours). Puis lance `python scripts/ig_publish.py --find-account` pour obtenir l'identifiant du compte (IG_USER_ID). Les scripts appellent `graph.facebook.com` ; avec un jeton Instagram (`IGAA`), mets `IG_API_HOST=graph.instagram.com` dans `.env`.
7. **Hébergement public des images** : Instagram télécharge les slides depuis une URL publique, en JPEG. Le plus simple et gratuit : un dépôt GitHub public `hexa-media` avec GitHub Pages activé. Mets son adresse dans `PUBLIC_MEDIA_BASE_URL` et le chemin du dossier local dans `PUBLIC_MEDIA_DIR`. Alternative : Cloudflare R2.
8. **Optionnel** : clés TwitterAPI.io et Scrape Creators pour la veille.

À vérifier :
- **Mode développement ou validation Meta (App Review)** : pour publier sur ton propre compte, avec ton compte en rôle sur l'appli, le mode développement suffit en général. Pour la messagerie (DM) et certaines statistiques, Meta peut demander l'accès avancé et une validation de l'appli, qui prend quelques jours. À confirmer dans le tableau de bord de l'appli au moment de la mise en place.
- **Pas de « porte d'abonnement »** : Blotato demandait de s'abonner avant d'envoyer le lien. L'API officielle permet une seule réponse privée par commentaire, dans les 7 jours. On envoie donc directement le cadeau, avec une invitation à s'abonner dans le message. Une porte équivalente reste à étudier.
- **Musique** : l'API ne met pas de musique sur un carrousel. Pour un gros post avec musique, publie depuis ton téléphone avec les slides de `export/`.

### 2. Installation

```bash
cp .env.example .env          # puis remplis .env
pip install -r requirements.txt
python -m playwright install chromium
python scripts/ig_publish.py --find-account   # donne IG_USER_ID, à mettre dans .env
python scripts/ig_publish.py --check
```

### 3. Premiers posts (lots 2 à 4 du cahier des charges)

1. `make: <sujet>` trois fois pour tester les modèles. Ajuste `templates/brand.json` et `templates/brand.css` jusqu'à ce que le rendu te plaise.
2. Publie les 5 premiers posts un par un, après `valider`. Chaque correction va dans `lessons.md`.
3. Prépare un premier cadeau (pack de prompts, guide) et teste le DM en commentant depuis ton compte perso.

### 4. Automatisation (lots 5 et 6)

- Programme `routine/PROMPT.md` toutes les 4 h dans Claude Code (tâche programmée).
- Programme `python scripts/ig_comments_dm.py run` toutes les 15 minutes si tu veux des DM rapides.
- Une tâche sur ton ordinateur ne tourne que s'il est allumé. Pour du 24 h sur 24, passe la routine dans le cloud ou sur un petit serveur.
- Option future : webhooks Instagram pour des DM instantanés. Il faut alors un serveur public.

## Arborescence

```
CLAUDE.md                      consignes du projet
.claude/skills/carrousel-hexa/ recette d'un carrousel (make, propose, modif, valider)
templates/                     cadre de marque, modèles de slides
scripts/                       render, ig_publish, ig_comments_dm, ig_insights, tracker, competitors, x_reactions
routine/                       consignes de la routine et de la revue du lundi
proposals/                     listes de sujets proposés, une par passage
posts/<slug>/                  un dossier par post
data/                          suivi, registre, journaux
examples/                      un exemple complet (propositions + carrousel rendu)
lessons.md, growth_log.md      leçons et revues
```

## Commandes utiles

| Commande | Effet |
| --- | --- |
| `python scripts/render.py posts/<slug> --contact` | Slides en PNG/JPEG + planche contact + contrôle de mise en page |
| `python scripts/ig_publish.py posts/<slug> --dry-run` | Liste les problèmes, ne publie rien |
| `python scripts/ig_publish.py posts/<slug>` | Publie un post « Validé » |
| `python scripts/ig_comments_dm.py register posts/<slug>` | Active le DM du post |
| `python scripts/ig_comments_dm.py run` | Envoie les DM aux nouveaux commentaires avec le mot-clé |
| `python scripts/ig_insights.py run` / `report` | Stats 24 h / 7 j, médianes |
| `python scripts/tracker.py list` / `keywords` | Suivi, mots-clés utilisés |
