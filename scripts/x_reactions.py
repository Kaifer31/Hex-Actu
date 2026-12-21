"""Réactions et vidéos d'un post X, via TwitterAPI.io, pour le passage humour et preuves.

Clé : TWITTERAPI_KEY (variable de l'environnement ou .env). Sans clé, le script le dit et s'arrête.
Usage :
    python scripts/x_reactions.py <url_ou_id_du_tweet> --out posts/<slug>/reactions.json [--videos posts/<slug>/assets]

Ce qu'il récupère (endpoints vérifiés dans la doc TwitterAPI.io, déc. 2026) :
- le post lui-même : GET /twitter/tweets?tweet_ids=<id> (texte, auteur, compteurs, médias) ;
- les meilleures réponses : GET /twitter/tweet/replies/v2?tweetId=<id>&queryType=Likes ;
- les citations : GET /twitter/tweet/quotes?tweetId=<id>, triées ici par likes ;
- avec --videos : télécharge chaque vidéo du post (meilleur débit MP4). Le site des vidéos (video.twimg.com)
  doit être autorisé dans le réseau de l'environnement.
Le tout est classé par likes dans reactions.json, avec l'URL de chaque post pour la capture.
Rappel : une réaction est une preuve à commenter, jamais une source de fait. Les compteurs s'écrivent
comme un minimum (« plus de 550 likes »).
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

BASE = "https://api.twitterapi.io/twitter"
PAGES = 2  # 20 éléments par page : 40 réponses et 40 citations au plus


def get(session, path, **params):
    r = session.get(f"{BASE}/{path}", params=params, timeout=60)
    if r.status_code >= 400:
        raise RuntimeError(f"{path} : HTTP {r.status_code} {r.text[:200]}")
    data = r.json()
    if data.get("status") == "error":
        raise RuntimeError(f"{path} : {data.get('msg')}")
    return data


def paged(session, path, pages=PAGES, **params):
    out, cursor = [], ""
    for _ in range(pages):
        data = get(session, path, cursor=cursor, **params)
        out += data.get("tweets") or []
        cursor = data.get("next_cursor") or ""
        if not data.get("has_next_page") or not cursor:
            break
    return out


def slim(t):
    a = t.get("author") or {}
    return {"author": a.get("userName"), "name": a.get("name"), "verified": a.get("isBlueVerified"),
            "followers": a.get("followers"), "text": t.get("text"), "likes": t.get("likeCount"),
            "reposts": t.get("retweetCount"), "replies": t.get("replyCount"), "views": t.get("viewCount"),
            "created_at": t.get("createdAt"), "url": t.get("url")}


def videos_of(t):
    """URLs MP4 au meilleur débit. Champs au format X (extendedEntities.media[].video_info.variants) :
    à confirmer au premier vrai appel, le script affiche les clés trouvées si rien ne correspond."""
    media = ((t.get("extendedEntities") or t.get("extended_entities") or {}).get("media")) or t.get("media") or []
    urls = []
    for m in media:
        variants = (m.get("video_info") or {}).get("variants") or []
        mp4 = [v for v in variants if v.get("content_type") == "video/mp4" and v.get("url")]
        if mp4:
            urls.append(max(mp4, key=lambda v: v.get("bitrate", 0))["url"])
    return urls


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("tweet")
    ap.add_argument("--out", required=True)
    ap.add_argument("--videos", help="dossier où enregistrer les vidéos du post")
    a = ap.parse_args()
    sys.path.insert(0, str(Path(__file__).parent))
    import common  # noqa: F401  (charge .env)
    key = os.getenv("TWITTERAPI_KEY", "").strip()
    if not key:
        print("TWITTERAPI_KEY absente : récupération des réactions X désactivée.")
        return 0
    import requests

    tid = re.findall(r"(\d{10,})", a.tweet)[-1]
    s = requests.Session()
    s.headers["X-API-Key"] = key

    main_tweets = [t for t in get(s, "tweets", tweet_ids=tid).get("tweets") or [] if t.get("id") == tid]
    if not main_tweets:
        raise SystemExit(f"Post {tid} introuvable (supprimé, privé ou compte suspendu).")
    tw = main_tweets[0]
    replies = sorted(paged(s, "tweet/replies/v2", tweetId=tid, queryType="Likes"),
                     key=lambda t: t.get("likeCount") or 0, reverse=True)
    quotes = sorted(paged(s, "tweet/quotes", tweetId=tid), key=lambda t: t.get("likeCount") or 0, reverse=True)
    vids = videos_of(tw)
    out = {"tweet": slim(tw), "videos": vids,
           "replies": [slim(t) for t in replies[:20]], "quotes": [slim(t) for t in quotes[:20]]}
    if not vids and tw.get("extendedEntities") is None and tw.get("media") is None:
        out["media_keys_seen"] = sorted(tw.keys())

    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Post de @{out['tweet']['author']} : plus de {out['tweet']['likes'] or 0} likes")
    print(f"Réponses : {len(out['replies'])} · citations : {len(out['quotes'])} · vidéos : {len(vids)} → {a.out}")

    if a.videos and vids:
        d = Path(a.videos)
        d.mkdir(parents=True, exist_ok=True)
        for i, url in enumerate(vids, 1):
            dest = d / f"x-{tid}-{i}.mp4"
            with requests.get(url, stream=True, timeout=120) as r:
                r.raise_for_status()
                with open(dest, "wb") as f:
                    for chunk in r.iter_content(1 << 16):
                        f.write(chunk)
            print(f"Vidéo : {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
