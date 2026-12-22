"""Statistiques des posts à 24 h et 7 jours, et relevé du nombre d'abonnés.

API (doc Meta « Insights ») : GET /<MEDIA_ID>/insights?metric=...  et  GET /<IG_USER_ID>?fields=followers_count
Métriques demandées : reach, views, likes, comments, saved, shares, follows, profile_visits.
Vérifié le 21/12/2026 sur un carrousel publié, en Unified Login : toutes acceptées par l'API.
`follows` donne directement les abonnés gagnés grâce au post ; le relevé du nombre total d'abonnés
(followers.csv) sert de contrôle.
Les statistiques du compte ne sont pas disponibles sous 100 abonnés ; celles des posts, si.

Usage :
  python scripts/ig_insights.py run      remplit les colonnes 24 h / 7 j dues
  python scripts/ig_insights.py report   médianes par format, pilier et cadeau, abonnés gagnés par post
  python scripts/ig_insights.py show <slug>   stats du post en ce moment (sans rien écrire)
"""
import argparse
import statistics
import sys
from datetime import datetime, timezone

from common import DATA, account, ig_request, append_csv
import tracker

METRICS = ["reach", "views", "likes", "comments", "saved", "shares", "follows", "profile_visits"]
FOLLOWERS = DATA / "followers.csv"


def fetch(media_id):
    res = ig_request("GET", f"{media_id}/insights", params={"metric": ",".join(METRICS)})
    out = {}
    for m in res.get("data", []):
        vals = m.get("values") or [{}]
        out[m["name"]] = m.get("total_value", {}).get("value", vals[0].get("value", ""))
    return out


def cmd_run(_a):
    me = account("followers_count")
    followers = me.get("followers_count", "")
    append_csv(FOLLOWERS, {"at": datetime.now().isoformat(timespec="minutes"), "followers": followers},
               ["at", "followers"])
    rows = tracker.load()
    now = datetime.now(timezone.utc)
    for r in rows:
        if r.get("status") != "Publié" or not r.get("media_id") or not r.get("posted_at"):
            continue
        posted = datetime.fromisoformat(r["posted_at"].replace("+0000", "+00:00"))
        age_h = (now - posted).total_seconds() / 3600
        for suffix, hours in (("24h", 24), ("7d", 168)):
            if age_h >= hours and not r.get(f"reach_{suffix}"):
                stats = fetch(r["media_id"])
                for k in METRICS:
                    r[f"{k}_{suffix}"] = stats.get(k, "")
                r[f"followers_{suffix}"] = followers
                print(f"{r['slug']} : stats {suffix} enregistrées")
    tracker.save(rows)


def num(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def cta_report(rows):
    """Bilan du test de l'appel de fin : partages pour 100 personnes touchées, par version."""
    groups = {c: [r for r in rows if r.get("cta") == c and num(r.get("reach_24h"))] for c in tracker.CTAS}
    if not any(groups.values()):
        return
    print("Test de l'appel de fin (24 h) :")
    rates, shares = {}, 0
    for c, rs in groups.items():
        if not rs:
            print(f"  {c:12} pas encore de chiffres")
            continue
        rates[c] = statistics.median(100 * num(r.get("shares_24h")) / num(r["reach_24h"]) for r in rs)
        shares += sum(num(r.get("shares_24h")) for r in rs)
        print(f"  {c:12} partages pour 100 personnes (médiane) {rates[c]:>5.2f}"
              f"  commentaires/post {statistics.mean(num(r.get('comments_24h')) for r in rs):>5.1f}  ({len(rs)} posts)")
    done = sum(len(rs) for rs in groups.values())
    if done < tracker.CTA_TEST_SIZE:
        print(f"  Trop tôt pour conclure : {done} posts mesurés sur {tracker.CTA_TEST_SIZE}.")
    elif shares < 10:
        print(f"  Pas de conclusion : {shares} partages en tout, il en faut au moins 10.")
    elif rates["partage"] == rates["commentaire"]:
        print("  Aucune différence entre les deux appels.")
    elif rates["partage"] >= 2 * rates["commentaire"]:
        print("  L'appel au partage fait au moins 2 fois mieux : proposer de le garder.")
    elif rates["commentaire"] >= 2 * rates["partage"]:
        print("  L'appel à commenter fait au moins 2 fois mieux : proposer d'y revenir.")
    else:
        print("  Écart de moins du double : pas de différence nette.")


def style_report(rows):
    """Chiffres du test des styles. Deux posts par style : des indices, donc pas de gagnant annoncé."""
    rows = [r for r in rows if r.get("style") and r.get("cta")]
    if not rows:
        return
    print(f"Test des styles (24 h), {len(rows)} posts mesurés sur {tracker.CTA_TEST_SIZE}. Indices, pas des preuves :")
    for s in tracker.STYLES:
        rs = [r for r in rows if r["style"] == s]
        if not rs:
            print(f"  {s:10} pas encore de chiffres")
            continue
        print(f"  {s:10} portée {' et '.join(str(num(r['reach_24h'])) for r in rs):>14}"
              f"  partages {sum(num(r.get('shares_24h')) for r in rs):>3}"
              f"  enregistrements {sum(num(r.get('saved_24h')) for r in rs):>3}"
              f"  abonnés {sum(num(r.get('follows_24h')) for r in rs):>3}  ({len(rs)} post{'s' if len(rs) > 1 else ''})")


def cmd_report(_a):
    rows = [r for r in tracker.load() if r.get("reach_24h") not in (None, "")]
    if not rows:
        print("Pas encore de stats à 24 h.")
        return
    med = statistics.median(num(r["reach_24h"]) for r in rows)
    print(f"Portée médiane à 24 h : {med:.0f} ({len(rows)} posts)")
    for label, key in (("format", lambda r: r.get("format")), ("pilier", lambda r: r.get("pillar")),
                       ("cadeau", lambda r: "avec cadeau" if r.get("keyword") else "sans cadeau")):
        groups = {}
        for r in rows:
            groups.setdefault(key(r) or "?", []).append(r)
        for g, rs in sorted(groups.items()):
            print(f"  {label:7} {g:20} portée {statistics.median(num(r['reach_24h']) for r in rs):>7.0f}"
                  f"  abonnés/post {statistics.mean(num(r.get('follows_24h')) for r in rs):>5.1f}  ({len(rs)} posts)")
    cta_report(rows)
    style_report(rows)
    print("Par post (24 h) :")
    for r in rows:
        print(f"  {r['slug']:40} portée {num(r['reach_24h']):>6}  partages {num(r.get('shares_24h')):>4}"
              f"  enregistrements {num(r.get('saved_24h')):>4}  abonnés {num(r.get('follows_24h')):+d}")


def cmd_show(a):
    r = tracker.find(tracker.load(), a.slug)
    if not r or not r.get("media_id"):
        raise SystemExit("Post absent du suivi ou pas encore publié.")
    stats = fetch(r["media_id"])
    print(f"{a.slug} (publié {r.get('posted_at')}) : " + ", ".join(f"{k} {stats.get(k, '?')}" for k in METRICS))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("run").set_defaults(f=cmd_run)
    sub.add_parser("report").set_defaults(f=cmd_report)
    s = sub.add_parser("show")
    s.add_argument("slug")
    s.set_defaults(f=cmd_show)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    sys.exit(main())
