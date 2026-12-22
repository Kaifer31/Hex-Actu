"""Publication d'un carrousel via l'API officielle d'Instagram (Instagram API with Unified Login, graph.facebook.com).

Étapes (doc Meta « Content Publishing », vérifiée en déc. 2026) :
  1. POST /<IG_ID>/media  image_url=<URL publique JPEG>, is_carousel_item=true   (une fois par slide, max 10)
  2. POST /<IG_ID>/media  media_type=CAROUSEL, children=<ids séparés par des virgules>, caption, [is_ai_generated=true]
  3. GET  /<CONTAINER_ID>?fields=status_code   jusqu'à FINISHED (max ~5 min)
  4. POST /<IG_ID>/media_publish  creation_id=<id du carrousel>
Limite : GET /<IG_ID>/content_publishing_limit (la doc cite 50 ou 100 posts par 24 h selon les sections : TODO vérifier).

Les images doivent être accessibles à une URL publique au moment de la publication :
PUBLIC_MEDIA_BASE_URL + /<slug>/<NN>.jpg. Voir README (GitHub Pages, Cloudflare R2...).
Le script copie les JPEG dans PUBLIC_MEDIA_DIR si défini (dossier synchronisé avec l'hébergement).

Usage :
  python scripts/ig_publish.py --find-account          trouve IG_USER_ID via une Page Facebook (Facebook Login seulement)
  python scripts/ig_publish.py --check                 vérifie la configuration (sans rien publier)
  python scripts/ig_publish.py posts/<slug> --dry-run   liste les problèmes, ne publie rien
  python scripts/ig_publish.py posts/<slug>            publie (uniquement après « valider »)
"""
import argparse
import json
import re
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

from common import API_BASE, DATA, account, ig_request, env, read_csv, append_csv
import fact_gate
import tracker

LEDGER = DATA / "ledger.csv"
LEDGER_FIELDS = ["slug", "step", "container_id", "media_id", "at"]
MAX_PER_DAY = 5
MIN_GAP_H = 3
QUIET_START, QUIET_END = 23, 7  # heure de Paris, fixée dans common.py


def problems(post: Path, require_validated=True):
    out = []
    jpgs = sorted((post / "export").glob("[0-9][0-9].jpg"))
    if not 2 <= len(jpgs) <= 10:
        out.append(f"{len(jpgs)} slides JPEG (il en faut 2 à 10, lancer render.py)")
    caption = post / "caption.txt"
    if not caption.exists() or not caption.read_text(encoding="utf-8").strip():
        out.append("caption.txt manquant ou vide")
    elif len(caption.read_text(encoding="utf-8")) > 2200:
        out.append("légende de plus de 2 200 caractères")
    elif caption.read_text(encoding="utf-8").count("#") > 0:
        out.append("hashtag dans la légende (essai sans hashtag depuis le 22/12/2026)")
    report = post / "export" / "render_report.json"
    if report.exists() and json.loads(report.read_text(encoding="utf-8")):
        out.append("render.py a signalé des débordements")
    if not (post / "facts.md").exists():
        out.append("facts.md manquant (fact-check obligatoire)")
    out += fact_gate.gate_problems(post)
    row = tracker.find(tracker.load(), post.name)
    if not row:
        out.append("post absent du suivi")
    elif require_validated and row.get("status") != "Validé":
        out.append(f"statut « {row.get('status')} » : seul un post « Validé » peut être publié")
    if any(r["slug"] == post.name and r["step"] == "published" for r in read_csv(LEDGER)):
        out.append("déjà publié selon ledger.csv")
    out += cta_problems(post, (row or {}).get("cta"))
    out += style_problems(post, (row or {}).get("style"))
    dm = post / "dm.json"
    if dm.exists():
        spec = json.loads(dm.read_text(encoding="utf-8"))
        for k in ("keyword", "url", "message"):
            if not spec.get(k):
                out.append(f"dm.json : champ {k} manquant")
    return out, jpgs


def cta_problems(post, cta):
    """La légende et les slides doivent porter la version attribuée par `tracker.py cta`, et elle seule."""
    if not cta:
        return []
    out = []
    for name in ("caption.txt", "slides.html"):
        path = post / name
        text = path.read_text(encoding="utf-8") if path.exists() else ""
        if name == "slides.html":  # dernière slide seulement, sans les commentaires du modèle
            text = re.sub(r"(?s)<!--.*?-->", "", text).rpartition("<section")[2]
        text = re.sub(r"\s+", " ", text.replace("&nbsp;", " ")).lower()
        share, comment = "envoyez ce post" in text, "en commentaire" in text
        if (share, comment) != (cta == "partage", cta == "commentaire"):
            out.append(f"{name} : l'appel de fin doit être « {cta} » seulement (test de l'appel au partage)")
    return out


