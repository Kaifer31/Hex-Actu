"""Statistiques des posts à 24 h et 7 jours, et relevé du nombre d'abonnés.

API (doc Meta « Insights ») : GET /<MEDIA_ID>/insights?metric=...  et  GET /<IG_USER_ID>?fields=followers_count
Permission (Facebook Login) : instagram_manage_insights.
Métriques demandées : reach, likes, comments, saved, shares.
TODO : vérifier dans la référence des métriques média que ces noms sont valides pour un carrousel
en Instagram Login (la doc indique que certaines métriques « total_* » sont réservées à Facebook Login, le mode utilisé maintenant).
Les statistiques du compte ne sont pas disponibles sous 100 abonnés ; celles des posts, si.

Usage :
  python scripts/ig_insights.py run      remplit les colonnes 24 h / 7 j dues
  python scripts/ig_insights.py report   médianes des 14 derniers jours par format et pilier
"""
import argparse
import statistics
import sys
from datetime import datetime, timezone

from common import DATA, account, ig_request, append_csv
import tracker

METRICS = ["reach", "likes", "comments", "saved", "shares"]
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


def cmd_report(_a):
    rows = [r for r in tracker.load() if r.get("reach_24h")]
    if not rows:
        print("Pas encore de stats.")
        return
    med = statistics.median(int(r["reach_24h"]) for r in rows)
    print(f"Portée médiane à 24 h : {med:.0f} ({len(rows)} posts)")
    for key in ("format", "pillar"):
        groups = {}
        for r in rows:
            groups.setdefault(r.get(key) or "?", []).append(int(r["reach_24h"]))
        for g, vals in sorted(groups.items()):
            print(f"  {key} {g:20} médiane {statistics.median(vals):>7.0f}  ({len(vals)} posts)")
    for r in rows:
        if r.get("followers_at_post") and r.get("followers_24h"):
            gain = int(r["followers_24h"]) - int(r["followers_at_post"])
            print(f"  {r['slug']:40} abonnés gagnés en 24 h : {gain:+d}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("run").set_defaults(f=cmd_run)
    sub.add_parser("report").set_defaults(f=cmd_report)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    sys.exit(main())
