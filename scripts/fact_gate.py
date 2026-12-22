"""Verrou de fact-check : sans preuve pour chaque phrase, ig_publish.py refuse de publier.

  python scripts/fact_gate.py init posts/<slug>     crée ou complète claims.json, une entrée par phrase (slides et légende)
  python scripts/fact_gate.py check posts/<slug>    ouvre chaque source, contrôle tout, écrit fact_report.json (0 = tout passe)

claims.json, une entrée par phrase :
  texte      la phrase, telle qu'affichée (rempli par init, ne pas modifier)
  type       "fait" | "question" | "appel" (appel à l'action) | "source" (ligne de crédit)
  sources    [{"url", "citation": mots exacts de la page, "nature": "primaire" | "presse" | "image", "fichier": si image,
              "officiel": true si l'image montre le post de l'intéressé lui-même}]
  calcul     si un chiffre est calculé : "40.6 - 40.4 = 0.2"
  compte     si un nombre vient d'un comptage : {"2": "les deux liens magnet visibles sur la capture"}
  contre     {"recherche": ce qu'on a cherché pour prouver le contraire, "resultat": ce qu'on a trouvé}
  relecture  {"verdict": "confirmé" | "à corriger", "pire_lecture": ce qu'un lecteur pourrait comprendre de faux}

Le script contrôle ce qui est mécanique (citation mot pour mot, chiffres, nombre de sources, phrase oubliée, texte changé
après coup). Il ne juge pas le sens : c'est le rôle de contre et relecture, à remplir honnêtement.
"""
import argparse
import ast
import hashlib
import json
import operator
import re
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse

import common  # noqa: F401  (fixe l'heure de Paris)

MAX_AGE_H = 24
VOID = {"img", "br", "meta", "link", "hr", "input"}
BLOCKS = {"h1", "h2", "h3", "p", "li", "blockquote", "div", "small", "section", "ul"}
SKIP_CLASSES = {"handle", "cover-id", "num"}
# Mots qui rendent une phrase facile à démentir : il faut avoir cherché le contraire.
ABSOLUTE = re.compile(r"\b(aucune?s?|jamais|toujours|sans|seule?s?|seulement|uniquement|tous|toutes|personne|rien|premi[eè]re?s?|"
                      r"derni[eè]re?s?|meilleure?s?|pires?|records?|plus grande?s?|partout|impossible|100\s?%)\b", re.I)
