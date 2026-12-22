"""Vision board d'une séance d'entraînement : mise en page, tri de l'utilisateur, bilan.

  python scripts/vision_board.py build <board.json> --out <dossier>
      Écrit un fichier JSON par élément du tableau blanc (meta.json, e1.json…) et ops.json, la liste des envois.
      Refuse un tableau incomplet (moins de 3 exemples, chiffre ou lien manquant, texte trop long).
  python scripts/vision_board.py save <board.json>
      Ajoute les idées du tableau à data/idees.csv, en attente de tri.
  python scripts/vision_board.py verdict <tableau> <n° idée> aime|refuse ["ses mots exacts"]
  python scripts/vision_board.py tested <tableau> <n° idée> <slug du post> ["résultat"]
  python scripts/vision_board.py report
      Accord entre nos notes et ses choix, idées gardées pas encore essayées.

Format de board.json : voir examples/entrainement/vision-board/board.json.
"""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

from common import DATA

CSV = DATA / "idees.csv"
FIELDS = ["tableau", "date", "theme", "idee", "nom", "note", "innovation", "verdict", "mots_utilisateur", "post", "resultat"]
VERDICTS = ("aime", "refuse")

EXAMPLES = 3       # exemples par idée, demandé par l'utilisateur le 22/12/2026
BIG_W, SMALL_W, GAP, TEXT_W = 240, 115, 12, 200
CARD_W = BIG_W + GAP + SMALL_W + 18 + TEXT_W
COL, ROW, PER_ROW = CARD_W + 45, 430, 3
MAX = {"nom": 36, "pourquoi": 90, "pour_nous": 85, "chiffre": 52}  # chiffre : compte compris, deux lignes
SRC = re.compile(r"^/?_blob/[0-9a-f]+$")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def check(board):
    """Liste des problèmes. Un tableau sans preuve ou illisible ne part pas."""
    bad = []
    for key in ("tableau", "date", "theme", "titre", "idees", "ensemble"):
        if board.get(key) in (None, "", [], {}):
            bad.append(f"« {key} » manque")
    ideas = board.get("idees") or []
    if not 4 <= len(ideas) <= 9:
        bad.append(f"{len(ideas)} idées : il en faut de 4 à 9")
    for n, idea in enumerate(ideas, 1):
        where = f"idée {n}"
        for key in ("nom", "pourquoi", "pour_nous"):
            if not idea.get(key):
                bad.append(f"{where} : « {key} » manque")
            elif len(idea[key]) > MAX[key]:
                bad.append(f"{where} : « {key} » trop long ({len(idea[key])} caractères, {MAX[key]} au plus)")
        note = idea.get("note")
        if type(note) is not int or not 0 <= note <= 10:
            bad.append(f"{where} : note entière de 0 à 10")
        shots = idea.get("exemples") or []
        if len(shots) != EXAMPLES:
            bad.append(f"{where} : {len(shots)} exemple(s), il en faut {EXAMPLES}")
        if len({s.get("lien") for s in shots}) < len(shots):
            bad.append(f"{where} : le même post est montré deux fois")
        for i, shot in enumerate(shots, 1):
            for key in ("compte", "chiffre", "lien", "alt"):
                if not shot.get(key):
                    bad.append(f"{where}, exemple {i} : « {key} » manque")
            if len(f"{shot.get('compte')} : {shot.get('chiffre')}") > MAX["chiffre"]:
                bad.append(f"{where}, exemple {i} : compte et chiffre trop longs ({MAX['chiffre']} caractères au plus)")
            bad += check_image(shot, f"{where}, exemple {i}")
    if ideas and not any(i.get("innovation") for i in ideas):
        print("À noter : aucune idée d'innovation dans ce tableau.", file=sys.stderr)
    whole = board.get("ensemble") or {}
    if len(whole.get("images") or []) != 3:
        bad.append("ensemble : 3 images attendues (ouverture, milieu, fin)")
    for i, image in enumerate(whole.get("images") or [], 1):
        bad += check_image(image, f"ensemble, image {i}")
    if not whole.get("texte"):
        bad.append("ensemble : « texte » manque")
    return bad


