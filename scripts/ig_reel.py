"""Publication d'un Reel via l'API officielle d'Instagram.

Étapes (doc Meta « IG User Media », vérifiée le 22/12/2026) :
  1. POST /<IG_ID>/media  media_type=REELS, video_url, cover_url, caption, share_to_feed, [is_ai_generated=true]
  2. GET  /<CONTAINER_ID>?fields=status_code,status   jusqu'à FINISHED
  3. POST /<IG_ID>/media_publish  creation_id=<conteneur>
La vidéo et la couverture doivent être en ligne : PUBLIC_MEDIA_BASE_URL/<slug>/reel.mp4 et couverture.jpg.

Usage :
  python scripts/ig_reel.py posts/<slug> --dry-run   liste les problèmes, ne publie rien
  python scripts/ig_reel.py posts/<slug>             publie (uniquement après « valider »)
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import ig_publish as ig
import tracker
from common import ROOT, account, append_csv, env, ig_request, read_csv

MAX_MB = 300


def problems(post: Path):
    out = []
    media = ROOT / "media" / post.name
    video = media / "reel.mp4"
    if not video.exists():
        out.append(f"{video.relative_to(ROOT)} manquant")
    elif video.stat().st_size > MAX_MB * 1024 * 1024:
        out.append(f"vidéo de plus de {MAX_MB} Mo")
    if not (media / "couverture.jpg").exists():
        out.append("couverture.jpg manquante")
    path = post / "caption.txt"
    caption = path.read_text(encoding="utf-8").strip() if path.exists() else ""
    if not caption:
        out.append("caption.txt manquant ou vide")
    if len(caption) > 2200:
        out.append("légende de plus de 2 200 caractères")
    if "#" in caption:
        out.append("hashtag dans la légende")
    if not (post / "facts.md").exists():
        out.append("facts.md manquant (fact-check obligatoire)")
    path = post / "meta.json"
    meta = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
    if "ai_generated" not in meta:
        out.append("meta.json : dire si le Reel contient de l'IA (ai_generated), voix clonée comprise")
    row = tracker.find(tracker.load(), post.name)
    if not row:
        out.append("Reel absent du suivi")
    elif row.get("status") != "Validé":
        out.append(f"statut « {row.get('status')} » : seul un Reel « Validé » peut être publié")
    if any(r["slug"] == post.name and r["step"] == "published" for r in read_csv(ig.LEDGER)):
        out.append("déjà publié selon ledger.csv")
    return out + ig.cadence_problems(derog=meta.get("derogation"))


def online(url):
    """Vérifie que le fichier est servi, avant de le donner à Instagram."""
    import requests

    r = requests.head(url, timeout=30, allow_redirects=True)
    return r.status_code == 200


def log(slug, step, **ids):
    append_csv(ig.LEDGER, {"slug": slug, "step": step, "at": datetime.now().isoformat(timespec="seconds"), **ids},
               ig.LEDGER_FIELDS)


def publish(post: Path):
    issues = problems(post)
    if issues:
        print("Publication refusée :\n" + "\n".join(f"  - {i}" for i in issues))
        return 1
    ig_id = env("IG_USER_ID")
    base = f"{env('PUBLIC_MEDIA_BASE_URL').rstrip('/')}/{post.name}"
    for name in ("reel.mp4", "couverture.jpg"):
        if not online(f"{base}/{name}"):
            print(f"Pas encore en ligne : {base}/{name}")
            return 1
    caption = (post / "caption.txt").read_text(encoding="utf-8").strip()
    meta = json.loads((post / "meta.json").read_text(encoding="utf-8"))

    # Un essai précédent a pu aboutir malgré une erreur : ne jamais publier deux fois.
    # meta.json « republie » : media_id de l'ancien Reel, resté en ligne avec la même légende. L'API renvoie
    # les plus récents d'abord : si la copie est déjà partie, c'est elle qui est trouvée, pas l'ancien.
    live = ig.already_live(caption[:60])
    if live and live["id"] != meta.get("republie"):
        media_id = live["id"]
    else:
        params = {"media_type": "REELS", "video_url": f"{base}/reel.mp4", "cover_url": f"{base}/couverture.jpg",
                  "caption": caption, "share_to_feed": "true"}
        if meta["ai_generated"]:
            params["is_ai_generated"] = "true"
        container = ig_request("POST", f"{ig_id}/media", params=params)["id"]
        log(post.name, "container", container_id=container)
        ig.wait_finished(container, timeout=600)
        media_id = ig_request("POST", f"{ig_id}/media_publish", params={"creation_id": container})["id"]

    log(post.name, "published", media_id=media_id)
    info = ig_request("GET", media_id, params={"fields": "permalink,timestamp"})
    me = account("followers_count")
    tracker.cmd_set(argparse.Namespace(slug=post.name, pairs=[
        f"media_id={media_id}", f"instagram_url={info.get('permalink', '')}",
        f"posted_at={info.get('timestamp', '')}", f"followers_at_post={me.get('followers_count', '')}"]))
    tracker.cmd_status(argparse.Namespace(slug=post.name, status="Publié"))
    print(f"Publié : {info.get('permalink')}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("post_dir")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    post = Path(a.post_dir)
    if a.dry_run:
        issues = problems(post)
        print("\n".join(f"  - {i}" for i in issues) or "Essai à blanc OK : prêt à publier.")
        return 1 if issues else 0
    return publish(post)


if __name__ == "__main__":
    sys.exit(main())
