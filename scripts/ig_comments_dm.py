"""Commentaire vers DM : quand quelqu'un commente le mot-clé d'un post, on lui envoie le cadeau en message privé.

API officielle (doc Meta « Private Replies », vérifiée en déc. 2026), hôte graph.facebook.com :
  POST /<IG_ID>/messages  {"recipient": {"comment_id": "<ID>"}, "message": {"text": "..."}}
  Avec Facebook Login, la doc demande un jeton de Page (Page access token) ; avec Unified Login,
  un jeton d'utilisateur système. TODO : tester avec le jeton en place au premier DM réel.
  - une seule réponse privée par commentateur (relance possible seulement s'il répond, sous 24 h) ;
  - à envoyer dans les 7 jours après le commentaire ;
  - le message arrive dans la boîte de réception s'il suit le compte, sinon dans les « demandes ».
Permissions (Facebook Login) : instagram_basic, instagram_manage_comments, instagram_manage_messages,
pages_read_engagement.

Différence avec Blotato : la « porte » (« abonne-toi d'abord, puis touche le bouton ») n'est pas reproduite.
On envoie directement le cadeau en demandant de s'abonner dans le message. TODO : vérifier si l'API
permet de lire si le commentateur suit le compte (champ is_user_follow_business côté messagerie).

Mode actuel : interrogation régulière (polling) des commentaires des posts récents, lancée par la routine
ou par une tâche programmée toutes les 10 à 15 minutes. Option future : webhooks « comments » en temps réel,
qui demandent un serveur public (petite fonction cloud) et la validation de l'appli par Meta.

Usage :
  python scripts/ig_comments_dm.py register posts/<slug>   active le DM du post (après publication)
  python scripts/ig_comments_dm.py run [--dry-run]          traite les nouveaux commentaires
  python scripts/ig_comments_dm.py list                     liste les DM actifs
"""
import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from common import DATA, account, ig_request, env, read_csv, append_csv, write_csv
import tracker

ACTIVE = DATA / "dm_active.csv"
ACTIVE_FIELDS = ["slug", "media_id", "keyword", "message", "registered_at"]
LOG = DATA / "dm_log.csv"
LOG_FIELDS = ["slug", "comment_id", "username", "sent_at", "status"]
WINDOW_DAYS = 7


def cmd_register(a):
    post = Path(a.post_dir)
    spec = json.loads((post / "dm.json").read_text(encoding="utf-8"))
    row = tracker.find(tracker.load(), post.name)
    if not row or not row.get("media_id"):
        raise SystemExit("Post non publié ou media_id absent du suivi.")
    kw = spec["keyword"].strip().upper()
    if not re.fullmatch(r"[A-ZÀ-Ü]{3,12}", kw):
        raise SystemExit("Mot-clé invalide : un seul mot de 3 à 12 lettres.")
    if any(r["keyword"] == kw for r in read_csv(ACTIVE)):
        raise SystemExit(f"Le mot-clé {kw} est déjà actif sur un autre post.")
    message = spec["message"].replace("{url}", spec["url"])
    if "automatique" not in message.lower():
        message += "\n\n(Message automatique)"
    append_csv(ACTIVE, {"slug": post.name, "media_id": row["media_id"], "keyword": kw, "message": message,
                        "registered_at": datetime.now().isoformat(timespec="minutes")}, ACTIVE_FIELDS)
    tracker.cmd_set(argparse.Namespace(slug=post.name, pairs=[f"keyword={kw}"]))
    print(f"DM actif pour {post.name} avec le mot-clé {kw}.")


def matches(text, kw):
    return re.search(rf"(?<![A-Za-zÀ-ÿ]){re.escape(kw)}(?![A-Za-zÀ-ÿ])", (text or "").upper()) is not None


def cmd_run(a):
    ig_id = env("IG_USER_ID")
    me = account("username").get("username", "")
    done = {r["comment_id"] for r in read_csv(LOG)}
    now = datetime.now(timezone.utc)
    active = read_csv(ACTIVE)
    keep = []
    sent = 0
    for act in active:
        registered = datetime.fromisoformat(act["registered_at"]).replace(tzinfo=timezone.utc)
        if now - registered > timedelta(days=WINDOW_DAYS + 1):
            continue  # au-delà de la fenêtre de 7 jours, on désactive
        keep.append(act)
        url = f"{act['media_id']}/comments"
        params = {"fields": "id,text,username,timestamp", "limit": 50}
        while url:
            page = ig_request("GET", url, params=params)
            for c in page.get("data", []):
                if c["id"] in done or c.get("username") == me:
                    continue  # les commentaires du compte lui-même ne déclenchent rien
                ts = datetime.fromisoformat(c["timestamp"].replace("+0000", "+00:00"))
                if now - ts > timedelta(days=WINDOW_DAYS):
                    continue
                if not matches(c.get("text"), act["keyword"]):
                    continue
                status = "dry-run"
                if not a.dry_run:
                    try:
                        ig_request("POST", f"{ig_id}/messages",
                                   json={"recipient": {"comment_id": c["id"]}, "message": {"text": act["message"]}})
                        status = "sent"
                        sent += 1
                    except RuntimeError as e:
                        status = f"error: {str(e)[:120]}"
                append_csv(LOG, {"slug": act["slug"], "comment_id": c["id"], "username": c.get("username", ""),
                                 "sent_at": datetime.now().isoformat(timespec="seconds"), "status": status}, LOG_FIELDS)
                done.add(c["id"])
            nxt = page.get("paging", {}).get("next")
            url, params = (nxt, None) if nxt else (None, None)  # paging.next est une URL complète
    write_csv(ACTIVE, keep, ACTIVE_FIELDS)
    for slug in {r["slug"] for r in keep}:
        n = sum(1 for r in read_csv(LOG) if r["slug"] == slug and r["status"] == "sent")
        tracker.cmd_set(argparse.Namespace(slug=slug, pairs=[f"dm_sent={n}"]))
    print(f"{sent} DM envoyés." if not a.dry_run else "Essai à blanc terminé (rien envoyé).")


def cmd_list(_a):
    for r in read_csv(ACTIVE):
        print(f"{r['slug']:40} {r['keyword']:12} depuis {r['registered_at']}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("register")
    s.add_argument("post_dir")
    s.set_defaults(f=cmd_register)
    s = sub.add_parser("run")
    s.add_argument("--dry-run", action="store_true")
    s.set_defaults(f=cmd_run)
    s = sub.add_parser("list")
    s.set_defaults(f=cmd_list)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    sys.exit(main())
