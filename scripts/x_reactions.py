"""Réactions à un post X (réponses, citations) via TwitterAPI.io, pour le passage humour et preuves (optionnel).

Clé : TWITTERAPI_KEY dans .env. Sans clé, le script le dit et s'arrête.
Usage : python scripts/x_reactions.py <url_ou_id_du_tweet> [--out posts/<slug>/reactions.json]
Rappel : une réaction est une preuve à commenter, jamais une source de fait.

TODO : vérifier les endpoints et les champs exacts de TwitterAPI.io (squelette non testé).
"""
import argparse
import json
import os
import re
import sys

BASE = "https://api.twitterapi.io/twitter"  # TODO : à vérifier


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tweet")
    ap.add_argument("--out")
    a = ap.parse_args()
    key = os.getenv("TWITTERAPI_KEY", "").strip()
    if not key:
        print("TWITTERAPI_KEY absente : récupération des réactions X désactivée.")
        return 0
    import requests

    tid = re.findall(r"(\d{10,})", a.tweet)[-1]
    headers = {"X-API-Key": key}
    out = {"tweet_id": tid}
    for kind, path in (("replies", "tweet/replies"), ("quotes", "tweet/quotes")):
        r = requests.get(f"{BASE}/{path}", params={"tweetId": tid}, headers=headers, timeout=60)
        items = r.json().get("tweets", []) if r.status_code < 400 else []
        items.sort(key=lambda t: t.get("likeCount", 0), reverse=True)
        out[kind] = [{"author": (t.get("author") or {}).get("userName"), "text": t.get("text"),
                      "likes": t.get("likeCount"), "url": t.get("url")} for t in items[:20]]
        print(f"{kind} : {len(out[kind])} récupérés")
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)
    return 0


if __name__ == "__main__":
    sys.exit(main())
