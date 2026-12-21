"""Veille Instagram : carrousels récents de comptes de référence, classés par performance.

API officielle (doc Meta « Business Discovery », vérifiée en déc. 2026), hôte graph.facebook.com :
  GET /<IG_USER_ID>?fields=business_discovery.username(<compte>){followers_count,media.limit(N){...}}
  - marche pour les comptes publics Créateur ou Entreprise (pas les comptes perso) ;
  - renvoie légende, type, likes, commentaires, date, lien, et l'image de chaque slide (children.media_url).
Recherche par hashtag (--hashtags) : au plus 30 hashtags différents par 7 jours, compte compris.

Ce qui est téléchargé reste dans data/watch/ (ignoré par Git) : c'est de l'inspiration, on ne republie
ni les textes ni les images des autres.

Usage :
  python scripts/ig_watch.py run --minutes 10                 comptes de data/watch_accounts.txt
  python scripts/ig_watch.py run --minutes 10 --accounts a,b  comptes donnés
  python scripts/ig_watch.py run --minutes 10 --hashtags ia,intelligenceartificielle
Sortie : data/watch/AAAA-MM-JJ-HHhMM/rapport.md, posts.json, et une planche par carrousel retenu.
"""
import argparse
import json
import statistics
import sys
import time
from datetime import datetime
from io import BytesIO
from pathlib import Path
from urllib.parse import urlparse

from common import DATA, env, ig_request

ACCOUNTS_FILE = DATA / "watch_accounts.txt"
OUT_ROOT = DATA / "watch"
MEDIA_FIELDS = ("id,media_type,caption,like_count,comments_count,timestamp,permalink,"
                "children{media_type,media_url}")


def load_accounts(arg):
    if arg:
        return [a.strip().lstrip("@") for a in arg.split(",") if a.strip()]
    if not ACCOUNTS_FILE.exists():
        raise SystemExit(f"Aucun compte : remplir {ACCOUNTS_FILE} (un nom par ligne) ou passer --accounts.")
    lines = ACCOUNTS_FILE.read_text(encoding="utf-8").splitlines()
    return [l.split("#")[0].strip().lstrip("@") for l in lines if l.split("#")[0].strip()]


def fetch_account(username, per_account):
    fields = (f"business_discovery.username({username})"
              f"{{username,followers_count,media.limit({per_account}){{{MEDIA_FIELDS}}}}}")
    bd = ig_request("GET", env("IG_USER_ID"), params={"fields": fields})["business_discovery"]
    posts = bd.get("media", {}).get("data", [])
    for p in posts:
        p["account"] = bd.get("username", username)
        p["followers"] = bd.get("followers_count")
    return posts


def fetch_hashtag(tag, per_tag):
    ig_id = env("IG_USER_ID")
    found = ig_request("GET", "ig_hashtag_search", params={"user_id": ig_id, "q": tag}).get("data", [])
    if not found:
        return []
    res = ig_request("GET", f"{found[0]['id']}/top_media",
                     params={"user_id": ig_id, "fields": MEDIA_FIELDS, "limit": min(per_tag, 50)})
    posts = res.get("data", [])
    for p in posts:
        p["account"] = f"#{tag}"
        p["followers"] = None
    return posts


def engagement(p):
    return (p.get("like_count") or 0) + 3 * (p.get("comments_count") or 0)  # un commentaire vaut plus qu'un like


def score(posts):
    """Performance relative : engagement du post / engagement médian de sa source (compte ou hashtag)."""
    by_src = {}
    for p in posts:
        by_src.setdefault(p["account"], []).append(engagement(p))
    for p in posts:
        med = statistics.median(by_src[p["account"]]) or 1
        p["engagement"] = engagement(p)
        p["ratio"] = round(engagement(p) / med, 2)
    return posts