SUPER = re.compile(r"\b(meilleure?s?|pires?|premi[eè]re?s?|records?|plus grande?s?|aucune?s?)\b", re.I)
WORD_NUM = {"deux": "2", "trois": "3", "quatre": "4", "cinq": "5", "six": "6", "sept": "7", "huit": "8", "neuf": "9", "dix": "10"}
EN_NUM = {"one": "1", "single": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8", "nine": "9", "ten": "10"}


def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = s.translate(str.maketrans({"’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", "‑": "-", "\u200b": None}))
    return re.sub(r"\s+", " ", s).strip()


class Blocks(HTMLParser):
    """Texte affiché, bloc par bloc (un <b> ne coupe pas la phrase, un <br> oui)."""

    def __init__(self):
        super().__init__()
        self.stack, self.out, self.buf = [], [], ""

    def flush(self):
        t = norm(self.buf)
        self.buf = ""
        if t and not any(c in SKIP_CLASSES for _, cl in self.stack for c in cl) and not any(t0 in ("style", "script", "title") for t0, _ in self.stack):
            credit = any(c in ("src", "credit") for _, cl in self.stack for c in cl)
            self.out.append((t, credit))

    def handle_starttag(self, tag, attrs):
        if tag in BLOCKS or tag == "br":
            self.flush()
        if tag not in VOID:
            self.stack.append((tag, (dict(attrs).get("class") or "").split()))

    def handle_endtag(self, tag):
        if tag in BLOCKS or tag in ("style", "script", "title"):
            self.flush()
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        self.buf += data


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+(?=[\"«A-ZÀ-Ý0-9])", text) if re.search(r"\w", s)]


def units(post):
    """Toutes les phrases que le lecteur verra : (texte, est un crédit)."""
    p = Blocks()
    p.feed((post / "slides.html").read_text(encoding="utf-8"))
    p.flush()
    found = [(s, credit) for t, credit in p.out for s in ([t] if credit else sentences(t))]
    for line in (post / "caption.txt").read_text(encoding="utf-8").splitlines():
        line = norm(line).lstrip("> ").strip()
        if not line or re.fullmatch(r"(#\w+\s*)+", line):
            continue
        credit = bool(re.match(r"(sources?|photos?|crédits?|captures?)\s*:", line, re.I))
        found += [(s, credit) for s in ([line] if credit else sentences(line))]
    return list(dict.fromkeys(found))


def numbers(text):
    t = norm(text).lower()
    t = re.sub(r"(?<=\d)[ ,](?=\d{3}\b)", "", t)          # 15 000 et 15,000 -> 15000
    t = re.sub(r"(?<=\d),(?=\d)", ".", t)                 # 40,4 -> 40.4
    return {re.sub(r"(\.\d*?)0+$", r"\1", n).rstrip(".") if "." in n else n for n in re.findall(r"\d+(?:\.\d+)?", t)}


def calc_ok(expr):
    """Vérifie « 40.6 - 40.4 = 0.2 » et renvoie (vrai ?, nombres utilisés, résultat)."""
    ops = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}

    def ev(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in ops:
            return ops[type(n.op)](ev(n.left), ev(n.right))
        raise ValueError
    try:
        left, right = expr.split("=")
        ok = abs(ev(ast.parse(left.strip(), mode="eval").body) - float(right)) < 1e-6
        return ok, numbers(left), numbers(right)
    except (ValueError, SyntaxError, ZeroDivisionError):
        return False, set(), set()


def domain(url):
    host = (urlparse(url).hostname or "").removeprefix("www.")
    parts = host.split(".")
    return ".".join(parts[-3:] if len(parts) > 2 and parts[-2] in ("co", "com", "gouv") else parts[-2:])


def html_text(raw):
    raw = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", raw)
    import html
    return norm(html.unescape(re.sub(r"<[^>]+>", " ", raw)))


def loose(s):
    """Pour comparer : minuscules, sans espaces avant la ponctuation (les balises en ajoutent)."""
    return re.sub(r"\s+([.,;:!?)\]])", r"\1", norm(s)).lower()


def open_page(url, quotes):
    """Texte de la page. Simple requête d'abord, navigateur si une citation manque."""
    import requests
    text, err = "", None
    try:
        r = requests.get(url, timeout=20, headers={"User-Agent": "Mozilla/5.0 (compatible; fact-check)"})
        r.raise_for_status()
        if r.content[:5] == b"%PDF-":
            import io
            from pypdf import PdfReader
            return norm(" ".join(p.extract_text() or "" for p in PdfReader(io.BytesIO(r.content)).pages)), None
        text = html_text(r.text)
    except requests.RequestException as e:
        code = getattr(e.response, "status_code", None)
        err = f"HTTP {code}" if code else ("hôte bloqué par le réseau de la session" if "403" in str(e) else type(e).__name__)
        if not code:
            return "", err
    if all(loose(q) in loose(text) for q in quotes):
        return text, None if text else err
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            page = b.new_page()
            page.goto(url, timeout=25000, wait_until="domcontentloaded")
            page.wait_for_timeout(2500)
            seen = norm(page.inner_text("body"))
            b.close()
        return (seen if any(loose(q) in loose(seen) for q in quotes) else text + " " + seen), None
    except Exception as e:  # noqa: BLE001  navigateur refusé : garder ce que la requête a donné
        return text, None if text else (err or type(e).__name__)


def fingerprint(post):
    h = hashlib.sha256()
    for f in [post / "slides.html", post / "caption.txt", post / "claims.json", *sorted((post / "export").glob("[0-9][0-9].jpg"))]:
        h.update(f.name.encode() + b"\0" + f.read_bytes())
    return h.hexdigest()


def judge(c, credit, pages, post):
    """Liste de ce qui bloque pour une phrase."""
    bad, text = [], c["texte"]
    kind = c.get("type")
    if credit or kind == "source":
        return [] if credit else ["type « source » réservé aux lignes de crédit"]
    if kind == "question":
        return [] if text.rstrip().endswith("?") else ["type « question » mais pas de point d'interrogation"]
    if kind == "appel":
        return ["un appel à l'action ne peut pas contenir de chiffre : le passer en « fait »"] if numbers(text) else []
    if kind != "fait":
        return ["type à remplir"]
    src = c.get("sources") or []
    if not src:
        return ["aucune source"]
    quotes, ok_src = "", []
    for s in src:
        url, q = s.get("url", ""), s.get("citation", "")
        if len(norm(q)) < 4 or not url.startswith("http"):
            bad.append("source sans lien ou sans citation")
            continue
        if s.get("nature") == "image":
            f = s.get("fichier") and post / s["fichier"]
            if not f or not f.exists():
                bad.append("source image : fichier introuvable")
                continue
        else:
            page, err = pages[url]
            if err:
                bad.append(f"source non ouverte ({err}) : {url}")
                continue
            if loose(q) not in loose(page):
                bad.append(f"citation introuvable mot pour mot : « {q[:70]} » dans {url}")
                continue
        quotes += " " + q
        ok_src.append(s)
    doms = {domain(s["url"]) for s in ok_src}
    primary = any(s.get("nature") == "primaire" or s.get("officiel") for s in ok_src)
    if ok_src and not primary and len(doms) < 2:
        bad.append("ni source primaire ni deuxième source indépendante")
    if SUPER.search(text) and len(doms) < 2:
        bad.append("superlatif ou « aucun » : deux sources de sites différents obligatoires")
    have = numbers(quotes) | {EN_NUM[w] for w in re.findall(r"[a-z]+", quotes.lower()) if w in EN_NUM} | \
        {WORD_NUM[w] for w in re.findall(r"\w+", quotes.lower()) if w in WORD_NUM}
    need = numbers(text) | {WORD_NUM[w] for w in re.findall(r"\w+", text.lower()) if w in WORD_NUM}
    if c.get("calcul"):
        ok, used, res = calc_ok(c["calcul"])
        if not ok:
            bad.append(f"calcul faux ou illisible : {c['calcul']}")
        elif not used <= have:
            bad.append("calcul fait avec un chiffre absent des citations")
        else:
            have |= res
    have |= {n for n, why in (c.get("compte") or {}).items() if len(why) >= 10}
    if need - have:
        bad.append("chiffre absent des citations : " + ", ".join(sorted(need - have)))
    for q in re.findall(r"[«\"]\s*(.+?)\s*[»\"]", text):
        if loose(q) not in loose(quotes) and not c.get("traduction"):
            bad.append(f"guillemets pas mot pour mot : « {q[:60]} » (si traduit : \"traduction\": true)")
    contre = c.get("contre") or {}
    m = ABSOLUTE.search(text)
    if m and not (contre.get("recherche") and contre.get("resultat")):
        bad.append(f"mot absolu « {m.group(0)} » : chercher le contraire et remplir « contre »")
    rel = c.get("relecture") or {}
    if rel.get("verdict") != "confirmé":
        bad.append("relecture : " + (rel.get("verdict") or "à faire"))
    elif len(rel.get("pire_lecture", "")) < 10:
        bad.append("relecture : écrire la pire lecture possible")
    return bad


def cmd_init(post):
    path = post / "claims.json"
    old = {c["texte"]: c for c in json.loads(path.read_text(encoding="utf-8"))} if path.exists() else {}
    new = []
    for t, credit in units(post):
        kind = "source" if credit else ("question" if t.endswith("?") else "")
        new.append(old.get(t) or {"texte": t, "type": kind, "sources": [], "relecture": {}})
    path.write_text(json.dumps(new, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    kept = sum(1 for c in new if c["texte"] in old)
    print(f"{len(new)} phrases dans {path} ({kept} déjà connues, {len(old) - kept} anciennes retirées)")
    return 0


def cmd_check(post):
    path = post / "claims.json"
    if not path.exists():
        print("claims.json manquant : lancer init, puis le remplir.")
        return 1
    claims = {c["texte"]: c for c in json.loads(path.read_text(encoding="utf-8"))}
    want = {}
    for c in claims.values():
        if c.get("type") == "fait":
            for s in c.get("sources") or []:
                if s.get("nature") != "image" and s.get("url", "").startswith("http"):
                    want.setdefault(s["url"], []).append(s.get("citation", ""))
    with ThreadPoolExecutor(4) as ex:
        pages = dict(zip(want, ex.map(lambda u: open_page(u, want[u]), want)))
    problems = []
    for t, credit in units(post):
        bad = judge(claims[t], credit, pages, post) if t in claims else ["phrase absente de claims.json (relancer init)"]
        problems += [{"phrase": t, "probleme": b} for b in bad]
    report = {"ok": not problems, "verifie_le": datetime.now().isoformat(timespec="seconds"), "empreinte": fingerprint(post),
              "sources": [{"url": u, "ouverte": not err, "erreur": err,
                           "sha256": hashlib.sha256(txt.encode()).hexdigest() if txt else None} for u, (txt, err) in pages.items()],
              "problemes": problems}
    (post / "fact_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    last = None
    for p in problems:
        if p["phrase"] != last:
            print(f"\n✗ {p['phrase']}")
            last = p["phrase"]
        print(f"    - {p['probleme']}")
    n = len({p["phrase"] for p in problems})
    print(f"\n{'VERROU OUVERT' if not problems else 'VERROU FERMÉ'} : {len(units(post)) - n} phrases sur {len(units(post))} passent, "
          f"{sum(1 for _, e in pages.values() if not e)} sources sur {len(pages)} ouvertes.")
    return 0 if not problems else 1


def gate_problems(post):
    """Appelé par ig_publish.py : le contrôle doit exister, passer, être récent, et porter sur ce contenu exact."""
    path = post / "fact_report.json"
    if not path.exists() or not (post / "claims.json").exists():
        return ["fact-check absent : lancer fact_gate.py init puis check"]
    r = json.loads(path.read_text(encoding="utf-8"))
    out = []
    if not r.get("ok"):
        out.append(f"fact-check refusé : {len(r.get('problemes', []))} problème(s)")
    if r.get("empreinte") != fingerprint(post):
        out.append("slides, légende ou preuves modifiées depuis le fact-check : relancer fact_gate.py check")
    if datetime.now() - datetime.fromisoformat(r["verifie_le"]) > timedelta(hours=MAX_AGE_H):
        out.append(f"fact-check de plus de {MAX_AGE_H} h : relancer fact_gate.py check")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["init", "check"])
    ap.add_argument("post_dir")
    a = ap.parse_args()
    return (cmd_init if a.cmd == "init" else cmd_check)(Path(a.post_dir))


if __name__ == "__main__":
    sys.exit(main())