def check_image(image, where):
    bad = []
    if not SRC.match(image.get("src") or ""):
        bad.append(f"{where} : « src » doit être l'adresse rendue par l'envoi de l'image (/_blob/…)")
    if not (image.get("w") and image.get("h")):
        bad.append(f"{where} : largeur et hauteur de l'image manquent")
    return bad


def layout(board):
    out = []

    def text(x, y, words, wrap=None, size="body", **more):
        out.append({"type": "text", "x": x, "y": y, "text": words, "size": size, **({"wrap": wrap} if wrap else {}), **more})

    def picture(image, x, y, max_w, max_h):
        scale = min(max_w / image["w"], max_h / image["h"])
        element = {"type": "image", "x": x, "y": y, "w": round(image["w"] * scale), "h": round(image["h"] * scale),
                   "alt": image.get("alt") or "Maquette", "src": image["src"]}
        if image.get("lien"):
            element["href"] = image["lien"]
        out.append(element)

    text(0, -240, board["titre"], size="title")
    text(0, -168, board.get("resume") or "À gauche, les idées avec trois exemples chacune, leur résultat, ma note et ce qu'on en ferait. "
         "À droite, ce que ça donne une fois assemblé pour Hex Actu. Note en vert : l'idée est dans l'assemblage. "
         "Une image ouvre son post.", wrap=1100)
    text(0, -56, "Les idées", size="large")
    used = set(board["ensemble"].get("idees") or [])
    for n, idea in enumerate(board["idees"], 1):
        x, y = (n - 1) % PER_ROW * COL, (n - 1) // PER_ROW * ROW
        big, *small = idea["exemples"]
        picture(big, x, y, BIG_W, 374)
        for i, shot in enumerate(small):
            picture(shot, x + BIG_W + GAP, y + i * 193, SMALL_W, 181)
        tx = x + CARD_W - TEXT_W
        out.append({"type": "shape", "kind": "pill", "x": tx, "y": y, "w": 96, "h": 44, "size": "body",
                    "color": "green" if n in used else "gray", "text": f"**{idea['note']}/10**"})
        if idea.get("innovation"):
            text(tx + 108, y + 11, "Pour innover")
        text(tx, y + 56, f"**{n}. {idea['nom']}**", wrap=TEXT_W)
        stats = "\n".join(f"{s['compte']} : {s['chiffre']}" for s in idea["exemples"])
        text(tx, y + 104, stats, wrap=TEXT_W, size="small")
        text(tx, y + 224, idea["pourquoi"], wrap=TEXT_W, size="small")
        text(tx, y + 304, f"**Pour nous :** {idea['pour_nous']}", wrap=TEXT_W, size="small")
        text(tx, y + 386, "", wrap=TEXT_W, placeholder="J'aime / je prends pas")
    x = PER_ROW * COL + 30
    text(x, -56, "L'ensemble, version Hex Actu", size="large")
    first, *rest = board["ensemble"]["images"]
    picture(first, x, 0, 340, 604)
    for i, image in enumerate(rest):
        picture(image, x + 360, i * 311, 165, 293)
    text(x, 624, board["ensemble"]["texte"], wrap=530)
    return out


def rows():
    if not CSV.exists():
        return []
    with CSV.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(data):
    with CSV.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(data)


def find(data, board, number):
    for row in data:
        if row["tableau"] == board and row["idee"] == str(number):
            return row
    sys.exit(f"Idée {number} du tableau {board} introuvable dans {CSV.name}.")


