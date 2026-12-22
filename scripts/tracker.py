"""Tableau de suivi local (CSV) : posts, file d'histoires, mots-clés.

Usage :
  python scripts/tracker.py add --slug 2026-12-21-mistral --status Proposé --pillar souverainete --format "La preuve" --score 21 --title "..." --source URL
  python scripts/tracker.py status 2026-12-21-mistral Accepté
  python scripts/tracker.py set 2026-12-21-mistral instagram_url=https://... posted_at=...
  python scripts/tracker.py list [--status "Pour validation"]
  python scripts/tracker.py keywords
  python scripts/tracker.py cta 2026-12-21-mistral      style et appel de fin de ce post (test sur 10 carrousels)
  python scripts/tracker.py cta 2026-12-21-mistral --style caviarde   même chose, en choisissant le style
  python scripts/tracker.py queue-add --title "..." --score 18 --source URL

Option future : synchroniser vers Google Sheets (gspread ou l'outil Google Workspace en ligne de commande).
"""
import argparse
import json
from datetime import datetime
from pathlib import Path

from common import DATA, POSTS, read_csv, write_csv, append_csv

POSTS_CSV = DATA / "posts.csv"
QUEUE_CSV = DATA / "story_queue.csv"

STATUSES = ["Proposé", "Accepté", "Refusé", "En construction", "Pour validation",
            "À modifier", "Validé", "Publié", "Abandonné"]
FIELDS = ["slug", "status", "pillar", "format", "score", "title", "source", "slides",
          "gift", "keyword", "ai_generated", "media_id", "instagram_url", "posted_at",
          "followers_at_post", "reach_24h", "likes_24h", "comments_24h", "saved_24h", "shares_24h",
          "followers_24h", "reach_7d", "likes_7d", "comments_7d", "saved_7d", "shares_7d",
          "followers_7d", "views_24h", "follows_24h", "profile_visits_24h",
          "views_7d", "follows_7d", "profile_visits_7d",
          "avg_watch_24h", "skip_rate_24h", "avg_watch_7d", "skip_rate_7d", "dm_sent", "cta", "style", "updated_at", "notes_utilisateur"]
QUEUE_FIELDS = ["added_at", "title", "score", "source", "decision"]

# Test de l'appel de fin (accord de l'utilisateur, 22/12/2026) : un post sur deux demande un partage.
CTAS = ["partage", "commentaire"]
# Test des styles (accord de l'utilisateur, 22/12/2026) : 5 styles, chacun une fois avec chaque appel.
# 5 est impair : en alternant les appels, le second tour donne à chaque style l'autre appel.
STYLES = ["affiche", "cable", "une", "caviarde", "actuel"]
CELLS = [(STYLES[i % len(STYLES)], CTAS[i % len(CTAS)]) for i in range(len(STYLES) * len(CTAS))]
CTA_TEST_SIZE = len(CELLS)


def load():
    return read_csv(POSTS_CSV)


def save(rows):
    write_csv(POSTS_CSV, rows, FIELDS)


def find(rows, slug):
    for r in rows:
        if r["slug"] == slug:
            return r
    return None


def cmd_add(a):
    rows = load()
    if find(rows, a.slug):
        raise SystemExit(f"Le slug existe déjà : {a.slug}")
    if a.status not in STATUSES:
        raise SystemExit(f"Statut inconnu. Choix : {', '.join(STATUSES)}")
    rows.append({"slug": a.slug, "status": a.status, "pillar": a.pillar, "format": a.format,
                 "score": a.score, "title": a.title, "source": a.source,
                 "updated_at": datetime.now().isoformat(timespec="minutes")})
    save(rows)
    print(f"Ajouté : {a.slug} ({a.status})")


def cmd_status(a):
    if a.status not in STATUSES:
        raise SystemExit(f"Statut inconnu. Choix : {', '.join(STATUSES)}")
    rows = load()
    r = find(rows, a.slug)
    if not r:
        raise SystemExit(f"Slug introuvable : {a.slug}")
    r["status"] = a.status
    r["updated_at"] = datetime.now().isoformat(timespec="minutes")
    save(rows)
    print(f"{a.slug} -> {a.status}")


