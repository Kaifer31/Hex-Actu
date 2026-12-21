"""Planche avant / après de deux carrousels déjà rendus.

  python scripts/before_after.py <dossier avant> <dossier après> --out <image.jpg>
Chaque dossier contient export/01.jpg, 02.jpg… (render.py).
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H, GAP, COLS, HEAD = 400, 500, 12, 4, 64
FONT = Path(__file__).resolve().parent.parent / "templates" / "fonts" / "Anton-Regular.ttf"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("before")
    ap.add_argument("after")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    groups = []
    for label, folder in (("AVANT", a.before), ("APRÈS", a.after)):
        files = sorted((Path(folder) / "export").glob("[0-9][0-9].jpg"))
        if not files:
            raise SystemExit(f"Pas de slides rendues dans {folder}/export : lancer render.py d'abord.")
        groups.append((label, files))
    rows = [(len(f) + COLS - 1) // COLS for _, f in groups]
    sheet = Image.new("RGB", (COLS * (W + GAP) + GAP, sum(HEAD + n * (H + GAP) for n in rows) + GAP), (232, 232, 232))
    draw, font, y = ImageDraw.Draw(sheet), ImageFont.truetype(str(FONT), 40), 0
    for (label, files), n in zip(groups, rows):
        draw.text((GAP, y + 4), label, fill=(20, 20, 20), font=font)
        y += HEAD
        for i, f in enumerate(files):
            sheet.paste(Image.open(f).convert("RGB").resize((W, H), Image.LANCZOS),
                        (GAP + (i % COLS) * (W + GAP), y + (i // COLS) * (H + GAP)))
        y += n * (H + GAP)
    sheet.save(a.out, quality=88)
    print(a.out)


if __name__ == "__main__":
    main()
