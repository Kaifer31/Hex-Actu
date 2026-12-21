"""Écrit dans Slack avec le bot Hexa (l'utilisateur reçoit alors une notification).

  python scripts/slack.py say  <salon> "texte" [--thread TS]
  python scripts/slack.py file <salon> <fichier> "texte" [--thread TS]
  python scripts/slack.py read <salon> [--thread TS] [--since TS]

<salon> : identifiant du salon, retrouvé par son nom via le connecteur Slack. Ne pas l'écrire dans le dépôt (public).
La clé du bot est ajoutée par le proxy de l'environnement (secret réseau slack.com) : le script ne la voit jamais.
"""
import argparse
import sys
from datetime import datetime
from pathlib import Path

import requests

import common  # noqa: F401  (fixe l'heure de Paris)


def api(method, **data):
    r = requests.post(f"https://slack.com/api/{method}", data={k: v for k, v in data.items() if v}, timeout=30)
    r.raise_for_status()
    d = r.json()
    if not d.get("ok"):
        raise SystemExit(f"Slack a refusé {method} : {d.get('error')}")
    return d


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("say", "file", "read"):
        p = sub.add_parser(name)
        p.add_argument("channel")
        if name == "file":
            p.add_argument("path", type=Path)
        if name != "read":
            p.add_argument("text")
        p.add_argument("--thread")
        if name == "read":
            p.add_argument("--since")
    a = ap.parse_args()
    if a.cmd == "say":
        print("Envoyé :", api("chat.postMessage", channel=a.channel, text=a.text, thread_ts=a.thread)["ts"])
    elif a.cmd == "file":
        up = api("files.getUploadURLExternal", filename=a.path.name, length=a.path.stat().st_size)
        requests.post(up["upload_url"], data=a.path.read_bytes(),
                      headers={"Content-Type": "application/octet-stream"}, timeout=60).raise_for_status()
        api("files.completeUploadExternal", files='[{"id":"%s"}]' % up["file_id"], channel_id=a.channel,
            initial_comment=a.text, thread_ts=a.thread)
        print("Fichier envoyé :", a.path.name)
    else:
        method = "conversations.replies" if a.thread else "conversations.history"
        for m in api(method, channel=a.channel, ts=a.thread, oldest=a.since, limit=50)["messages"]:
            who = "BOT" if m.get("bot_id") else "humain"
            print(m["ts"], datetime.fromtimestamp(float(m["ts"])).strftime("%d/%m %H:%M"), who, m.get("text", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
