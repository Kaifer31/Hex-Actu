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
  python scripts/ig_watch.py run --minutes 3 --ai-only --max-per-account 2 --top 10   (entraînement)
  python scripts/ig_watch.py seen <lien> <lien>               ne plus les proposer
Sortie : data/watch/AAAA-MM-JJ-HHhMM/rapport.md, posts.json, et une planche par carrousel retenu.
"""
import argparse
import json
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from io import BytesIO
from pathlib import Path
from urllib.parse import urlparse

from common import DATA, env, ig_request

ACCOUNTS_FILE = DATA / "watch_accounts.txt"
OUT_ROOT = DATA / "watch"
MEDIA_FIELDS = ("id,media_type,caption,like_count,comments_count,timestamp,permalink,"
                "children{media_type,media_url,thumbnail_url}")
SEEN = DATA / "style_seen.txt"  # liens des carrousels déjà étudiés (un par ligne), versionné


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
    from PIL import Image, ImageDraw

    imgs = []
    for k, child in enumerate(post.get("children", {}).get("data", []), 1):
        video = child.get("media_type") == "VIDEO"  # slide vidéo : on garde sa miniature
        url = child.get("thumbnail_url") if video else child.get("media_url")
        if not url:
            continue
        try:
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            img = Image.open(BytesIO(r.content)).convert("RGB")
        except Exception:
            blocked.add(urlparse(url).hostname)
            continue
        img.save(folder / f"{post['id']}_{k:02d}.jpg", quality=88)
        imgs.append((k, video, img))
    if not imgs:
        return None
    tw, th, cols = 380, 475, min(4, len(imgs))
    rows = (len(imgs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw + (cols + 1) * 8, rows * th + (rows + 1) * 8), (30, 30, 30))
    draw = ImageDraw.Draw(sheet)
    for i, (k, video, img) in enumerate(imgs):
        x, y = 8 + (i % cols) * (tw + 8), 8 + (i // cols) * (th + 8)
        sheet.paste(img.resize((tw, th)), (x, y))
        label = f"{k} video" if video else str(k)
        draw.rectangle((x, y, x + 10 + 7 * len(label), y + 16), fill=(255, 210, 63))
        draw.text((x + 5, y + 2), label, fill=(0, 0, 0))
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

    def fetch(src):
        kind, name = src
        if time.time() > deadline:
            return name, None, "temps écoulé"
        try:
            return name, (fetch_account if kind == "compte" else fetch_hashtag)(name, a.per_account), None
        except RuntimeError as e:
            return name, None, str(e)[:160]

    with ThreadPoolExecutor(4) as ex:
        for name, got, err in ex.map(fetch, sources):
            if err:
                errors.append(f"{name} : {err}")
                print(f"{name} : erreur (compte perso, inexistant, limite atteinte ou temps écoulé)")
            else:
                posts += got
                print(f"{name} : {len(got)} posts")

    carousels = [p for p in score(posts) if p.get("media_type") == "CAROUSEL_ALBUM"]
    n_all = len(carousels)
    if a.ai_only:
        from competitors import TOPIC  # ici pour éviter un import circulaire
        carousels = [p for p in carousels if TOPIC.search(p.get("caption") or "")]
    seen = set(SEEN.read_text(encoding="utf-8").split()) if SEEN.exists() else set()
    if not a.again:
        carousels = [p for p in carousels if p.get("permalink") not in seen]
    carousels.sort(key=lambda p: p["ratio"], reverse=True)
    if a.max_per_account:  # varier les comptes : une leçon doit se vérifier chez plusieurs
        kept, count = [], {}
        for p in carousels:
            count[p["account"]] = count.get(p["account"], 0) + 1
            if count[p["account"]] <= a.max_per_account:
                kept.append(p)
        carousels = kept
    top = carousels[: a.top]

    blocked = set()

    def sheet_of(p):
        return download_slides(p, out, blocked) if time.time() < deadline else None

    with ThreadPoolExecutor(4) as ex:
        for p, sheet in zip(top, ex.map(sheet_of, top)):
            p["planche"] = sheet.name if sheet else ""

    (out / "posts.json").write_text(json.dumps(posts, ensure_ascii=False, indent=1), encoding="utf-8")
    lines = [f"# Veille Instagram du {datetime.now():%d/%m/%Y %H:%M}", "",
             f"{len(posts)} posts lus, dont {n_all} carrousels, sur {len(sources)} sources.",
             "Classement : engagement (likes + 3 × commentaires) rapporté à la médiane de la source.", "",
             "| # | Source | Date | Slides | Likes | Comm. | × médiane | Accroche (1re ligne de légende) | Planche | Lien |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for i, p in enumerate(top, 1):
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


def cmd_seen(a):
    old = SEEN.read_text(encoding="utf-8").split() if SEEN.exists() else []
    SEEN.write_text("\n".join(dict.fromkeys(old + a.links)) + "\n", encoding="utf-8")
    print(f"{len(a.links)} carrousel(s) marqué(s) comme étudié(s)")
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
    s.add_argument("--ai-only", action="store_true", help="garder seulement les carrousels dont la légende parle d'IA")
    s.add_argument("--max-per-account", type=int, default=0, help="carrousels gardés par compte (0 = sans limite)")
    s.add_argument("--again", action="store_true", help="reprendre aussi les carrousels déjà étudiés")
    s.set_defaults(f=cmd_run)
    m = sub.add_parser("seen", help="marquer des carrousels comme étudiés")
    m.add_argument("links", nargs="+")
    m.set_defaults(f=cmd_seen)
    a = ap.parse_args()
    return a.f(a)


if __name__ == "__main__":
    sys.exit(main())