def cmd_set(a):
    rows = load()
    r = find(rows, a.slug)
    if not r:
        raise SystemExit(f"Slug introuvable : {a.slug}")
    for pair in a.pairs:
        key, _, value = pair.partition("=")
        if key == "notes_utilisateur":
            raise SystemExit("La colonne notes_utilisateur appartient à l'utilisateur.")
        if key not in FIELDS:
            raise SystemExit(f"Colonne inconnue : {key}")
        r[key] = value
    r["updated_at"] = datetime.now().isoformat(timespec="minutes")
    save(rows)
    print(f"Mis à jour : {a.slug}")


def cmd_cta(a):
    """Attribue ensemble le style et l'appel de fin : la première case libre du test.
    Relancer la commande sur le même post ne change rien, sauf avec un autre --style avant publication."""
    rows = load()
    r = find(rows, a.slug)
    if not r:
        raise SystemExit(f"Slug introuvable : {a.slug}")
    if r.get("cta") and (not a.style or a.style == r.get("style")):
        print(f"{a.slug} : style « {r.get('style') or 'non attribué'} », appel « {r['cta']} »")
        return
    if r.get("cta") and r.get("status") == "Publié":
        raise SystemExit("Post déjà publié : son style et son appel ne changent plus.")
    # Un post refusé ou abandonné libère sa case.
    used = {(x.get("style"), x.get("cta")) for x in rows
            if x is not r and x.get("cta") and x.get("status") not in ("Refusé", "Abandonné")}
    free = [c for c in CELLS if c not in used]
    if not free:
        print("Test complet (10 posts) : faire le bilan (ig_insights.py report). "
              "En attendant, garder le style actuel et l'appel à commenter.")
        return
    if a.style:
        free = [c for c in free if c[0] == a.style]
        if not free:
            raise SystemExit(f"Le style « {a.style} » a déjà ses deux posts.")
    r["style"], r["cta"] = free[0]
    r["updated_at"] = datetime.now().isoformat(timespec="minutes")
    save(rows)
    print(f"{a.slug} : style « {r['style']} », appel « {r['cta']} »")


def cmd_list(a):
    for r in load():
        if a.status and r.get("status") != a.status:
            continue
        print(f"{r['slug']:40} {r.get('status',''):16} {r.get('score',''):>3}  {r.get('title','')}")


def used_keywords():
    words = {r.get("keyword", "").upper() for r in load() if r.get("keyword")}
    for dm in POSTS.glob("*/dm.json"):
        try:
            words.add(json.loads(dm.read_text(encoding="utf-8"))["keyword"].upper())
        except (KeyError, ValueError):
            pass
    return sorted(w for w in words if w)


def cmd_keywords(_a):
    words = used_keywords()
    print("Mots-clés déjà utilisés :", ", ".join(words) if words else "(aucun)")


def cmd_queue_add(a):
    append_csv(QUEUE_CSV, {"added_at": datetime.now().isoformat(timespec="minutes"),
                           "title": a.title, "score": a.score, "source": a.source,
                           "decision": ""}, QUEUE_FIELDS)
    print("Ajouté à la file d'histoires.")


def main():
    p = argparse.ArgumentParser(description="Suivi des posts @hex_actu")
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("add")
    s.add_argument("--slug", required=True)
    s.add_argument("--status", default="Proposé")
    s.add_argument("--pillar", default="actu")
    s.add_argument("--format", default="")
    s.add_argument("--score", default="")
    s.add_argument("--title", default="")
    s.add_argument("--source", default="")
    s.set_defaults(f=cmd_add)
    s = sub.add_parser("status")
    s.add_argument("slug")
    s.add_argument("status")
    s.set_defaults(f=cmd_status)
    s = sub.add_parser("set")
    s.add_argument("slug")
    s.add_argument("pairs", nargs="+")
    s.set_defaults(f=cmd_set)
    s = sub.add_parser("cta")
    s.add_argument("slug")
    s.add_argument("--style", choices=STYLES)
    s.set_defaults(f=cmd_cta)
    s = sub.add_parser("list")
    s.add_argument("--status")
    s.set_defaults(f=cmd_list)
    s = sub.add_parser("keywords")
    s.set_defaults(f=cmd_keywords)
    s = sub.add_parser("queue-add")
    s.add_argument("--title", required=True)
    s.add_argument("--score", default="")
    s.add_argument("--source", default="")
    s.set_defaults(f=cmd_queue_add)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