def style_problems(post, style):
    """Les slides doivent utiliser le style attribué par `tracker.py cta` (classe du <body>)."""
    path = post / "slides.html"
    if not style or not path.exists():
        return []
    found = re.search(r'<body[^>]*class="[^"]*\bstyle-(\w+)', path.read_text(encoding="utf-8"))
    used = found.group(1) if found else "actuel"
    return [] if used == style else [f"slides.html : style « {used} » au lieu de « {style} » (test des styles)"]


def replaced_problem(old_slug):
    """Un post de remplacement ne part que si l'ancien n'est plus en ligne."""
    row = tracker.find(tracker.load(), old_slug)
    if not row or not row.get("media_id"):
        return f"post remplacé introuvable dans le suivi : {old_slug}"
    recent = ig_request("GET", f"{env('IG_USER_ID')}/media", params={"fields": "id", "limit": 50}).get("data", [])
    if any(m["id"] == row["media_id"] for m in recent):
        return f"l'ancien post est encore en ligne : le supprimer dans l'appli ({row.get('instagram_url')})"
    return None


def cadence_problems(replaces=None, derog=None):
    """replaces : slug du post supprimé que celui-ci remplace, ignoré pour l'écart de 3 h.
    derog : dérogation demandée par l'utilisateur pour ce post seulement (meta.json, "derogation") :
    {"mots": ses mots exacts, "ecart_min": 30, "nuit": true, "jusqua": date et heure limites}. Le plafond par jour reste."""
    now = datetime.now()
    if not (derog and derog.get("mots") and derog.get("jusqua") and now < datetime.fromisoformat(derog["jusqua"])):
        derog = {}
    gap_min = max(30, derog.get("ecart_min", MIN_GAP_H * 60))
    out = []
    if (now.hour >= QUIET_START or now.hour < QUIET_END) and not derog.get("nuit"):
        out.append("plage de nuit : pas de publication entre 23 h et 7 h")
    published = [datetime.fromisoformat(r["at"]) for r in read_csv(LEDGER)
                 if r["step"] == "published" and r["slug"] != replaces]
    today = [t for t in published if t.date() == now.date()]
    if len(today) >= MAX_PER_DAY:
        out.append(f"déjà {len(today)} posts aujourd'hui (max {MAX_PER_DAY})")
    if published and (now - max(published)).total_seconds() < gap_min * 60:
        out.append(f"dernier post il y a moins de {gap_min} min")
    return out


def find_account():
    """Liste les Pages Facebook du jeton et le compte Instagram relié à chacune (sans afficher de jeton)."""
    pages = ig_request("GET", "me/accounts", params={"fields": "id,name,instagram_business_account{id,username}"})
    found = False
    for pg in pages.get("data", []):
        iga = pg.get("instagram_business_account")
        if iga:
            found = True
            print(f"Page « {pg.get('name')} » -> @{iga.get('username')} : IG_USER_ID={iga.get('id')}")
        else:
            print(f"Page « {pg.get('name')} » : aucun compte Instagram pro relié")
    if not found:
        print("Aucun compte Instagram trouvé. Relie @hex_actu (compte pro) à une Page Facebook, "
              "et vérifie que le jeton a pages_show_list, pages_read_engagement et instagram_basic.")


def check():
    ig_id = env("IG_USER_ID")
    env("IG_ACCESS_TOKEN")
    base = env("PUBLIC_MEDIA_BASE_URL")
    print(f"API : {API_BASE}")
    print(f"IG_USER_ID présent, jeton présent (non affiché), médias publics : {base}")
    me = account("username,followers_count")
    print(f"Compte connecté : @{me.get('username')} ({me.get('followers_count')} abonnés)")
    lim = ig_request("GET", f"{ig_id}/content_publishing_limit", params={"fields": "config,quota_usage"})
    print(f"Quota de publication : {lim}")  # TODO : vérifier les champs exacts renvoyés


def wait_finished(container_id, timeout=300):
    start = time.time()
    while time.time() - start < timeout:
        st = ig_request("GET", container_id, params={"fields": "status_code"}).get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Conteneur {container_id} : {st}")
        time.sleep(20)
    raise RuntimeError(f"Conteneur {container_id} pas prêt après {timeout} s")


