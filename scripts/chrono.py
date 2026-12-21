"""Chronomètre d'une séance : dit combien de temps il reste vraiment.

  python scripts/chrono.py start 15    démarre une séance de 15 minutes
  python scripts/chrono.py             temps passé et temps restant
"""
import json
import sys
import time

from common import DATA

STATE = DATA / "watch" / "chrono.json"  # ignoré par Git

if len(sys.argv) == 3 and sys.argv[1] == "start":
    minutes = float(sys.argv[2].replace(",", "."))
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"start": time.time(), "minutes": minutes}))
    print(f"Séance de {minutes:g} min démarrée.")
elif len(sys.argv) == 1 and STATE.exists():
    s = json.loads(STATE.read_text())
    spent = (time.time() - s["start"]) / 60
    left = s["minutes"] - spent
    if left <= 0:
        step = "temps écoulé : rendre le bilan"
    elif left <= 0.2 * s["minutes"]:
        step = "dernier cinquième : écrire les règles et le bilan"
    else:
        step = "continuer : nouveau tour"
    print(f"Passé {spent:.1f} min, reste {max(left, 0):.1f} min sur {s['minutes']:g}. {step}")
else:
    sys.exit(__doc__)
