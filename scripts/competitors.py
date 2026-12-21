"""Radar des gros sujets : ce qui perce chez les comptes de référence depuis 72 h.

API officielle d'Instagram (Business Discovery, comme ig_watch.py) : aucune clé en plus.
Comptes lus : data/watch_accounts.txt.

Deux signaux de demande prouvée :
  - un post à 3 x la normale de son compte, ou plus ;
  - un même nom (entreprise, modèle, personne) sur deux comptes différents ou plus.
La normale = médiane des posts de plus de 72 h du compte (ou de tous ses posts s'il y en a moins de 5).
Quand un compte cache ses likes, la comparaison se fait sur les commentaires seuls.
Un post de quelques heures n'a pas fini de monter : son âge est affiché.

Une légende concurrente est une piste, jamais une source : vérifier sur la source primaire (CLAUDE.md, Faits).

Usage :
  python scripts/competitors.py                    sujets IA et tech seulement
  python scripts/competitors.py --all              tous les sujets
  python scripts/competitors.py --hours 48 --json data/watch/radar.json
"""
import argparse
import json
import re
import statistics
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from ig_watch import first_line, load_accounts, fetch_account

PROVEN = 3.0
MIN_BASE = 5

TOPIC = re.compile(
    r"(?<![\w\-])(?<![jJ][’'])((?-i:IA|AI|A\.I\.)|intelligences? artificielles?|artificial intelligence|chatgpt|gpt[-\w.]*|openai|anthropic|claude|"
    r"gemini|deepmind|mistral|deepseek|llama|grok|xai|nvidia|copilot|hugging ?face|llm|chatbots?|robots?|robotics?|"
    r"humanoïdes?|humanoids?|deepfakes?|data ?centers?|centres? de données|semi-conducteurs?|semiconductors?|"
    r"algorithmes?|cloud|cybersécurité|cybersecurity|cyberattaques?|startups?|start-ups?)\b", re.I)

NAME = re.compile(r"\b[A-ZÀ-Þ][\w’'\-]*(?:[ .\-]?\d[\w.\-]*)?(?:\s[A-ZÀ-Þ][\w\-]+)*")
# Mots en majuscule qui ne sont pas des sujets : débuts de phrase, appels à l'action, mots trop larges.
STOP = set("""the this that these those what when where which while who why how and but for from with without into over
after before since just now today here there its it's our your their his her you they she are was were will can could
should would have has had not new more most some many every each all one two three first follow comment link credit
source sources photo video image images read learn swipe share save join according people users using also even like
les des une est sont dans pour avec sans sur sous par plus moins mais donc car que qui quoi dont cette ces son ses
leur leurs nos vos notre votre elle elles ils nous vous selon après avant depuis alors aussi comme tout tous toute
toutes très bien voici voilà abonnez abonne commentez crédit crédits légende lien bio janvier février mars avril mai
juin juillet août septembre octobre novembre décembre lundi mardi mercredi jeudi vendredi samedi dimanche january
february march april may june july august september october november december monday tuesday wednesday thursday friday
saturday sunday imagine meanwhile breaking called ai-generated france français française paris monde europe américain américaine états unis united states ai ia tech
artificial intelligence afp getty reuters instagram""".split())


def names(caption, account):
    """Noms propres d'une légende, en minuscules, sans les hashtags ni les mentions."""
    text = re.sub(r"[#@][\w.]+|https?://\S+", " ", caption or "")
    out = set()
    for m in NAME.findall(text):
        words = [w for w in re.split(r"\s+", m) if w.lower().strip("’'-") not in STOP]
        for w in words:
            w = re.split(r"[’']", w)[-1] if re.match(r"^[A-Za-zÀ-ÿ]{1,2}[’']", w) else re.sub(r"[’']s$", "", w)
            w = w.strip("’'-.").lower()
            if len(w) >= 3 and w not in STOP and re.search(r"[a-zà-ÿ]", w):
                out.add(w)
    return out - {account.lower()}