def already_live(caption_start):
    """Vérifie si un post récent a la même légende (cas d'un essai qui a abouti malgré une erreur)."""
    ig_id = env("IG_USER_ID")
    recent = ig_request("GET", f"{ig_id}/media", params={"fields": "id,caption,permalink,timestamp", "limit": 10})
    for m in recent.get("data", []):
        if (m.get("caption") or "").startswith(caption_start):
            return m
    return None


def publish(post: Path):
    ig_id = env("IG_USER_ID")
    base = env("PUBLIC_MEDIA_BASE_URL").rstrip("/")
    issues, jpgs = problems(post)
    meta_path = post / "meta.json"
    meta0 = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    old = meta0.get("replaces")
    issues += cadence_problems(old, meta0.get("derogation"))
    if old and not issues:
        issues += [p for p in [replaced_problem(old)] if p]
    if issues:
        print("Publication refusée :")
        for i in issues:
            print(f"  - {i}")
        return 1

    public_dir = env("PUBLIC_MEDIA_DIR", required=False)
    if public_dir:
        dest = Path(public_dir) / post.name
        dest.mkdir(parents=True, exist_ok=True)
        for j in jpgs:
            shutil.copy2(j, dest / j.name)
        print(f"JPEG copiés dans {dest} : vérifier que l'hébergement est à jour avant de continuer.")
        # TODO : selon l'hébergement choisi, ajouter ici le git push ou l'envoi vers R2, puis attendre la mise en ligne.

    caption = (post / "caption.txt").read_text(encoding="utf-8").strip()
    meta = json.loads((post / "meta.json").read_text(encoding="utf-8")) if (post / "meta.json").exists() else {}

    for attempt in range(1, 4):  # 3 tentatives sur environ 6 minutes
        try:
            live = already_live(caption[:80])
            if live:
                print(f"Déjà en ligne : {live.get('permalink')}")
                media_id = live["id"]
                break
            children = []
            for j in jpgs:
                c = ig_request("POST", f"{ig_id}/media",
                               params={"image_url": f"{base}/{post.name}/{j.name}", "is_carousel_item": "true"})
                children.append(c["id"])
            params = {"media_type": "CAROUSEL", "children": ",".join(children), "caption": caption}
            if meta.get("ai_generated"):
                params["is_ai_generated"] = "true"  # sur le conteneur carrousel uniquement
            carousel = ig_request("POST", f"{ig_id}/media", params=params)
            append_csv(LEDGER, {"slug": post.name, "step": "container", "container_id": carousel["id"],
                                "at": datetime.now().isoformat(timespec="seconds")}, LEDGER_FIELDS)
            wait_finished(carousel["id"])
            media_id = ig_request("POST", f"{ig_id}/media_publish", params={"creation_id": carousel["id"]})["id"]
            break
        except RuntimeError as e:
            print(f"Tentative {attempt} échouée : {e}")
            if attempt == 3:
                return 1
            time.sleep(120)

    info = ig_request("GET", media_id, params={"fields": "permalink,timestamp"})
    me = account("followers_count")
    append_csv(LEDGER, {"slug": post.name, "step": "published", "media_id": media_id,
                        "at": datetime.now().isoformat(timespec="seconds")}, LEDGER_FIELDS)
    tracker.cmd_set(argparse.Namespace(slug=post.name, pairs=[
        f"media_id={media_id}", f"instagram_url={info.get('permalink','')}",
        f"posted_at={info.get('timestamp','')}", f"followers_at_post={me.get('followers_count','')}"]))
    tracker.cmd_status(argparse.Namespace(slug=post.name, status="Publié"))
    print(f"Publié : {info.get('permalink')}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("post_dir", nargs="?")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--find-account", action="store_true")
    a = ap.parse_args()
    if a.find_account:
        find_account()
        return 0
    if a.check:
        check()
        return 0
    if not a.post_dir:
        ap.error("indiquer posts/<slug>")
    post = Path(a.post_dir)
    if a.dry_run:
        issues, jpgs = problems(post, require_validated=False)
        print(f"{len(jpgs)} slides JPEG trouvées.")
        cad = cadence_problems()
        if cad:
            print("Cadence (info) :", "; ".join(cad))
        if issues:
            print("Problèmes :")
            for i in issues:
                print(f"  - {i}")
            return 1
        print("Essai à blanc OK : prêt à publier après validation.")
        return 0
    return publish(post)


if __name__ == "__main__":
    sys.exit(main())