def cmd_build(a):
    board = load(a.board)
    if bad := check(board):
        sys.exit("Tableau refusé :\n- " + "\n- ".join(bad))
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    elements = {f"e{i}": e for i, e in enumerate(layout(board), 1)}
    docs = {"meta": {"v": 1, "title": f"Vision board nº {board['tableau']} : {board['theme']}", "order": list(elements)}, **elements}
    ops = []
    for name, doc in docs.items():
        path = out / f"{name}.json"
        path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        ops.append({"op": "set", "path": "board/meta" if name == "meta" else f"elements/{name}", "file_path": str(path)})
    (out / "ops.json").write_text(json.dumps(ops), encoding="utf-8")
    print(f"{len(elements)} éléments dans {out}. Envois dans ops.json, 50 au plus par appel, 2 s entre deux appels.")


def cmd_save(a):
    board, data = load(a.board), rows()
    if bad := check(board):
        sys.exit("Tableau refusé :\n- " + "\n- ".join(bad))
    if any(r["tableau"] == str(board["tableau"]) for r in data):
        sys.exit(f"Le tableau {board['tableau']} est déjà enregistré.")
    for n, idea in enumerate(board["idees"], 1):
        data.append(dict.fromkeys(FIELDS, "") | {
            "tableau": str(board["tableau"]), "date": board["date"], "theme": board["theme"], "idee": str(n),
            "nom": idea["nom"], "note": str(idea["note"]), "innovation": "oui" if idea.get("innovation") else ""})
    write(data)
    print(f"{len(board['idees'])} idées enregistrées, en attente de tri.")


def cmd_verdict(a):
    data = rows()
    find(data, a.tableau, a.idee).update(verdict=a.verdict, mots_utilisateur=a.mots)
    write(data)
    print(f"Idée {a.idee} du tableau {a.tableau} : {a.verdict}.")


def cmd_tested(a):
    data = rows()
    row = find(data, a.tableau, a.idee)
    if row["verdict"] != "aime":
        sys.exit("Cette idée n'a pas été gardée par l'utilisateur : ne pas la construire.")
    row.update(post=a.slug, resultat=a.resultat or row["resultat"])
    write(data)
    print(f"Idée {a.idee} du tableau {a.tableau} essayée dans {a.slug}.")


def cmd_report(a):
    data = rows()
    judged = [r for r in data if r["verdict"]]
    waiting = [r for r in data if not r["verdict"]]
    if judged:
        same = sum((int(r["note"]) >= 7) == (r["verdict"] == "aime") for r in judged)
        print(f"Accord avec l'utilisateur : {same} sur {len(judged)} (une note de 7 ou plus annonce « aime »).")
        for r in judged:
            if (int(r["note"]) >= 7) != (r["verdict"] == "aime"):
                print(f"  Désaccord : {r['nom']}, notée {r['note']}, {r['verdict']}. {r['mots_utilisateur']}")
    else:
        print("Aucune idée triée pour l'instant.")
    todo = [r for r in judged if r["verdict"] == "aime" and not r["post"]]
    print(f"Gardées, pas encore essayées : {', '.join(r['nom'] for r in todo) or 'aucune'}.")
    print(f"En attente de tri : {len(waiting)}.")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(required=True)
    c = sub.add_parser("build"); c.add_argument("board"); c.add_argument("--out", required=True); c.set_defaults(f=cmd_build)
    c = sub.add_parser("save"); c.add_argument("board"); c.set_defaults(f=cmd_save)
    c = sub.add_parser("verdict"); c.add_argument("tableau"); c.add_argument("idee", type=int)
    c.add_argument("verdict", choices=VERDICTS); c.add_argument("mots", nargs="?", default=""); c.set_defaults(f=cmd_verdict)
    c = sub.add_parser("tested"); c.add_argument("tableau"); c.add_argument("idee", type=int); c.add_argument("slug")
    c.add_argument("resultat", nargs="?", default=""); c.set_defaults(f=cmd_tested)
    c = sub.add_parser("report"); c.set_defaults(f=cmd_report)
    a = p.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
