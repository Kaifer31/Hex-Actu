"""Agrandit une photo un peu trop petite pour sa slide, sans IA.

Usage :
    python scripts/upscale.py <image> [--width 1080] [--height 1350] [--out chemin]

Pourquoi sans IA : les outils d'agrandissement par IA (Real-ESRGAN, Upscayl, Topaz…)
inventent des détails, ce qui modifie les visages des vraies personnes. CLAUDE.md interdit
tout visage généré. Ici on rééchantillonne (Lanczos) puis on rend un peu de netteté :
aucun détail inventé, c'est la même photo, juste plus grande.

Limite : x1,5 au plus. Au-delà la photo reste molle : chercher l'original en haute définition.
Par défaut, la taille visée est celle d'une couverture plein cadre (1080 x 1350, recadrage cover).
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageFilter

MAX_SCALE = 1.5


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("image")
    p.add_argument("--width", type=int, default=1080)
    p.add_argument("--height", type=int, default=1350)
    p.add_argument("--fit", choices=["cover", "contain"], default="cover")
    p.add_argument("--out", help="par défaut : <nom>-hd.<ext> à côté de l'original")
    a = p.parse_args()

    src = Path(a.image)
    img = Image.open(src)
    w, h = img.size
    sx, sy = a.width / w, a.height / h
    scale = max(sx, sy) if a.fit == "cover" else min(sx, sy)
    if scale <= 1.0:
        print(f"{src.name} : {w} x {h} px, déjà assez grande, rien à faire.")
        return 0
    if scale > MAX_SCALE:
        print(f"{src.name} : {w} x {h} px, il faudrait l'agrandir x{scale:.2f} (max x{MAX_SCALE}). "
              f"Chercher l'original en haute définition.", file=sys.stderr)
        return 1

    nw, nh = round(w * scale + 0.5), round(h * scale + 0.5)
    mode = img.mode
    if mode not in ("RGB", "RGBA", "L"):
        img = img.convert("RGB")
    big = img.resize((nw, nh), Image.LANCZOS)
    big = big.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))

    out = Path(a.out) if a.out else src.with_name(f"{src.stem}-hd{src.suffix}")
    kw = {"quality": 95, "subsampling": 0} if out.suffix.lower() in (".jpg", ".jpeg") else {}
    big.save(out, **kw)
    print(f"{src.name} : {w} x {h} → {nw} x {nh} px (x{scale:.2f}) → {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
