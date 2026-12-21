"""Veille des comptes concurrents via Scrape Creators (optionnel).

Clé : SCRAPECREATORS_KEY dans .env. Sans clé, le script le dit et s'arrête proprement.
Liste des comptes : data/competitors.txt (un pseudo par ligne).
Sortie : posts des 72 dernières heures, classés par rapport à la normale du compte (médiane).
Une histoire à 3x la normale, ou présente sur deux comptes, est une demande prouvée.

TODO : vérifier l'URL et les champs exacts de l'API Scrape Creators (squelette non testé).
"""
import os
import statistics
import sys
from datetime import datetime, timedelta, timezone

from common import DATA

LIST = DATA / "competitors.txt"
ENDPOINT = "https://api.scrapecreators.com/v2/instagram/user/posts"  # TODO : à vérifier


def main():
    key = os.getenv("SCRAPECREATORS_KEY", "").strip()
    if not key:
        print("SCRAPECREATORS_KEY absente : veille concurrents désactivée.")
        return 0
    import requests

    handles = [h.strip().lstrip("@") for h in LIST.read_text(encoding="utf-8").splitlines() if h.strip()] if LIST.exists() else []
    cutoff = datetime.now(timezone.utc) - timedelta(hours=72)
    hits = []
    for h in handles:
        r = requests.get(ENDPOINT, params={"handle": h}, headers={"x-api-key": key}, timeout=60)
        if r.status_code >= 400:
            print(f"@{h} : erreur {r.status_code}")
            continue
        posts = r.json().get("items") or r.json().get("posts") or []  # TODO : clé exacte
        views = [p.get("like_count", 0) for p in posts if p.get("like_count") is not None]
        norm = statistics.median(views) if views else 0
        for p in posts:
            ts = p.get("taken_at")
            if not ts:
                continue
            when = datetime.fromtimestamp(int(ts), timezone.utc)
            if when < cutoff or not norm:
                continue
            ratio = (p.get("like_count") or 0) / norm
            caption = (p.get("caption") or {}).get("text", "") if isinstance(p.get("caption"), dict) else (p.get("caption") or "")
            hits.append((ratio, h, caption[:90]))
    for ratio, h, cap in sorted(hits, reverse=True)[:15]:
        flag = "  <- demande prouvée" if ratio >= 3 else ""
        print(f"{ratio:4.1f}x  @{h:20} {cap}{flag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