def rate(posts, cutoff):
    """Ajoute à chaque post son âge et son rapport à la normale du compte."""
    now = datetime.now(timezone.utc)
    for p in posts:
        p["when"] = datetime.strptime(p["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
        p["age_h"] = (now - p["when"]).total_seconds() / 3600
    hidden = any(p.get("like_count") is None for p in posts)

    def eng(p):
        comments = p.get("comments_count") or 0
        return comments if hidden else (p.get("like_count") or 0) + 3 * comments

    older = [p for p in posts if p["when"] < cutoff]
    base = [eng(p) for p in (older if len(older) >= MIN_BASE else posts)]
    norm = (statistics.median(base) if base else 0) or 1
    for p in posts:
        p["ratio"] = round(eng(p) / norm, 2)
        p["basis"] = "commentaires" if hidden else "engagement"
    return posts


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--hours", type=int, default=72)
    ap.add_argument("--per-account", type=int, default=50)
    ap.add_argument("--accounts", help="comptes séparés par des virgules (sinon data/watch_accounts.txt)")
    ap.add_argument("--all", action="store_true", help="garder aussi les sujets hors IA et tech")
    ap.add_argument("--json", help="enregistrer aussi le résultat dans ce fichier")
    a = ap.parse_args()

    cutoff = datetime.now(timezone.utc) - timedelta(hours=a.hours)
    recent, failed = [], []
    accounts = load_accounts(a.accounts)
    for name in accounts:
        try:
            posts = rate(fetch_account(name, a.per_account), cutoff)
        except RuntimeError as e:
            failed.append(name)
            print(f"@{name} : illisible ({str(e)[:100]})", file=sys.stderr)
            continue
        recent += [p for p in posts if p["when"] >= cutoff]
    if accounts and len(failed) == len(accounts):
        print("Aucun compte lisible : radar impossible.", file=sys.stderr)
        return 1

    kept = recent if a.all else [p for p in recent if TOPIC.search(p.get("caption") or "")]
    kept.sort(key=lambda p: p["ratio"], reverse=True)
    print(f"{len(recent)} posts depuis {a.hours} h sur {len(accounts) - len(failed)} comptes, "
          f"{len(kept)} retenus{'' if a.all else ' (IA et tech)'}.\n")

    print("Posts qui percent (x la normale du compte) :")
    for p in kept[:15]:
        flag = "  <- demande prouvée" if p["ratio"] >= PROVEN else ""
        print(f"{p['ratio']:5.1f}x  @{p['account']:14} il y a {p['age_h']:3.0f} h  {first_line(p.get('caption'))[:90]}{flag}")
        print(f"        {p['permalink']}")

    # Un « nom » qui s'écrit aussi en minuscules ailleurs est un mot ordinaire (début de phrase).
    ordinary = set()
    for p in recent:
        ordinary |= set(re.findall(r"(?<![\w@#.])[a-zà-ÿ][\w\-]{2,}", p.get("caption") or ""))
    by_name = {}
    for p in kept:
        for n in names(p.get("caption"), p["account"]) - ordinary:
            by_name.setdefault(n, []).append(p)
    shared = [(n, ps) for n, ps in by_name.items() if len({p["account"] for p in ps}) >= 2]
    shared.sort(key=lambda x: (len({p["account"] for p in x[1]}), max(p["ratio"] for p in x[1])), reverse=True)
    print("\nNoms présents sur deux comptes ou plus :")
    for n, ps in shared[:15]:
        accs = sorted({p["account"] for p in ps})
        print(f"  {n:18} {len(accs)} comptes, {len(ps)} posts, meilleur {max(p['ratio'] for p in ps):.1f}x  ({', '.join(accs)})")
    if not shared:
        print("  aucun")

    if a.json:
        keys = ("account", "permalink", "timestamp", "ratio", "basis", "media_type", "caption")
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(
            {"posts": [{k: p.get(k) for k in keys} for p in kept],
             "shared": [{"name": n, "accounts": sorted({p["account"] for p in ps}),
                         "links": [p["permalink"] for p in ps]} for n, ps in shared]},
            ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nDétail : {a.json}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
