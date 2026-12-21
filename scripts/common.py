"""Outils partagés : chemins, .env, appels à l'API Instagram.

Connexion utilisée : « Instagram API with Unified Login » (jeton qui commence par EAA, généré dans
le tableau de bord de l'appli, étape « Generate access tokens »), hôte graph.facebook.com. Aucune Page
Facebook n'est nécessaire. /me ne désigne pas le compte Instagram : le compte se lit à /<IG_USER_ID>,
le numéro affiché sous le compte dans ce même tableau de bord. (Avec Facebook Login et une Page,
`ig_publish.py --find-account` le retrouve.)
Pour revenir à « Instagram Login » (jeton IGAA), mettre IG_API_HOST=graph.instagram.com dans .env.

Les clés ne sont jamais affichées ni journalisées.
"""
import csv
import os
import time
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # dotenv absent : on lit seulement l'environnement
    load_dotenv = None

# Heure de Paris partout (cadence, nuit, journaux) : dans le cloud, la machine est en UTC.
os.environ["TZ"] = "Europe/Paris"
if hasattr(time, "tzset"):
    time.tzset()

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
POSTS = ROOT / "posts"
DATA.mkdir(exist_ok=True)

if load_dotenv:
    load_dotenv(ROOT / ".env")

# Version d'API des exemples de la doc Meta (déc. 2026 : v27.0).
API_VERSION = os.getenv("IG_API_VERSION", "v27.0")
API_HOST = os.getenv("IG_API_HOST", "graph.facebook.com")
API_BASE = f"https://{API_HOST}/{API_VERSION}"


def env(name, required=True):
    value = os.getenv(name, "").strip()
    if required and not value:
        raise SystemExit(f"Variable manquante dans .env : {name}")
    return value


def mask(text):
    """Retire le jeton d'un message d'erreur avant de l'afficher."""
    token = os.getenv("IG_ACCESS_TOKEN", "")
    return text.replace(token, "***") if token else text


def ig_request(method, path, params=None, json=None, retries=0, wait=120):
    """Appel à l'API Instagram avec le jeton en en-tête. Relance optionnelle."""
    import requests

    token = env("IG_ACCESS_TOKEN")
    url = path if path.startswith("http") else f"{API_BASE}/{path.lstrip('/')}"
    headers = {"Authorization": f"Bearer {token}"}
    last = None
    for attempt in range(retries + 1):
        try:
            r = requests.request(method, url, params=params, json=json, headers=headers, timeout=60)
            if r.status_code < 400:
                return r.json()
            last = f"HTTP {r.status_code} : {mask(r.text[:500])}"
        except requests.RequestException as e:
            last = mask(str(e))
        if attempt < retries:
            time.sleep(wait)
    raise RuntimeError(f"Échec API {method} {path} : {last}")


def account(fields):
    """Champs du compte Instagram (username, followers_count...), lus sur /<IG_USER_ID>."""
    return ig_request("GET", env("IG_USER_ID"), params={"fields": fields})


def read_csv(path):
    path = Path(path)
    if not path.exists():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_csv(path, rows, fields):
    path = Path(path)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for row in rows:
            w.writerow(row)


def append_csv(path, row, fields):
    path = Path(path)
    new = not path.exists()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(row)