def download_slides(post, folder, blocked):
    """Télécharge les slides d'un carrousel et en fait une planche. Renvoie le chemin de la planche ou None."""
    import requests
    from PIL import Image

    imgs = []
    for k, child in enumerate(post.get("children", {}).get("data", []), 1):
        url = child.get("media_url")
        if not url or child.get("media_type") != "IMAGE":
            continue
        try:
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            img = Image.open(BytesIO(r.content)).convert("RGB")
        except Exception:
            blocked.add(urlparse(url).hostname)
            continue
        img.save(folder / f"{post['id']}_{k:02d}.jpg", quality=88)
        imgs.append(img)
    if not imgs:
        return None
    tw, th, cols = 270, 338, min(5, len(imgs))
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 8, rows * th + (rows + 1) * 8), (30, 30, 30))
    for k, img in enumerate(imgs):
        sheet.paste(img.resize((tw, th)), (8 + (k % cols) * (tw + 8), 8 + (k // cols) * (th + 8)))
    path = folder / f"planche_{post['account'].strip('#')}_{post['id']}.jpg"
    sheet.save(path, quality=85)
    return path


def first_line(caption):
    line = (caption or "").strip().split("\n")[0]
    return (line[:110] + "…") if len(line) > 110 else line


def cmd_run(a):
    deadline = time.time() + a.minutes * 60
    out = OUT_ROOT / datetime.now().strftime("%Y-%m-%d-%Hh%M")
    out.mkdir(parents=True, exist_ok=True)
    sources = [("compte", u) for u in load_accounts(a.accounts)]
    sources += [("hashtag", t.strip().lstrip("#")) for t in (a.hashtags or "").split(",") if t.strip()]

    posts, errors = [], []
    for kind, name in sources:
        if time.time() > deadline:
            errors.append(f"temps écoulé avant {name}")
            break
        try:
            got = fetch_account(name, a.per_account) if kind == "compte" else fetch_hashtag(name, a.per_account)
            posts += got
            print(f"{name} : {len(got)} posts")
        except RuntimeError as e:
            errors.append(f"{name} : {str(e)[:160]}")
            print(f"{name} : erreur (compte perso, inexistant ou limite atteinte)")

    carousels = [p for p in score(posts) if p.get("media_type") == "CAROUSEL_ALBUM"]
    carousels.sort(key=lambda p: p["ratio"], reverse=True)

    blocked = set()
    for p in carousels[: a.top]:
        if time.time() > deadline:
            break
        sheet = download_slides(p, out, blocked)
        kids = p.get("children", {}).get("data", [])
        only_video = kids and all(c.get("media_type") == "VIDEO" for c in kids)
        p["planche"] = sheet.name if sheet else ("(slides vidéo)" if only_video else "")

    (out / "posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# Veille Instagram du {datetime.now():%d/%m/%Y %H:%M}", "",
             f"{len(posts)} posts lus, dont {len(carousels)} carrousels, sur {len(sources)} sources.",
             "Classement : engagement (likes + 3 × commentaires) rapporté à la médiane de la source.", "",
             "| # | Source | Date | Slides | Likes | Comm. | × médiane | Accroche (1re ligne de légende) | Planche | Lien |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for i, p in enumerate(carousels[: a.top], 1):
        n = len(p.get("children", {}).get("data", []))
        hook = first_line(p.get("caption")).replace("|", "/")
        lines.append(f"| {i} | {p['account']} | {p['timestamp'][:10]} | {n} | {p.get('like_count', '')} | "
                     f"{p.get('comments_count', '')} | {p['ratio']} | {hook} | {p.get('planche', '')} | {p.get('permalink', '')} |")
    if blocked:
        lines += ["", "Images non téléchargées : hôte(s) bloqué(s) par le réseau de la session : "
                  + ", ".join(sorted(h for h in blocked if h))]
    if errors:
        lines += ["", "Erreurs :"] + [f"- {e}" for e in errors]
    (out / "rapport.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Rapport : {out / 'rapport.md'}")
    if blocked:
        print("Images bloquées par le réseau :", ", ".join(sorted(h for h in blocked if h)))
    return 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("run")
    s.add_argument("--minutes", type=float, default=5, help="budget de collecte, en minutes")
    s.add_argument("--accounts", help="comptes séparés par des virgules (sinon data/watch_accounts.txt)")
    s.add_argument("--hashtags", help="hashtags séparés par des virgules (30 max par 7 jours)")
    s.add_argument("--per-account", type=int, default=25, help="posts lus par compte")
    s.add_argument("--top", type=int, default=8, help="carrousels gardés et téléchargés")
    s.set_defaults(f=cmd_run)
    a = ap.parse_args()
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
